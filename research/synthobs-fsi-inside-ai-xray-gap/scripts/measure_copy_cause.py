#!/usr/bin/env python3
"""Measure the corrected causal map: block the last token from reading the earlier answer."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
REPAIR = json.loads((ROOT / "data" / "seal_repair.json").read_text())
GPT2 = "/home/ubuntu/.cache/huggingface/hub/models--openai-community--gpt2/snapshots/607a30d783dfa663caf39e06633721c8d4cfcd7e"
QWEN = "/tmp/hf-qwen/Qwen3-4B"


def source_index(tok, text, target):
    ids = tok(text, return_tensors="pt")["input_ids"][0]
    pieces = [tok.decode([int(token_id)]).strip().lower() for token_id in ids]
    hits = [i for i, piece in enumerate(pieces) if piece == target.lower()]
    if not hits:
        raise RuntimeError(f"{target} not found in {pieces}")
    return hits[0], pieces


def load(path, dtype):
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=dtype, attn_implementation="eager")
    model.eval()
    return tok, model


def target_id(tok, target):
    ids = tok.encode(" " + target, add_special_tokens=False)
    if len(ids) != 1:
        raise RuntimeError(f"{target} is not one token: {ids}")
    return ids[0]


def logit_with_block(tok, model, text, tid, layer, source, is_qwen):
    inputs = tok(text, return_tensors="pt")
    handle = None
    if layer is not None:
        if is_qwen:
            def pre(_module, args, kwargs):
                mask = kwargs["attention_mask"].clone()
                blocked = torch.finfo(mask.dtype).min
                mask[:, :, -1, source] = blocked
                kwargs["attention_mask"] = mask
                return args, kwargs

            handle = model.model.layers[layer].register_forward_pre_hook(pre, with_kwargs=True)
        else:
            def pre(_module, args, kwargs):
                mask = args[2].clone()
                blocked = torch.finfo(mask.dtype).min
                mask[:, :, -1, source] = blocked
                return (args[0], args[1], mask, *args[3:]), kwargs

            handle = model.transformer.h[layer].register_forward_pre_hook(pre, with_kwargs=True)
    try:
        with torch.no_grad():
            logits = model(**inputs).logits[0, -1, tid]
        return float(logits.float())
    finally:
        if handle is not None:
            handle.remove()


def capture_resid(tok, model, text):
    inputs = tok(text, return_tensors="pt")
    with torch.no_grad():
        out = model(**inputs, output_hidden_states=True, output_attentions=True)
    states = [state[0, -1].float().cpu().numpy() for state in out.hidden_states[1:]]
    resid = np.stack(states, axis=0)
    attn = np.stack(
        [layer[0, :, -1, :].float().mean(dim=0).cpu().numpy() for layer in out.attentions],
        axis=0,
    )
    return resid, attn


def run_model(name, path, dtype, is_qwen, split):
    tok, model = load(path, dtype)
    layers = model.config.num_hidden_layers
    rows = []
    for item in REPAIR["induction"][split]:
        text = item["text"]
        target = item["target"]
        tid = target_id(tok, target)
        source, pieces = source_index(tok, text, target)
        control = max(0, source - 1)
        base = logit_with_block(tok, model, text, tid, None, source, is_qwen)
        drops = []
        for layer in range(layers):
            blocked = logit_with_block(tok, model, text, tid, layer, source, is_qwen)
            drops.append(base - blocked)
        control_drop = base - logit_with_block(tok, model, text, tid, int(np.argmax(drops)), control, is_qwen)
        resid, attn = capture_resid(tok, model, text)
        rows.append({
            "text": text,
            "target": target,
            "source": source,
            "pieces": pieces,
            "baseLogit": base,
            "hit": bool(tok.decode([int(torch.tensor(base))]).strip().lower() == target.lower()) if False else None,
            "drops": drops,
            "peak": int(np.argmax(drops)),
            "controlToken": control,
            "controlDropAtPeak": control_drop,
            "attentionToSource": attn[:, source].tolist(),
            "resid": resid.tolist(),
        })
        # hit from a clean forward
        inputs = tok(text, return_tensors="pt")
        with torch.no_grad():
            pred = int(model(**inputs).logits[0, -1].argmax())
        rows[-1]["hit"] = pred == tid
        print(f"{name} {split} {target} hit={rows[-1]['hit']} peak={rows[-1]['peak']} drop={max(drops):.2f} control={control_drop:.2f}", flush=True)
    del model
    return rows


def summarize(rows):
    profile = np.mean([row["drops"] for row in rows], axis=0)
    attn = np.mean([row["attentionToSource"] for row in rows], axis=0)
    return {
        "hitRate": float(np.mean([1.0 if row["hit"] else 0.0 for row in rows])),
        "profile": profile.tolist(),
        "peak": int(np.argmax(profile)),
        "peakDrop": float(profile.max()),
        "meanControlDropAtPeak": float(np.mean([row["controlDropAtPeak"] for row in rows])),
        "attentionProfile": attn.tolist(),
        "attentionPeak": int(np.argmax(attn)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["discovery", "holdout"], required=True)
    parser.add_argument("--model", choices=["gpt2", "qwen", "both"], default="both")
    args = parser.parse_args()
    torch.set_num_threads(4)
    started = time.time()
    report = {"split": args.split, "measuredAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if args.model in ("gpt2", "both"):
        rows = run_model("gpt2", GPT2, torch.float32, False, args.split)
        report["gpt2"] = {"summary": summarize(rows), "rows": rows}
    if args.model in ("qwen", "both"):
        rows = run_model("qwen", QWEN, torch.bfloat16, True, args.split)
        report["qwen"] = {"summary": summarize(rows), "rows": rows}
    report["elapsedSec"] = time.time() - started
    out = ROOT / "data" / f"copy_cause_{args.split}_{args.model}.json"
    # Residuals are large. Keep them for the later transfer, but the printed summary stays small.
    out.write_text(json.dumps(report))
    printed = {key: report[key]["summary"] for key in ("gpt2", "qwen") if key in report}
    printed["elapsedSec"] = report["elapsedSec"]
    print(json.dumps(printed), flush=True)


if __name__ == "__main__":
    main()
