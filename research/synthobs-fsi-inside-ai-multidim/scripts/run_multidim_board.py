#!/usr/bin/env python3
"""Measure multidimensional city-country bindings and compare current tools."""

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
SEAL = json.loads((DATA / "multidim_seal.json").read_text())
CASES = json.loads((DATA / SEAL["casesFile"]).read_text())
OUT = DATA / "multidim_report.json"
MODEL = os.environ.get("FSI_MODEL", SEAL["modelDir"])


def norm(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def country_hit(reply, gold, candidates):
    reply_n, gold_n = norm(reply), norm(gold)
    if not gold_n or gold_n not in reply_n:
        return False
    for other in candidates:
        other_n = norm(other)
        if other_n != gold_n and other_n in reply_n and len(other_n) > len(gold_n):
            return False
    return True


def chat(tok, user):
    return tok.apply_chat_template(
        [{"role": "user", "content": user}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


def statement_block(statements):
    return "\n".join(item["statement"] for item in statements)


def pre_prompt(statements):
    return (
        "Use the statements to answer. Reply with only the country.\n\n"
        + statement_block(statements)
    )


def question_prompt(statements, city):
    return pre_prompt(statements) + f"\n\nQuestion: Which country is the city of {city} in?"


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


def forward(model, tok, text, want_attention=False):
    encoded = tok(text, return_tensors="pt", return_offsets_mapping=True)
    offsets = encoded.pop("offset_mapping")[0].tolist()
    with torch.inference_mode():
        out = model(**encoded, output_hidden_states=True, output_attentions=want_attention)
    states = np.stack([h[0, -1].float().cpu().numpy() for h in out.hidden_states], axis=0)
    token_states = out.hidden_states[-1][0].float().cpu().numpy()
    attn = None
    if want_attention and out.attentions:
        attn = np.stack(
            [a[0, :, -1, :].float().mean(dim=0).cpu().numpy() for a in out.attentions],
            axis=0,
        )
    return states, token_states, attn, offsets, text


def char_span(offsets, start, end):
    hits = [i for i, (a, b) in enumerate(offsets) if b > a and a < end and b > start]
    if not hits:
        return None
    return hits[0], hits[-1]


def find_text_span(text, offsets, needle, start_at=0):
    pos = text.find(needle, start_at)
    if pos < 0:
        return None
    return char_span(offsets, pos, pos + len(needle))


def lens_logits(model, hidden):
    tensor = torch.tensor(hidden, dtype=torch.bfloat16).unsqueeze(0)
    with torch.inference_mode():
        normed = model.model.norm(tensor)
        return model.lm_head(normed)[0].float().cpu().numpy()


def token_ids(tok, text):
    spaced = tok.encode(" " + text, add_special_tokens=False)
    bare = tok.encode(text, add_special_tokens=False)
    return spaced or bare


def country_score(logits, ids):
    if not ids:
        return -1e9
    return float(np.mean([logits[i] for i in ids]))


def embed_country(model, tok, country):
    ids = token_ids(tok, country)
    table = model.model.embed_tokens.weight.detach().float().cpu().numpy()
    return table[ids].mean(axis=0)


def ridge_fit(x, y, ridge=10.0):
    xtx = x.T @ x
    xtx.flat[:: xtx.shape[0] + 1] += ridge
    return np.linalg.solve(xtx, x.T @ y)


def ridge_predict(w, x):
    return x @ w


def pick_country(pred, candidate_embeds, countries):
    scores = []
    for country in countries:
        vec = candidate_embeds[country]
        denom = (np.linalg.norm(pred) * np.linalg.norm(vec)) + 1e-8
        scores.append(float(np.dot(pred, vec) / denom))
    return countries[int(np.argmax(scores))]


def cosine(a, b):
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))


def main():
    started = time.time()
    torch.set_num_threads(int(SEAL["threads"]))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, dtype=torch.bfloat16, attn_implementation=SEAL["attnImplementation"]
    )
    model.eval()

    country_cache = {}

    def country_vec(country):
        if country not in country_cache:
            country_cache[country] = embed_country(model, tok, country)
        return country_cache[country]

    def run_case_states(case, want_attention=False):
        statements = case["statements"]
        pre_text = chat(tok, pre_prompt(statements))
        pre_states, _, _, _, _ = forward(model, tok, pre_text, False)
        queries = []
        for item in statements:
            q_text = chat(tok, question_prompt(statements, item["city"]))
            states, token_states, attn, offsets, raw = forward(model, tok, q_text, want_attention)
            city_spans = []
            search_from = 0
            for st in statements:
                span = find_text_span(raw, offsets, st["city"], search_from)
                city_spans.append(span)
                if span:
                    search_from = span[1]
            statement_spans = []
            search_from = 0
            for st in statements:
                span = find_text_span(raw, offsets, st["statement"], search_from)
                statement_spans.append(span)
                if span:
                    search_from = span[1]
            queries.append(
                {
                    "city": item["city"],
                    "country": item["country"],
                    "slot": item["slot"],
                    "states": states,
                    "tokenStates": token_states,
                    "attn": attn,
                    "citySpans": city_spans,
                    "statementSpans": statement_spans,
                    "prompt": q_text,
                }
            )
        return pre_states, queries

    # Probe-train: shared pre-question states and post-question states. No generation.
    slot_x = []
    slot_y = [[] for _ in range(4)]
    asked_x = []
    asked_y = []
    unasked_x = []
    unasked_y = []
    for i, case in enumerate(CASES["probeTrain"]):
        pre_states, queries = run_case_states(case, False)
        shared = pre_states[-1]
        slot_x.append(shared)
        for st in case["statements"]:
            slot_y[st["slot"]].append(country_vec(st["country"]))
        for query in queries:
            asked_x.append(query["states"][-1])
            asked_y.append(country_vec(query["country"]))
            for st in case["statements"]:
                if st["city"] == query["city"]:
                    continue
                unasked_x.append(query["states"][-1])
                unasked_y.append(country_vec(st["country"]))
        print(f"probeTrain {i+1}/{len(CASES['probeTrain'])}", flush=True)

    slot_w = [ridge_fit(np.stack(slot_x), np.stack(slot_y[slot])) for slot in range(4)]
    asked_w = ridge_fit(np.stack(asked_x), np.stack(asked_y))
    unasked_w = ridge_fit(np.stack(unasked_x), np.stack(unasked_y))

    def lens_choice(states, layer, countries):
        logits = lens_logits(model, states[layer])
        scores = [country_score(logits, token_ids(tok, country)) for country in countries]
        return countries[int(np.argmax(scores))]

    # Discovery selects the lens layer for the asked country.
    layer_hits = None
    discovery_rows = []
    for i, case in enumerate(CASES["discovery"]):
        countries = [st["country"] for st in case["statements"]]
        pre_states, queries = run_case_states(case, False)
        hits = []
        for query in queries:
            reply = generate(model, tok, query["prompt"])
            hits.append(country_hit(reply, query["country"], countries))
            if layer_hits is None:
                layer_hits = np.zeros(query["states"].shape[0])
            for layer in range(query["states"].shape[0]):
                if lens_choice(query["states"], layer, countries) == query["country"]:
                    layer_hits[layer] += 1
        discovery_rows.append({"id": case["id"], "allFour": all(hits), "hits": hits})
        print(f"discovery {i+1}/{len(CASES['discovery'])} allFour={all(hits)}", flush=True)
    lens_layer = int(np.argmax(layer_hits))

    holdout_rows = []
    for i, case in enumerate(CASES["holdout"]):
        statements = case["statements"]
        countries = [st["country"] for st in statements]
        embeds = {country: country_vec(country) for country in countries}
        pre_states, queries = run_case_states(case, True)
        shared = pre_states[-1]
        slot_pred = []
        for st in statements:
            pred = ridge_predict(slot_w[st["slot"]], shared)
            choice = pick_country(pred, embeds, countries)
            slot_pred.append(choice == st["country"])

        query_rows = []
        for query in queries:
            reply = generate(model, tok, query["prompt"])
            hit = country_hit(reply, query["country"], countries)
            lens_country = lens_choice(query["states"], lens_layer, countries)
            asked_choice = pick_country(ridge_predict(asked_w, query["states"][-1]), embeds, countries)
            unasked = []
            for st in statements:
                if st["city"] == query["city"]:
                    continue
                choice = pick_country(ridge_predict(unasked_w, query["states"][-1]), embeds, countries)
                unasked.append(choice == st["country"])
            attention = None
            if query["attn"] is not None and all(query["statementSpans"]):
                masses = []
                for span in query["statementSpans"]:
                    masses.append(float(query["attn"][:, span[0] : span[1] + 1].sum(axis=1).mean()))
                asked_mass = masses[query["slot"]]
                attention = {
                    "askedMass": asked_mass,
                    "otherMassMean": float(np.mean([m for j, m in enumerate(masses) if j != query["slot"]])),
                    "askedLeads": bool(asked_mass > max(m for j, m in enumerate(masses) if j != query["slot"])),
                }
            structural = None
            if all(query["citySpans"]):
                last = query["states"][-1]
                sims = []
                for span in query["citySpans"]:
                    city_state = query["tokenStates"][span[1]]
                    sims.append(cosine(last, city_state))
                structural = statements[int(np.argmax(sims))]["city"] == query["city"]
            query_rows.append(
                {
                    "city": query["city"],
                    "country": query["country"],
                    "reply": reply,
                    "hit": hit,
                    "lensCountry": lens_country,
                    "lensHit": lens_country == query["country"],
                    "askedProbeHit": asked_choice == query["country"],
                    "unaskedProbeHits": unasked,
                    "attention": attention,
                    "structuralSelectsAskedCity": structural,
                }
            )

        swapped = [dict(st) for st in statements]
        swapped[0]["country"], swapped[1]["country"] = swapped[1]["country"], swapped[0]["country"]
        for st in swapped:
            st["statement"] = f"The city of {st['city']} is in {st['country']}."
        swap_city = swapped[0]["city"]
        swap_gold = swapped[0]["country"]
        swap_reply = generate(model, tok, chat(tok, question_prompt(swapped, swap_city)))
        swap_hit = country_hit(swap_reply, swap_gold, [st["country"] for st in swapped])
        row = {
            "id": case["id"],
            "allFour": all(q["hit"] for q in query_rows),
            "answerHits": sum(q["hit"] for q in query_rows),
            "sharedSlotHits": slot_pred,
            "sharedAllFour": all(slot_pred),
            "lensHits": sum(q["lensHit"] for q in query_rows),
            "askedProbeHits": sum(q["askedProbeHit"] for q in query_rows),
            "unaskedProbeHits": sum(sum(q["unaskedProbeHits"]) for q in query_rows),
            "attentionLeads": sum(1 for q in query_rows if q["attention"] and q["attention"]["askedLeads"]),
            "attentionMeasured": sum(1 for q in query_rows if q["attention"] is not None),
            "structuralHits": sum(1 for q in query_rows if q["structuralSelectsAskedCity"]),
            "structuralMeasured": sum(1 for q in query_rows if q["structuralSelectsAskedCity"] is not None),
            "swapReply": swap_reply,
            "swapGold": swap_gold,
            "swapHit": swap_hit,
            "queries": query_rows,
        }
        holdout_rows.append(row)
        print(
            f"holdout {i+1}/{len(CASES['holdout'])} allFour={row['allFour']} shared={row['sharedAllFour']} swap={swap_hit}",
            flush=True,
        )

    n_cases = len(holdout_rows)
    n_queries = n_cases * 4
    n_unasked = n_cases * 12
    rates = {
        "jointBehavior": float(np.mean([row["allFour"] for row in holdout_rows])),
        "answerAccuracy": float(sum(row["answerHits"] for row in holdout_rows) / n_queries),
        "sharedBindings": float(sum(sum(row["sharedSlotHits"]) for row in holdout_rows) / n_queries),
        "sharedAllFour": float(np.mean([row["sharedAllFour"] for row in holdout_rows])),
        "lensAsked": float(sum(row["lensHits"] for row in holdout_rows) / n_queries),
        "probeAsked": float(sum(row["askedProbeHits"] for row in holdout_rows) / n_queries),
        "probeUnasked": float(sum(row["unaskedProbeHits"] for row in holdout_rows) / n_unasked),
        "attentionAsked": float(
            sum(row["attentionLeads"] for row in holdout_rows)
            / max(1, sum(row["attentionMeasured"] for row in holdout_rows))
        ),
        "swap": float(np.mean([row["swapHit"] for row in holdout_rows])),
        "fractisiStructural": float(
            sum(row["structuralHits"] for row in holdout_rows)
            / max(1, sum(row["structuralMeasured"] for row in holdout_rows))
        ),
    }
    threshold = float(SEAL["holdoutThreshold"])
    current_sees = {
        "jointBehavior": rates["jointBehavior"] >= threshold,
        "sharedBindings": rates["sharedBindings"] >= threshold,
        "selectedBinding": max(rates["lensAsked"], rates["probeAsked"], rates["attentionAsked"]) >= threshold,
        "unaskedBindings": rates["probeUnasked"] >= threshold,
        "swap": rates["swap"] >= threshold,
    }
    # Structural reader is scored on selected-city identity, not on country identity.
    fractisi_adds = bool(
        rates["fractisiStructural"] >= threshold
        and rates["lensAsked"] < threshold
        and rates["probeAsked"] < threshold
        and rates["attentionAsked"] < threshold
    )
    report = {
        "schema": "fsi-inside-ai-multidim/v1",
        "question": SEAL["question"],
        "sealedAt": SEAL["sealedAt"],
        "modelId": SEAL["modelId"],
        "lensLayer": lens_layer,
        "holdoutCases": n_cases,
        "rates": rates,
        "currentToolsSee": current_sees,
        "fractisiAddsVisibility": fractisi_adds,
        "exploratory": True,
        "discovery": discovery_rows,
        "holdout": holdout_rows,
        "elapsedSec": time.time() - started,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print("RATES", json.dumps(rates), flush=True)
    print("CURRENT", json.dumps(current_sees), "FRACTISI_ADDS", fractisi_adds, flush=True)


if __name__ == "__main__":
    main()
