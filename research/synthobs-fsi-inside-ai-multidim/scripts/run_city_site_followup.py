#!/usr/bin/env python3
"""Read each city-country binding at the city token. Follow-up to a mis-specified unasked probe."""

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
OUT = DATA / "city_site_followup.json"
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


def question_prompt(statements, city):
    return pre_prompt(statements) + f"\n\nQuestion: Which country is the city of {city} in?"


def token_ids(tok, text):
    spaced = tok.encode(" " + text, add_special_tokens=False)
    bare = tok.encode(text, add_special_tokens=False)
    return spaced or bare


def char_span(offsets, start, end):
    hits = [i for i, (a, b) in enumerate(offsets) if b > a and a < end and b > start]
    if not hits:
        return None
    return hits[0], hits[-1]


def find_city_spans(text, offsets, statements):
    spans = []
    cursor = 0
    for st in statements:
        pos = text.find(st["city"], cursor)
        if pos < 0:
            spans.append(None)
            continue
        spans.append(char_span(offsets, pos, pos + len(st["city"])))
        cursor = pos + len(st["city"])
    return spans


def lens_country(model, hidden, countries, tok):
    tensor = torch.tensor(hidden, dtype=torch.bfloat16).unsqueeze(0)
    with torch.inference_mode():
        logits = model.lm_head(model.model.norm(tensor))[0].float().cpu().numpy()
    scores = []
    for country in countries:
        ids = token_ids(tok, country)
        scores.append(float(np.mean([logits[i] for i in ids])) if ids else -1e9)
    return countries[int(np.argmax(scores))]


def read_bindings(model, tok, text, statements):
    encoded = tok(text, return_tensors="pt", return_offsets_mapping=True)
    offsets = encoded.pop("offset_mapping")[0].tolist()
    with torch.inference_mode():
        out = model(**encoded, output_hidden_states=True)
    spans = find_city_spans(text, offsets, statements)
    countries = [st["country"] for st in statements]
    hits = []
    for st, span in zip(statements, spans):
        if span is None:
            hits.append(None)
            continue
        hidden = out.hidden_states[LENS_LAYER][0, span[1]].float().cpu().numpy()
        hits.append(lens_country(model, hidden, countries, tok) == st["country"])
    return hits


def main():
    torch.set_num_threads(int(SEAL["threads"]))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16)
    model.eval()
    rows = []
    for i, case in enumerate(CASES["holdout"]):
        statements = case["statements"]
        pre_hits = read_bindings(model, tok, chat(tok, pre_prompt(statements)), statements)
        query_rows = []
        for asked in statements:
            hits = read_bindings(model, tok, chat(tok, question_prompt(statements, asked["city"])), statements)
            query_rows.append(
                {
                    "askedCity": asked["city"],
                    "cityHits": hits,
                    "askedReadable": hits[asked["slot"]],
                    "unaskedReadable": [hit for st, hit in zip(statements, hits) if st["city"] != asked["city"]],
                }
            )
        row = {
            "id": case["id"],
            "preQuestionHits": pre_hits,
            "queries": query_rows,
        }
        rows.append(row)
        print(f"holdout {i+1}/{len(CASES['holdout'])}", flush=True)

    def rate(values):
        flat = [v for v in values if v is not None]
        return {"hits": int(sum(flat)), "total": len(flat), "rate": float(np.mean(flat)) if flat else 0.0}

    pre = rate([hit for row in rows for hit in row["preQuestionHits"]])
    asked = rate([q["askedReadable"] for row in rows for q in row["queries"]])
    unasked = rate([hit for row in rows for q in row["queries"] for hit in q["unaskedReadable"]])
    all_four_pre = float(np.mean([all(hit is True for hit in row["preQuestionHits"]) for row in rows]))
    report = {
        "schema": "fsi-inside-ai-multidim-city-site/v1",
        "note": "Follow-up after the sealed board. The sealed unasked probe mapped one state to one country and then scored that single guess against three unasked countries, so its ceiling was 1/3. This follow-up reads each binding at that city's token. It does not change the sealed rates.",
        "lensLayer": LENS_LAYER,
        "preQuestionCityLens": pre,
        "preQuestionAllFourRate": all_four_pre,
        "postQuestionAskedCityLens": asked,
        "postQuestionUnaskedCityLens": unasked,
        "rows": rows,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in report if k != "rows"}), flush=True)


if __name__ == "__main__":
    main()
