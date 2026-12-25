#!/usr/bin/env python3
"""Find which earlier position carries the repeated answer, and when that information leaves it."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "copy_path_discovery.json"
GPT2 = "/home/ubuntu/.cache/huggingface/hub/models--openai-community--gpt2/snapshots/607a30d783dfa663caf39e06633721c8d4cfcd7e"
QWEN = "/tmp/hf-qwen/Qwen3-4B"
REPAIR = json.loads((ROOT / "data" / "seal_repair.json").read_text())


def load(path, dtype):
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=dtype, attn_implementation="eager")
    model.eval()
    return tok, model


def pieces_of(tok, text):
    ids = tok(text, return_tensors="pt")["input_ids"][0]
    return [tok.decode([int(token_id)]).strip() for token_id in ids]


def block_position(model, layers, position, is_qwen):
    handles = []
    for layer in layers:
        if is_qwen:
            def pre(_module, args, kwargs, position=position):
                mask = kwargs["attention_mask"].clone()
                mask[:, :, -1, position] = torch.finfo(mask.dtype).min
                kwargs["attention_mask"] = mask
                return args, kwargs

            handles.append(model.model.layers[layer].register_forward_pre_hook(pre, with_kwargs=True))
        else:
            def pre(_module, args, kwargs, position=position):
                mask = args[2].clone()
                mask[:, :, -1, position] = torch.finfo(mask.dtype).min
                return (args[0], args[1], mask, *args[3:]), kwargs

            handles.append(model.transformer.h[layer].register_forward_pre_hook(pre, with_kwargs=True))
    return handles


def score(model, inputs, tid, layers, position, is_qwen):
    handles = block_position(model, layers, position, is_qwen) if layers else []
    try:
        with torch.no_grad():
            return float(model(**inputs).logits[0, -1, tid].float())
    finally:
        for handle in handles:
            handle.remove()


def zero_source_after(model, inputs, tid, layer, source, is_qwen):
    module = model.model.layers[layer] if is_qwen else model.transformer.h[layer]

    def hook(_module, _inputs, output):
        hidden = output[0].clone() if isinstance(output, tuple) else output.clone()
        hidden[:, source, :] = 0
        if isinstance(output, tuple):
            return (hidden,) + output[1:]
        return hidden

    handle = module.register_forward_hook(hook)
    try:
        with torch.no_grad():
            return float(model(**inputs).logits[0, -1, tid].float())
    finally:
        handle.remove()


def run(path, dtype, is_qwen):
    tok, model = load(path, dtype)
    n_layers = model.config.num_hidden_layers
    rows = []
    for item in REPAIR["induction"]["discovery"]:
        text = item["text"]
        target = item["target"]
        inputs = tok(text, return_tensors="pt")
        tid = tok.encode(" " + target, add_special_tokens=False)[0]
        pieces = pieces_of(tok, text)
        base = score(model, inputs, tid, [], 0, is_qwen)
        position_drops = []
        for position in range(len(pieces) - 1):
            blocked = score(model, inputs, tid, list(range(n_layers)), position, is_qwen)
            position_drops.append(base - blocked)
        source = next(i for i, piece in enumerate(pieces) if piece.lower() == target.lower())
        leave_drops = []
        for layer in range(n_layers):
            leave_drops.append(base - zero_source_after(model, inputs, tid, layer, source, is_qwen))
        with torch.no_grad():
            attn = model(**inputs, output_attentions=True).attentions
        last_mass = np.mean([layer[0, :, -1, :].float().mean(dim=0).cpu().numpy() for layer in attn], axis=0)
        rows.append({
            "target": target,
            "pieces": pieces,
            "baseLogit": base,
            "positionDrops": position_drops,
            "causalPosition": int(np.argmax(position_drops)),
            "source": source,
            "sourceLeaveDrops": leave_drops,
            "lastMass": last_mass.tolist(),
        })
        print(
            f"{'qwen' if is_qwen else 'gpt2'} {target} causalPos={rows[-1]['causalPosition']} "
            f"{pieces[rows[-1]['causalPosition']]} drop={max(position_drops):.2f} sourceDrop={position_drops[source]:.2f}",
            flush=True,
        )
    del model
    return rows


def main():
    torch.set_num_threads(4)
    report = {
        "gpt2": run(GPT2, torch.float32, False),
        "qwen": run(QWEN, torch.bfloat16, True),
    }
    OUT.write_text(json.dumps(report))
    summary = {}
    for name in ("gpt2", "qwen"):
        rows = report[name]
        summary[name] = {
            "causalPositions": [row["causalPosition"] for row in rows],
            "sourceIsCausal": [row["causalPosition"] == row["source"] for row in rows],
            "meanSourceDrop": float(np.mean([row["positionDrops"][row["source"]] for row in rows])),
            "meanBestDrop": float(np.mean([max(row["positionDrops"]) for row in rows])),
        }
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
