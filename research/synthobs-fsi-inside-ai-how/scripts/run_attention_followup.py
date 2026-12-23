#!/usr/bin/env python3
"""Measure last-token attention on the sealed how holdout. Does not rescore the how board."""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEAL = json.loads((DATA / "how_seal.json").read_text())
REPORT = json.loads((DATA / "how_report.json").read_text())
OUT = DATA / "attention_followup.json"
MODEL = os.environ.get("FSI_MODEL", SEAL["modelDir"])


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


def char_span_to_tokens(offsets, start, end):
    hits = [
        i
        for i, (a, b) in enumerate(offsets)
        if b > a and a < end and b > start
    ]
    if not hits:
        return None
    return hits[0], hits[-1]


def passage_body_span(text, offsets, passage, next_title):
    marker = passage["title"] + ":"
    start = text.find(marker)
    if start < 0:
        return None
    if next_title:
        end = text.find(next_title + ":", start + len(marker))
    else:
        end = text.find("\n\nQuestion:", start + len(marker))
    if end < 0:
        end = len(text)
    return char_span_to_tokens(offsets, start, end)


def main():
    torch.set_num_threads(int(SEAL["threads"]))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, dtype=torch.bfloat16, attn_implementation="eager"
    )
    model.eval()
    subset = json.loads((DATA / "hotpot_bridge_subset.json").read_text())
    by_id = {item["id"]: item for item in subset["holdout"]}
    rows = []
    for item_id in SEAL["holdoutIds"]:
        item = by_id[item_id]
        bridge = next(p for p in item["passages"] if p["title"] == item["bridgeTitle"])
        other = next(p for p in item["passages"] if p["title"] != item["bridgeTitle"])
        text = chat(tok, prompt_from_passages(item["passages"], item["question"]))
        encoded = tok(text, return_tensors="pt", return_offsets_mapping=True)
        offsets = encoded.pop("offset_mapping")[0].tolist()
        inputs = encoded
        with torch.inference_mode():
            out = model(**inputs, output_attentions=True)
        if not out.attentions:
            raise RuntimeError("eager attention returned no attention tensors")
        attn = np.stack(
            [a[0, :, -1, :].float().mean(dim=0).cpu().numpy() for a in out.attentions],
            axis=0,
        )
        # Passage order in the prompt follows item["passages"], not bridge-first.
        titles = [p["title"] for p in item["passages"]]
        spans = {}
        for i, passage in enumerate(item["passages"]):
            nxt = titles[i + 1] if i + 1 < len(titles) else None
            spans[passage["title"]] = passage_body_span(text, offsets, passage, nxt)
        bspan = spans[bridge["title"]]
        ospan = spans[other["title"]]
        if not bspan or not ospan:
            rows.append({"id": item_id, "measured": False, "reason": "passage span missing"})
            print(item_id, "span-missing", flush=True)
            continue
        bridge_mass = attn[:, bspan[0] : bspan[1] + 1].sum(axis=1)
        other_mass = attn[:, ospan[0] : ospan[1] + 1].sum(axis=1)
        bridge_leads = bridge_mass > other_mass
        row = {
            "id": item_id,
            "measured": True,
            "bridgeSpan": list(bspan),
            "otherSpan": list(ospan),
            "bridgeMassMean": float(np.mean(bridge_mass)),
            "otherMassMean": float(np.mean(other_mass)),
            "bridgeLeadsSomewhere": bool(np.any(bridge_leads)),
            "bridgeMeanExceedsOther": bool(float(np.mean(bridge_mass)) > float(np.mean(other_mass))),
            "bridgeLateExceedsOther": bool(float(np.mean(bridge_mass[-6:])) > float(np.mean(other_mass[-6:]))),
            "bridgeLeadsLayerCount": int(np.sum(bridge_leads)),
            "firstBridgeLeadLayer": int(np.argmax(bridge_leads)) if np.any(bridge_leads) else None,
            "bridgeMassByLayer": [round(float(x), 5) for x in bridge_mass],
            "otherMassByLayer": [round(float(x), 5) for x in other_mass],
        }
        rows.append(row)
        print(
            item_id,
            "bridge",
            round(row["bridgeMassMean"], 4),
            "other",
            round(row["otherMassMean"], 4),
            "leads",
            row["bridgeLeadsSomewhere"],
            flush=True,
        )
    measured = [row for row in rows if row.get("measured")]
    report_by_id = {row["id"]: row for row in REPORT["holdout"]}
    both = 0
    for row in measured:
        sealed = report_by_id[row["id"]]
        bridge_needed = bool(sealed["fullHit"] and not sealed["dropBridgeHit"])
        if bridge_needed and row["bridgeLateExceedsOther"] and sealed["lens"]["ordered"]:
            both += 1
    out = {
        "schema": "fsi-inside-ai-how-attention/v1",
        "note": "Follow-up after the sealed board. SDPA returned an empty attention tuple, and stacking it raised ValueError. This run uses eager attention. It does not change the sealed how score.",
        "modelId": SEAL["modelId"],
        "attnImplementation": "eager",
        "holdoutN": len(rows),
        "measuredN": len(measured),
        "bridgeMassExceedsOtherSomewhereRate": (
            float(np.mean([row["bridgeLeadsSomewhere"] for row in measured])) if measured else 0.0
        ),
        "bridgeMeanExceedsOtherRate": (
            float(np.mean([row["bridgeMeanExceedsOther"] for row in measured])) if measured else 0.0
        ),
        "bridgeLateExceedsOtherRate": (
            float(np.mean([row["bridgeLateExceedsOther"] for row in measured])) if measured else 0.0
        ),
        "somewhereNote": "A lead on any one layer fired on every measured item, so that flag does not separate the how. Mean mass and late-layer mass are the stricter attention checks.",
        "bridgeNeededAndLensOrderedAndLateAttentionBridgeLead": both,
        "rows": rows,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print("ATTN", out["measuredN"], "bridgeLeadRate", round(out["bridgeMassExceedsOtherSomewhereRate"], 3), flush=True)


if __name__ == "__main__":
    main()
