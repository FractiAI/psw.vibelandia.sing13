#!/usr/bin/env python3
"""Check whether the shared-state and unasked probes fit the training split."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEAL = json.loads((DATA / "multidim_seal.json").read_text())
CASES = json.loads((DATA / SEAL["casesFile"]).read_text())
OUT = DATA / "probe_fit.json"
MODEL = SEAL["modelDir"]


def chat(tok, user):
    return tok.apply_chat_template(
        [{"role": "user", "content": user}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


def pre_prompt(statements):
    block = "\n".join(item["statement"] for item in statements)
    return "Use the statements to answer. Reply with only the country.\n\n" + block


def question_prompt(statements, city):
    return pre_prompt(statements) + f"\n\nQuestion: Which country is the city of {city} in?"


def last_state(model, tok, text):
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model(**inputs, output_hidden_states=True)
    return out.hidden_states[-1][0, -1].float().cpu().numpy()


def token_ids(tok, text):
    spaced = tok.encode(" " + text, add_special_tokens=False)
    bare = tok.encode(text, add_special_tokens=False)
    return spaced or bare


def embed_country(model, tok, country):
    ids = token_ids(tok, country)
    table = model.model.embed_tokens.weight.detach().float().cpu().numpy()
    return table[ids].mean(axis=0)


def ridge_fit(x, y, ridge=10.0):
    xtx = x.T @ x
    xtx.flat[:: xtx.shape[0] + 1] += ridge
    return np.linalg.solve(xtx, x.T @ y)


def pick_country(pred, embeds, countries):
    scores = []
    for country in countries:
        vec = embeds[country]
        denom = (np.linalg.norm(pred) * np.linalg.norm(vec)) + 1e-8
        scores.append(float(np.dot(pred, vec) / denom))
    return countries[int(np.argmax(scores))]


def main():
    torch.set_num_threads(int(SEAL["threads"]))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, dtype=torch.bfloat16, attn_implementation="sdpa"
    )
    model.eval()
    cache = {}

    def country_vec(country):
        if country not in cache:
            cache[country] = embed_country(model, tok, country)
        return cache[country]

    def collect(split, queries):
        shared = []
        slot_targets = [[] for _ in range(4)]
        asked = []
        asked_y = []
        unasked = []
        unasked_y = []
        meta = []
        for i, case in enumerate(CASES[split]):
            statements = case["statements"]
            state = last_state(model, tok, chat(tok, pre_prompt(statements)))
            shared.append(state)
            for st in statements:
                slot_targets[st["slot"]].append(country_vec(st["country"]))
            if queries:
                for st in statements:
                    qstate = last_state(model, tok, chat(tok, question_prompt(statements, st["city"])))
                    asked.append(qstate)
                    asked_y.append(country_vec(st["country"]))
                    for other in statements:
                        if other["city"] == st["city"]:
                            continue
                        unasked.append(qstate)
                        unasked_y.append(country_vec(other["country"]))
            meta.append(case)
            print(f"{split} {i+1}/{len(CASES[split])}", flush=True)
        return {
            "shared": np.stack(shared),
            "slotTargets": [np.stack(v) for v in slot_targets],
            "asked": np.stack(asked) if asked else None,
            "askedY": np.stack(asked_y) if asked_y else None,
            "unasked": np.stack(unasked) if unasked else None,
            "unaskedY": np.stack(unasked_y) if unasked_y else None,
            "cases": meta,
        }

    train = collect("probeTrain", True)
    hold = collect("holdout", True)
    slot_w = [ridge_fit(train["shared"], train["slotTargets"][slot]) for slot in range(4)]
    asked_w = ridge_fit(train["asked"], train["askedY"])
    unasked_w = ridge_fit(train["unasked"], train["unaskedY"])

    def score_shared(bundle):
        hits = 0
        total = 0
        all_four = 0
        for i, case in enumerate(bundle["cases"]):
            countries = [st["country"] for st in case["statements"]]
            embeds = {c: country_vec(c) for c in countries}
            case_hits = []
            for st in case["statements"]:
                pred = bundle["shared"][i] @ slot_w[st["slot"]]
                ok = pick_country(pred, embeds, countries) == st["country"]
                case_hits.append(ok)
                hits += int(ok)
                total += 1
            all_four += int(all(case_hits))
        return {"slotAccuracy": hits / total, "allFourRate": all_four / len(bundle["cases"]), "hits": hits, "total": total}

    def score_asked(bundle):
        hits = 0
        total = 0
        index = 0
        for case in bundle["cases"]:
            countries = [st["country"] for st in case["statements"]]
            embeds = {c: country_vec(c) for c in countries}
            for st in case["statements"]:
                pred = bundle["asked"][index] @ asked_w
                hits += int(pick_country(pred, embeds, countries) == st["country"])
                total += 1
                index += 1
        return {"accuracy": hits / total, "hits": hits, "total": total}

    def score_unasked(bundle):
        hits = 0
        total = 0
        index = 0
        for case in bundle["cases"]:
            countries = [st["country"] for st in case["statements"]]
            embeds = {c: country_vec(c) for c in countries}
            for st in case["statements"]:
                for other in case["statements"]:
                    if other["city"] == st["city"]:
                        continue
                    pred = bundle["unasked"][index] @ unasked_w
                    hits += int(pick_country(pred, embeds, countries) == other["country"])
                    total += 1
                    index += 1
        return {"accuracy": hits / total, "hits": hits, "total": total}

    report = {
        "schema": "fsi-inside-ai-multidim-probe-fit/v1",
        "note": "Fit check after the sealed board. It does not change the sealed holdout rates.",
        "probeTrainShared": score_shared(train),
        "holdoutShared": score_shared(hold),
        "probeTrainAsked": score_asked(train),
        "holdoutAsked": score_asked(hold),
        "probeTrainUnasked": score_unasked(train),
        "holdoutUnasked": score_unasked(hold),
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
