#!/usr/bin/env python3
"""Find where each model looks up the repeated answer, and whether that map transfers."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from run_xray_gap import corr  # noqa: E402
from run_xray_gap_repair import REPAIR  # noqa: E402

OUT = ROOT / "data" / "induction_head_troubleshoot.json"
GPT2 = "/home/ubuntu/.cache/huggingface/hub/models--openai-community--gpt2/snapshots/607a30d783dfa663caf39e06633721c8d4cfcd7e"
QWEN = "/tmp/hf-qwen/Qwen3-4B"


def load(path, dtype):
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=dtype, attn_implementation="eager")
    model.eval()
    return tok, model


def encode(tok, text):
    return tok(text, return_tensors="pt")


def source_index(tokens, target):
    cleaned = [token.replace("Ġ", "").replace("▁", "") for token in tokens]
    hits = [i for i, token in enumerate(cleaned) if token.lower() == target.lower()]
    if not hits:
        raise RuntimeError(f"target {target} missing from {cleaned}")
    return hits[0]


def attention_profile(tok, model, text, target):
    inputs = encode(tok, text)
    with torch.no_grad():
        out = model(**inputs, output_attentions=True)
    tokens = tok.convert_ids_to_tokens(inputs["input_ids"][0])
    source = source_index(tokens, target)
    layer_mass = []
    head_rows = []
    for layer, attn in enumerate(out.attentions):
        heads = attn[0, :, -1, source].float().cpu().numpy()
        layer_mass.append(float(heads.mean()))
        for head, mass in enumerate(heads):
            head_rows.append({"layer": layer, "head": int(head), "mass": float(mass)})
    head_rows.sort(key=lambda row: row["mass"], reverse=True)
    return {
        "tokens": tokens,
        "source": source,
        "layerMass": layer_mass,
        "topHeads": head_rows[:8],
    }


def target_logit(tok, model, text, target_id):
    inputs = encode(tok, text)
    with torch.no_grad():
        logits = model(**inputs).logits[0, -1, target_id]
    return float(logits.float())


def knock_source(tok, model, text, target_id, source, layer, is_qwen):
    """Zero last-token attention to the earlier answer token in one layer, then score the target."""
    inputs = encode(tok, text)
    module = model.model.layers[layer].self_attn if is_qwen else model.transformer.h[layer].attn

    def hook(_module, args, kwargs, output):
        # Fallback path unused. The mask is applied by wrapping eager attention below.
        return output

    # Direct intervention: add a large negative bias on the source key for the last query.
    # Implemented by a forward hook on the attention module is model-specific, so score by
    # temporarily replacing the attention mask through a custom forward is avoided.
    # Instead, compare the clean logit with a prompt that deletes the earlier answer token.
    return None


def deleted_source_drop(tok, model, text, target, source_word):
    target_id = tok.encode(" " + target, add_special_tokens=False)[0]
    base = target_logit(tok, model, text, target_id)
    removed = text.replace(" " + source_word, "", 1)
    dropped = base - target_logit(tok, model, removed, target_id)
    return {"base": base, "removedPrompt": removed, "drop": dropped, "removedTop": None}


def run_model(path, dtype, is_qwen):
    tok, model = load(path, dtype)
    rows = []
    for split in ("discovery", "holdout"):
        for item in REPAIR["induction"][split]:
            attn = attention_profile(tok, model, item["text"], item["target"])
            target_id = tok.encode(" " + item["target"], add_special_tokens=False)[0]
            control = deleted_source_drop(tok, model, item["text"], item["target"], item["target"])
            rows.append({
                "split": split,
                "target": item["target"],
                "source": attn["source"],
                "layerMass": attn["layerMass"],
                "topHeads": attn["topHeads"],
                "sourceDeleteDrop": control["drop"],
                "baseLogit": control["base"],
            })
            print(f"{'qwen' if is_qwen else 'gpt2'} {split} {item['target']} peakLayer={int(np.argmax(attn['layerMass']))} deleteDrop={control['drop']:.2f}", flush=True)
    del model
    hold = [row for row in rows if row["split"] == "holdout"]
    return {
        "holdoutLayerMass": np.mean([row["layerMass"] for row in hold], axis=0).tolist(),
        "holdoutPeakLayer": int(np.argmax(np.mean([row["layerMass"] for row in hold], axis=0))),
        "meanSourceDeleteDrop": float(np.mean([row["sourceDeleteDrop"] for row in hold])),
        "rows": rows,
    }


def main():
    torch.set_num_threads(4)
    gpt = run_model(GPT2, torch.float32, False)
    qwen = run_model(QWEN, torch.bfloat16, True)
    gpt_mass = np.asarray(gpt["holdoutLayerMass"])
    q_mass = np.asarray(qwen["holdoutLayerMass"])
    relative = [float(gpt_mass[int(round(j * (len(gpt_mass) - 1) / (len(q_mass) - 1)))]) for j in range(len(q_mass))]
    report = {
        "gpt2": gpt,
        "qwen": qwen,
        "relativeAttentionSpearman": corr(relative, q_mass),
        "note": "Layer mass is last-token attention to the earlier answer token. Source delete removes that earlier answer from the prompt.",
    }
    # Drop bulky per-item rows from the printed summary; keep them in the receipt.
    OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps({
        "gpt2PeakLayer": gpt["holdoutPeakLayer"],
        "qwenPeakLayer": qwen["holdoutPeakLayer"],
        "gpt2DeleteDrop": gpt["meanSourceDeleteDrop"],
        "qwenDeleteDrop": qwen["meanSourceDeleteDrop"],
        "relativeAttentionSpearman": report["relativeAttentionSpearman"],
        "gpt2Mass": [round(x, 3) for x in gpt["holdoutLayerMass"]],
        "qwenMass": [round(x, 3) for x in qwen["holdoutLayerMass"]],
    }), flush=True)


if __name__ == "__main__":
    main()
