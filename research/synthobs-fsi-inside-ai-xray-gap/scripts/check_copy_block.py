#!/usr/bin/env python3
"""Check that the source block works, and whether the read is spread across layers."""

from __future__ import annotations

import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "copy_block_check.json"
TEXT = "The cat sat on the mat. The cat sat on the"
TARGET = "mat"
GPT2 = "/home/ubuntu/.cache/huggingface/hub/models--openai-community--gpt2/snapshots/607a30d783dfa663caf39e06633721c8d4cfcd7e"
QWEN = "/tmp/hf-qwen/Qwen3-4B"


def source_index(tok, text, target):
    ids = tok(text, return_tensors="pt")["input_ids"][0]
    pieces = [tok.decode([int(token_id)]).strip().lower() for token_id in ids]
    return next(i for i, piece in enumerate(pieces) if piece == target.lower())


def block_layers(model, layers, source, is_qwen):
    handles = []
    for layer in layers:
        if is_qwen:
            def pre(_module, args, kwargs, source=source):
                mask = kwargs["attention_mask"].clone()
                mask[:, :, -1, source] = torch.finfo(mask.dtype).min
                kwargs["attention_mask"] = mask
                return args, kwargs

            handles.append(model.model.layers[layer].register_forward_pre_hook(pre, with_kwargs=True))
        else:
            def pre(_module, args, kwargs, source=source):
                mask = args[2].clone()
                mask[:, :, -1, source] = torch.finfo(mask.dtype).min
                return (args[0], args[1], mask, *args[3:]), kwargs

            handles.append(model.transformer.h[layer].register_forward_pre_hook(pre, with_kwargs=True))
    return handles


def measure(path, dtype, is_qwen):
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=dtype, attn_implementation="eager")
    model.eval()
    inputs = tok(TEXT, return_tensors="pt")
    tid = tok.encode(" " + TARGET, add_special_tokens=False)[0]
    source = source_index(tok, TEXT, TARGET)
    n_layers = model.config.num_hidden_layers

    def score(layers):
        handles = block_layers(model, layers, source, is_qwen) if layers else []
        try:
            with torch.no_grad():
                out = model(**inputs, output_attentions=True)
            logit = float(out.logits[0, -1, tid].float())
            mass = None
            if layers:
                layer = layers[0]
                mass = float(out.attentions[layer][0, :, -1, source].float().mean())
            return logit, mass
        finally:
            for handle in handles:
                handle.remove()

    base, _ = score([])
    one_layer = 5 if not is_qwen else 23
    one_logit, one_mass = score([one_layer])
    all_logit, _ = score(list(range(n_layers)))
    # Clean attention mass at the same layer, for the hook check.
    with torch.no_grad():
        clean = model(**inputs, output_attentions=True)
    clean_mass = float(clean.attentions[one_layer][0, :, -1, source].float().mean())
    report = {
        "model": "qwen" if is_qwen else "gpt2",
        "source": source,
        "baseLogit": base,
        "blockedLayer": one_layer,
        "cleanMass": clean_mass,
        "blockedMass": one_mass,
        "oneLayerDrop": base - one_logit,
        "allLayerDrop": base - all_logit,
    }
    print(json.dumps(report), flush=True)
    del model
    return report


def main():
    torch.set_num_threads(4)
    report = {
        "prompt": TEXT,
        "target": TARGET,
        "gpt2": measure(GPT2, torch.float32, False),
        "qwen": measure(QWEN, torch.bfloat16, True),
    }
    OUT.write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
