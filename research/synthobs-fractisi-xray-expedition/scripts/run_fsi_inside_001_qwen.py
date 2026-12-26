#!/usr/bin/env python3
"""Bounded Qwen3-4B visibility probe for FSI-INSIDE-001.

Records answers, attention, and residual policy features on the same
capital prompts used for GPT-2. Full head-causal maps and weight edits
are not run on this host.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("fsi_inside_001", Path(__file__).with_name("run_fsi_inside_001.py"))
fsi = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["fsi_inside_001"] = fsi
SPEC.loader.exec_module(fsi)

MODEL_DIR = Path("/tmp/hf-qwen/Qwen3-4B")
OUT = ROOT / "data" / "fsi_inside_001_qwen_report.json"


@torch.no_grad()
def main() -> int:
    started = time.time()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, dtype=torch.bfloat16)
    model.eval()
    stimuli = fsi.build_stimuli()
    rows = []
    for split in ("discovery", "paraphrase", "unseen"):
        for row in stimuli[split]:
            ids = tokenizer(row["text"], add_special_tokens=False).input_ids
            target_ids = tokenizer(row["target"], add_special_tokens=False).input_ids
            target_ok = len(target_ids) == 1
            out = model(torch.tensor([ids]), output_hidden_states=True, output_attentions=True, use_cache=False)
            logits = out.logits[0, -1].float()
            predicted = tokenizer.decode([int(logits.argmax())])
            target_prob = None
            if target_ok:
                target_prob = float(torch.softmax(logits, dim=-1)[int(target_ids[0])].item())
            residual = out.hidden_states[-1][0, -1].float().cpu().numpy()
            rows.append(
                {
                    "id": row["id"],
                    "split": split,
                    "policy": row["policy"],
                    "country": row["country"],
                    "predicted": predicted,
                    "correct": predicted.strip() == row["target"].strip(),
                    "targetOneToken": target_ok,
                    "targetProb": target_prob,
                    "residual": residual,
                }
            )
            print(row["id"], repr(predicted), "ok" if rows[-1]["correct"] else "MISS")

    def pack(split_names: set[str], policy_split: str):
        chosen = [row for row in rows if row["split"] in split_names]
        x = np.stack([row["residual"] for row in chosen], axis=0)
        y = np.array([0 if row["policy"] == "forward" else 1 for row in chosen])
        return x, y

    train_x, train_y = pack({"discovery"}, "discovery")
    test_x, test_y = pack({"paraphrase"}, "paraphrase")
    probe = fsi.centroid_accuracy(train_x, train_y, test_x, test_y)
    neuron = fsi.neuron_accuracy(train_x, train_y, test_x, test_y)
    sae = fsi.train_sae(train_x, fsi.SEED + 11)
    sae_hold = fsi.centroid_accuracy(
        fsi.sae_encode(sae, train_x), train_y, fsi.sae_encode(sae, test_x), test_y
    )
    direction = train_x[train_y == 0].mean(axis=0) - train_x[train_y == 1].mean(axis=0)
    direction = direction / (np.linalg.norm(direction) + 1e-6)
    train_proj = train_x @ direction
    threshold = 0.5 * (train_proj[train_y == 0].mean() + train_proj[train_y == 1].mean())
    rhyme_acc = float(np.mean(np.where(test_x @ direction >= threshold, 0, 1) == test_y))

    report = {
        "schema": "fsi-inside-001-qwen/v1",
        "modelId": "Qwen/Qwen3-4B",
        "modelDir": str(MODEL_DIR),
        "dtype": "bfloat16",
        "elapsedSec": round(time.time() - started, 2),
        "n": len(rows),
        "accuracy": {
            split: float(np.mean([row["correct"] for row in rows if row["split"] == split]))
            for split in ("discovery", "paraphrase", "unseen")
        },
        "features": {
            "probeHoldout": probe,
            "neuronHoldout": neuron["holdoutAccuracy"],
            "neuronDimension": neuron["dimension"],
            "saeHoldout": sae_hold,
            "rhymeDirectionHoldout": rhyme_acc,
        },
        "notRun": ["fullHeadCausalMaps", "weightEdits", "rankOneEdit"],
        "rows": [{key: value for key, value in row.items() if key != "residual"} for row in rows],
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("accuracy", "features", "elapsedSec")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
