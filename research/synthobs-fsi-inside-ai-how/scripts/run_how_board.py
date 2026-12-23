#!/usr/bin/env python3
"""Show the two-step how on sealed Hotpot items, and compare current tools with FractiSI."""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEAL = json.loads((DATA / "how_seal.json").read_text())
OUT = DATA / "how_report.json"
MODEL = os.environ.get("FSI_MODEL", SEAL["modelDir"])


def norm(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def answer_hit(reply, gold):
    reply_n, gold_n = norm(reply), norm(gold)
    if not gold_n or not reply_n:
        return False
    if gold_n in reply_n:
        return True
    return len(reply_n) >= 4 and reply_n in gold_n


def chat(tok, user):
    return tok.apply_chat_template(
        [{"role": "user", "content": user}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


def prompt_from_passages(passages, question):
    blocks = [p["title"] + ": " + p["text"] for p in passages]
    return (
        "Use the passages to answer. Reply with only the short answer.\n\n"
        + "\n\n".join(blocks)
        + "\n\nQuestion: "
        + question
    )


def generate(model, tok, text):
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model.generate(
            **inputs,
            max_new_tokens=int(SEAL["maxNewTokens"]),
            do_sample=False,
            pad_token_id=tok.eos_token_id,
        )
    new = out[0][inputs["input_ids"].shape[1] :]
    return tok.decode(new, skip_special_tokens=True).strip()


def hidden_and_attention(model, tok, text, want_attention):
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model(
            **inputs,
            output_hidden_states=True,
            output_attentions=want_attention,
        )
    states = np.stack([h[0, -1].float().cpu().numpy() for h in out.hidden_states], axis=0)
    attn = None
    if want_attention and out.attentions is not None:
        # last-token attention, mean over heads: [layers, seq]
        attn = np.stack(
            [a[0, :, -1, :].float().mean(dim=0).cpu().numpy() for a in out.attentions],
            axis=0,
        )
    ids = inputs["input_ids"][0].tolist()
    return states, attn, ids


def token_ids(tok, text):
    spaced = tok.encode(" " + text, add_special_tokens=False)
    bare = tok.encode(text, add_special_tokens=False)
    return spaced or bare


def lens_score(model, hidden, ids):
    if not ids:
        return -1e9
    tensor = torch.tensor(hidden, dtype=torch.bfloat16).unsqueeze(0)
    with torch.inference_mode():
        normed = model.model.norm(tensor)
        logits = model.lm_head(normed)[0].float().cpu().numpy()
    return float(np.mean([logits[i] for i in ids]))


def find_span(ids, needle):
    n = len(needle)
    if n == 0:
        return None
    for i in range(len(ids) - n + 1):
        if ids[i : i + n] == needle:
            return i, i + n - 1
    return None


def passage_span(tok, ids, passage):
    for needle in (
        tok.encode(passage["title"], add_special_tokens=False),
        tok.encode(" " + passage["title"], add_special_tokens=False),
    ):
        span = find_span(ids, needle)
        if span:
            return span
    return None


def lens_order(bridge_scores, answer_scores, candidate_scores):
    bridge_lead = None
    answer_lead = None
    for layer in range(1, len(bridge_scores)):
        if bridge_lead is None and bridge_scores[layer] > answer_scores[layer]:
            bridge_lead = layer
        if (
            answer_lead is None
            and answer_scores[layer] > bridge_scores[layer]
            and int(np.argmax(candidate_scores[layer])) == 0
        ):
            answer_lead = layer
    ordered = (
        bridge_lead is not None
        and answer_lead is not None
        and bridge_lead < answer_lead
    )
    return {
        "bridgeLeadLayer": bridge_lead,
        "answerLeadLayer": answer_lead,
        "ordered": ordered,
        "finalAnswerLeads": bool(answer_scores[-1] > bridge_scores[-1]),
    }


def trajectory_how(states, margin):
    # states: [layers+1, hidden], index 0 is the embedding
    deltas = np.diff(states, axis=0)
    norms = np.linalg.norm(deltas, axis=1)
    window = norms[7:28]
    handoff = int(np.argmax(window) + 8)
    unit = deltas / (np.linalg.norm(deltas, axis=1, keepdims=True) + 1e-8)
    before = unit[: handoff - 1]
    after = unit[handoff - 1 :]
    if len(before) < 2 or len(after) < 2:
        return {"handoffLayer": handoff, "twoPhase": False, "gap": None}
    within = 0.5 * (
        float(np.mean(before @ before.T)) + float(np.mean(after @ after.T))
    )
    cross = float(np.mean(before @ after.T))
    gap = within - cross
    return {
        "handoffLayer": handoff,
        "within": within,
        "cross": cross,
        "gap": gap,
        "twoPhase": bool(gap >= margin),
    }


def cosine(a, b):
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))


def load_items():
    subset = json.loads((DATA / "hotpot_bridge_subset.json").read_text())
    by_id = {item["id"]: item for split in ("discovery", "holdout") for item in subset[split]}
    holdout_answers = [by_id[i]["answer"] for i in SEAL["holdoutIds"]]
    discovery = [by_id[i] for i in SEAL["discoveryIds"]]
    holdout = [by_id[i] for i in SEAL["holdoutIds"]]
    return discovery, holdout, holdout_answers


def foil_answers(answer, pool):
    foils = [a for a in pool if norm(a) != norm(answer)]
    return foils[:2]


def run_item(model, tok, item, answer_pool, want_attention):
    bridge = next(p for p in item["passages"] if p["title"] == item["bridgeTitle"])
    other = next(p for p in item["passages"] if p["title"] != item["bridgeTitle"])
    full_user = prompt_from_passages(item["passages"], item["question"])
    drop_bridge_user = prompt_from_passages([other], item["question"])
    drop_other_user = prompt_from_passages([bridge], item["question"])
    full_prompt = chat(tok, full_user)
    full_reply = generate(model, tok, full_prompt)
    drop_bridge_reply = generate(model, tok, chat(tok, drop_bridge_user))
    drop_other_reply = generate(model, tok, chat(tok, drop_other_user))
    states, attn, ids = hidden_and_attention(model, tok, full_prompt, want_attention)
    answer_ids = token_ids(tok, item["answer"])
    bridge_ids = token_ids(tok, item["bridgeTitle"])
    foils = foil_answers(item["answer"], answer_pool)
    foil_ids = [token_ids(tok, foil) for foil in foils]
    bridge_scores = []
    answer_scores = []
    candidate_scores = []
    for layer in range(states.shape[0]):
        b = lens_score(model, states[layer], bridge_ids)
        a = lens_score(model, states[layer], answer_ids)
        f = [lens_score(model, states[layer], ids_) for ids_ in foil_ids]
        bridge_scores.append(b)
        answer_scores.append(a)
        candidate_scores.append([a, b] + f)
    order = lens_order(bridge_scores, answer_scores, candidate_scores)
    attention = None
    if attn is not None:
        bspan = passage_span(tok, ids, bridge)
        ospan = passage_span(tok, ids, other)
        if bspan and ospan:
            bridge_mass = attn[:, bspan[0] : bspan[1] + 1].sum(axis=1)
            other_mass = attn[:, ospan[0] : ospan[1] + 1].sum(axis=1)
            attention = {
                "bridgeMassMean": float(np.mean(bridge_mass)),
                "otherMassMean": float(np.mean(other_mass)),
                "bridgeLeadsSomewhere": bool(np.any(bridge_mass > other_mass)),
            }
    full_hit = answer_hit(full_reply, item["answer"])
    bridge_drop_hit = answer_hit(drop_bridge_reply, item["answer"])
    other_drop_hit = answer_hit(drop_other_reply, item["answer"])
    causal = bool(full_hit and not bridge_drop_hit and not other_drop_hit)
    return {
        "id": item["id"],
        "question": item["question"],
        "bridgeTitle": item["bridgeTitle"],
        "answer": item["answer"],
        "fullReply": full_reply,
        "dropBridgeReply": drop_bridge_reply,
        "dropOtherReply": drop_other_reply,
        "fullHit": full_hit,
        "dropBridgeHit": bridge_drop_hit,
        "dropOtherHit": other_drop_hit,
        "causalHow": causal,
        "lens": order,
        "lensBridgeScores": [round(x, 4) for x in bridge_scores],
        "lensAnswerScores": [round(x, 4) for x in answer_scores],
        "attention": attention,
        "states": states,
        "promptTokens": len(ids),
    }


def rate(rows, key):
    if not rows:
        return 0.0
    return float(np.mean([bool(row[key]) for row in rows]))


def main():
    started = time.time()
    torch.set_num_threads(int(SEAL["threads"]))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16)
    model.eval()
    discovery, holdout, answer_pool = load_items()
    want_attention = True
    attention_note = "Last-token attention mass was measured."
    try:
        probe = chat(tok, prompt_from_passages(discovery[0]["passages"], discovery[0]["question"]))
        hidden_and_attention(model, tok, probe, True)
    except Exception as exc:
        want_attention = False
        attention_note = f"Attention was not measured: {type(exc).__name__}."

    discovery_rows = []
    for i, item in enumerate(discovery):
        row = run_item(model, tok, item, answer_pool, want_attention)
        discovery_rows.append(row)
        print(
            f"discovery {i+1}/{len(discovery)} hit={row['fullHit']} causal={row['causalHow']} lens={row['lens']['ordered']}",
            flush=True,
        )

    gaps = []
    for row in discovery_rows:
        probe = trajectory_how(row["states"], margin=-1e9)
        if probe["gap"] is not None:
            gaps.append(probe["gap"])
    # Seal the margin from discovery only: the median discovery gap, floored at 0.
    margin = float(max(0.0, np.median(gaps))) if gaps else 0.0

    holdout_rows = []
    for i, item in enumerate(holdout):
        row = run_item(model, tok, item, answer_pool, want_attention)
        traj = trajectory_how(row["states"], margin)
        current = bool(row["causalHow"] and row["lens"]["ordered"])
        fractisi_only = bool(traj["twoPhase"] and row["causalHow"] and not row["lens"]["ordered"])
        public = {k: v for k, v in row.items() if k != "states"}
        public["fractisi"] = traj
        public["currentToolsShowHow"] = current
        public["fractisiShowsHowCurrentToolsMiss"] = fractisi_only
        holdout_rows.append(public)
        print(
            f"holdout {i+1}/{len(holdout)} hit={row['fullHit']} causal={row['causalHow']} lens={row['lens']['ordered']} fractisi={traj['twoPhase']}",
            flush=True,
        )

    current_rate = rate(holdout_rows, "currentToolsShowHow")
    fractisi_only_rate = rate(holdout_rows, "fractisiShowsHowCurrentToolsMiss")
    lens_rate = float(np.mean([row["lens"]["ordered"] for row in holdout_rows]))
    causal_rate = rate(holdout_rows, "causalHow")
    answer_rate = rate(holdout_rows, "fullHit")
    fractisi_rate = float(np.mean([row["fractisi"]["twoPhase"] for row in holdout_rows]))
    threshold = float(SEAL["holdoutThreshold"])
    current_can = current_rate >= threshold
    fractisi_adds = fractisi_only_rate >= threshold and not current_can
    report = {
        "schema": "fsi-inside-ai-how/v1",
        "question": SEAL["question"],
        "sealedAt": SEAL["sealedAt"],
        "modelId": SEAL["modelId"],
        "discoveryMargin": margin,
        "attentionNote": attention_note,
        "holdoutN": len(holdout_rows),
        "holdoutAnswerAccuracy": answer_rate,
        "holdoutCausalHowRate": causal_rate,
        "holdoutLensOrderRate": lens_rate,
        "holdoutCurrentToolsHowRate": current_rate,
        "holdoutFractisiTwoPhaseRate": fractisi_rate,
        "holdoutFractisiOnlyRate": fractisi_only_rate,
        "currentToolsCanShowHow": current_can,
        "fractisiAddsVisibility": fractisi_adds,
        "shortAnswer": "Yes" if current_can else "No",
        "shortAnswerMeaning": "Yes means current tools can show this two-step how. It is not a FractiSI visibility win.",
        "exploratory": True,
        "discovery": [
            {
                "id": row["id"],
                "fullHit": row["fullHit"],
                "causalHow": row["causalHow"],
                "lensOrdered": row["lens"]["ordered"],
            }
            for row in discovery_rows
        ],
        "holdout": holdout_rows,
        "elapsedSec": time.time() - started,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(
        "SHORT",
        report["shortAnswer"],
        "current",
        round(current_rate, 3),
        "fractisiOnly",
        round(fractisi_only_rate, 3),
        "elapsed",
        round(report["elapsedSec"], 1),
        flush=True,
    )


if __name__ == "__main__":
    main()
