#!/usr/bin/env python3
"""Holdout score for the corrected source-leave causal map."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from find_qwen_copy_path import load, pieces_of, score, zero_source_after  # noqa: E402

SEAL = json.loads((ROOT / "data" / "seal_copy_cause.json").read_text())
REPAIR = json.loads((ROOT / "data" / "seal_repair.json").read_text())
DISCOVERY = json.loads((ROOT / "data" / "copy_path_discovery.json").read_text())
OUT = ROOT / "data" / "copy_cause_holdout.json"
GPT2 = "/home/ubuntu/.cache/huggingface/hub/models--openai-community--gpt2/snapshots/607a30d783dfa663caf39e06633721c8d4cfcd7e"
QWEN = "/tmp/hf-qwen/Qwen3-4B"


def spearman(a, b):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if a.std() < 1e-8 or b.std() < 1e-8:
        return 0.0
    ra = a.argsort().argsort().astype(np.float64)
    rb = b.argsort().argsort().astype(np.float64)
    return float(np.corrcoef(ra, rb)[0, 1])


def half_layer(profile):
    profile = np.asarray(profile, dtype=np.float64)
    early = float(np.mean(profile[1:4]))
    for index, value in enumerate(profile):
        if index > 0 and value < 0.5 * early:
            return {"layer": index, "depth": index / (len(profile) - 1), "earlyMean": early}
    return {"layer": None, "depth": None, "earlyMean": early}


def measure(path, dtype, is_qwen, split):
    tok, model = load(path, dtype)
    rows = []
    for item in REPAIR["induction"][split]:
        text = item["text"]
        target = item["target"]
        inputs = tok(text, return_tensors="pt")
        tid = tok.encode(" " + target, add_special_tokens=False)[0]
        pieces = pieces_of(tok, text)
        source = next(i for i, piece in enumerate(pieces) if piece.lower() == target.lower())
        base = score(model, inputs, tid, [], 0, is_qwen)
        with torch.no_grad():
            pred = int(model(**inputs).logits[0, -1].argmax())
        drops = [
            base - zero_source_after(model, inputs, tid, layer, source, is_qwen)
            for layer in range(model.config.num_hidden_layers)
        ]
        rows.append({"target": target, "hit": pred == tid, "source": source, "drops": drops})
        print(f"{'qwen' if is_qwen else 'gpt2'} {split} {target} hit={pred == tid} halfLater={half_layer(drops)['layer']}", flush=True)
    del model
    profile = np.mean([row["drops"] for row in rows], axis=0)
    return {
        "hitRate": float(np.mean([1.0 if row["hit"] else 0.0 for row in rows])),
        "profile": profile.tolist(),
        "half": half_layer(profile),
        "rows": rows,
    }


def main():
    torch.set_num_threads(4)
    started = time.time()
    gpt_hold = measure(GPT2, torch.float32, False, "holdout")
    qwen_hold = measure(QWEN, torch.bfloat16, True, "holdout")
    gpt_disc = np.mean([row["sourceLeaveDrops"] for row in DISCOVERY["gpt2"]], axis=0)
    qwen_disc = np.mean([row["sourceLeaveDrops"] for row in DISCOVERY["qwen"]], axis=0)
    gpt_hold_profile = np.asarray(gpt_hold["profile"])
    qwen_hold_profile = np.asarray(qwen_hold["profile"])
    transferred = [
        float(gpt_disc[int(round(j * (len(gpt_disc) - 1) / (len(qwen_hold_profile) - 1)))])
        for j in range(len(qwen_hold_profile))
    ]
    score_value = spearman(transferred[:-1], qwen_hold_profile[:-1])
    report = {
        "seal": SEAL["sealedAt"],
        "gpt2Holdout": {key: gpt_hold[key] for key in ("hitRate", "profile", "half")},
        "qwenHoldout": {key: qwen_hold[key] for key in ("hitRate", "profile", "half")},
        "gpt2Stability": spearman(gpt_disc[:-1], gpt_hold_profile[:-1]),
        "qwenStability": spearman(qwen_disc[:-1], qwen_hold_profile[:-1]),
        "relativeDepthSpearman": score_value,
        "answerLine": SEAL["answerLine"],
        "currentToolAnswered": bool(
            gpt_hold["hitRate"] >= 0.5 and qwen_hold["hitRate"] >= 0.5 and score_value >= SEAL["answerLine"]
        ),
        "elapsedSec": time.time() - started,
        "rows": {"gpt2": gpt_hold["rows"], "qwen": qwen_hold["rows"]},
    }
    OUT.write_text(json.dumps(report, indent=2))
    printed = {key: report[key] for key in report if key != "rows"}
    print(json.dumps(printed), flush=True)


if __name__ == "__main__":
    main()
