#!/usr/bin/env python3
"""Check whether the heads that read the earlier answer cause the target logit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "head_cause_troubleshoot.json"
GPT2 = "/home/ubuntu/.cache/huggingface/hub/models--openai-community--gpt2/snapshots/607a30d783dfa663caf39e06633721c8d4cfcd7e"
QWEN = "/tmp/hf-qwen/Qwen3-4B"
TEXT = "The car stopped at the gate. The car stopped at the"
TARGET = "gate"


def score(model, tok, target_id):
    inputs = tok(TEXT, return_tensors="pt")
    with torch.no_grad():
        return float(model(**inputs).logits[0, -1, target_id].float())


def ablate_gpt2(model, layer, head):
    n_head = model.config.n_head
    width = model.config.n_embd // n_head

    def hook(_module, inputs):
        hidden = inputs[0].clone()
        hidden[:, :, head * width : (head + 1) * width] = 0
        return (hidden,)

    return model.transformer.h[layer].attn.c_proj.register_forward_pre_hook(hook)


def ablate_qwen(model, layer, head):
    n_head = model.config.num_attention_heads
    width = model.config.hidden_size // n_head

    def hook(_module, inputs):
        hidden = inputs[0].clone()
        hidden[:, :, head * width : (head + 1) * width] = 0
        return (hidden,)

    return model.model.layers[layer].self_attn.o_proj.register_forward_pre_hook(hook)


def run(path, dtype, heads, ablate):
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=dtype, attn_implementation="eager")
    model.eval()
    target_id = tok.encode(" " + TARGET, add_special_tokens=False)[0]
    base = score(model, tok, target_id)
    rows = []
    for layer, head in heads:
        handle = ablate(model, layer, head)
        try:
            logit = score(model, tok, target_id)
        finally:
            handle.remove()
        rows.append({"layer": layer, "head": head, "drop": base - logit})
        print(f"{path} L{layer}H{head} drop={base - logit:.2f}", flush=True)
    return {"baseLogit": base, "rows": rows}


def main():
    torch.set_num_threads(4)
    gpt = run(GPT2, torch.float32, [(10, 7), (5, 1), (3, 0), (0, 0)], ablate_gpt2)
    qwen = run(QWEN, torch.bfloat16, [(24, 22), (29, 11), (23, 0), (34, 0)], ablate_qwen)
    report = {"prompt": TEXT, "target": TARGET, "gpt2": gpt, "qwen": qwen}
    OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
