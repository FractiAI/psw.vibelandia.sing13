#!/usr/bin/env python3
"""Check whether each model's induction causal profile is stable across the sealed split."""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from run_xray_gap import Gpt2Instrument, QwenInstrument, ablation_profile, corr  # noqa: E402

REPAIR = json.loads((ROOT / "data" / "seal_repair.json").read_text())
OUT = ROOT / "data" / "transfer_stability.json"


def profiles(inst, items, target_id_fn):
    rows = {"discovery": [], "holdout": []}
    for split in ("discovery", "holdout"):
        for item in items[split]:
            target_id = target_id_fn(item["target"])
            rows[split].append(ablation_profile(inst, item["text"], target_id, inst.n_layers))
            print(f"{type(inst).__name__} {split} {item['target']}", flush=True)
    disc = np.mean(rows["discovery"], axis=0)
    hold = np.mean(rows["holdout"], axis=0)
    return {
        "discoveryProfile": disc.tolist(),
        "holdoutProfile": hold.tolist(),
        "spearman": corr(disc, hold),
        "discoveryPeak": int(np.argmax(disc)),
        "holdoutPeak": int(np.argmax(hold)),
    }


def main():
    torch.set_num_threads(4)
    gpt = Gpt2Instrument()
    gpt_stats = profiles(gpt, REPAIR["induction"], gpt.target_id)
    del gpt
    gc.collect()
    qwen = QwenInstrument()
    qwen_stats = profiles(qwen, REPAIR["induction"], qwen.target_id)
    report = {"gpt2": gpt_stats, "qwen": qwen_stats}
    OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps({"gpt2": gpt_stats["spearman"], "qwen": qwen_stats["spearman"]}), flush=True)


if __name__ == "__main__":
    main()
