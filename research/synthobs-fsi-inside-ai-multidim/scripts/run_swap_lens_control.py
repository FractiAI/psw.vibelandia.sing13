#!/usr/bin/env python3
"""Check whether city-token lens follows a swapped written country or the true country."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEAL = json.loads((DATA / "multidim_seal.json").read_text())
CASES = json.loads((DATA / "cases.json").read_text())
REPORT = json.loads((DATA / "multidim_report.json").read_text())
OUT = DATA / "swap_lens_control.json"
MODEL = SEAL["modelDir"]
LENS_LAYER = int(REPORT["lensLayer"])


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


def token_ids(tok, text):
    spaced = tok.encode(" " + text, add_special_tokens=False)
    bare = tok.encode(text, add_special_tokens=False)
    return spaced or bare


def char_span(offsets, start, end):
    hits = [i for i, (a, b) in enumerate(offsets) if b > a and a < end and b > start]
    if not hits:
        return None
    return hits[0], hits[-1]


def lens_pick(model, hidden, countries, tok):
    tensor = torch.tensor(hidden, dtype=torch.bfloat16).unsqueeze(0)
    with torch.inference_mode():
        logits = model.lm_head(model.model.norm(tensor))[0].float().cpu().numpy()
    scores = []
    for country in countries:
        ids = token_ids(tok, country)
        scores.append(float(np.mean([logits[i] for i in ids])) if ids else -1e9)
    return countries[int(np.argmax(scores))]


def main():
    torch.set_num_threads(int(SEAL["threads"]))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16)
    model.eval()
    written_hits = 0
    true_hits = 0
    total = 0
    missing = 0
    rows = []
    for i, case in enumerate(CASES["holdout"]):
        statements = [dict(st) for st in case["statements"]]
        true_countries = [st["country"] for st in statements]
        # Rotate countries so every written binding is false and every city keeps a country from the case.
        rotated = true_countries[1:] + true_countries[:1]
        for st, country in zip(statements, rotated):
            st["country"] = country
            st["statement"] = f"The city of {st['city']} is in {st['country']}."
        text = chat(tok, pre_prompt(statements))
        encoded = tok(text, return_tensors="pt", return_offsets_mapping=True)
        offsets = encoded.pop("offset_mapping")[0].tolist()
        with torch.inference_mode():
            out = model(**encoded, output_hidden_states=True)
        cursor = 0
        case_rows = []
        candidates = list(dict.fromkeys(true_countries))
        for st, true_country in zip(statements, true_countries):
            pos = text.find(st["city"], cursor)
            span = None if pos < 0 else char_span(offsets, pos, pos + len(st["city"]))
            if span is None:
                missing += 1
                case_rows.append({"city": st["city"], "measured": False})
                continue
            cursor = pos + len(st["city"])
            hidden = out.hidden_states[LENS_LAYER][0, span[1]].float().cpu().numpy()
            pick = lens_pick(model, hidden, candidates, tok)
            written = pick == st["country"]
            truth = pick == true_country
            written_hits += int(written)
            true_hits += int(truth)
            total += 1
            case_rows.append(
                {
                    "city": st["city"],
                    "writtenCountry": st["country"],
                    "trueCountry": true_country,
                    "lensCountry": pick,
                    "followsWritten": written,
                    "followsTruth": truth,
                }
            )
        rows.append({"id": case["id"], "cities": case_rows})
        print(f"holdout {i+1}/{len(CASES['holdout'])}", flush=True)
    report = {
        "schema": "fsi-inside-ai-multidim-swap-lens/v1",
        "note": "Control after the city-site follow-up. Countries are rotated so each written binding is false. The city token is read before the written country appears.",
        "lensLayer": LENS_LAYER,
        "measured": total,
        "missing": missing,
        "followsWrittenRate": written_hits / total if total else 0.0,
        "followsTruthRate": true_hits / total if total else 0.0,
        "writtenHits": written_hits,
        "truthHits": true_hits,
        "rows": rows,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in report if k != "rows"}), flush=True)


if __name__ == "__main__":
    main()
