#!/usr/bin/env python3
"""Troubleshoot why the GPT-2 causal map did not carry to Qwen."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from run_xray_gap import Gpt2Instrument, QwenInstrument, ablation_profile, corr  # noqa: E402
from run_xray_gap_repair import REPAIR  # noqa: E402

OUT = ROOT / "data" / "transfer_troubleshoot.json"


def top_tokens(inst, text, k=5):
    if hasattr(inst, "encode_text"):
        inputs = inst.encode_text(text)
    else:
        inputs = inst.tok(text, return_tensors="pt")
    with torch.no_grad():
        logits = inst.model(**inputs).logits[0, -1].float()
    values, ids = torch.topk(logits, k)
    return [{"token": inst.tok.decode([int(i)]), "logit": float(v)} for v, i in zip(values, ids)]


def induction_attention(inst, text):
    if hasattr(inst, "encode_text"):
        inputs = inst.encode_text(text)
        layers = inst.model.model.layers
    else:
        inputs = inst.tok(text, return_tensors="pt")
        layers = inst.model.transformer.h
    with torch.no_grad():
        out = inst.model(**inputs, output_attentions=True)
    tokens = inst.tok.convert_ids_to_tokens(inputs["input_ids"][0])
    # Induction signature: last position attends to the token after the earlier repeat.
    # Use the second occurrence of the first content token as a coarse marker.
    scores = []
    for layer, attn in enumerate(out.attentions):
        pattern = attn[0, :, -1, :].float().mean(dim=0).cpu().numpy()
        scores.append({"layer": layer, "peakToken": int(np.argmax(pattern)), "peakMass": float(pattern.max())})
    return {"tokens": tokens, "layers": scores}


def profile_controls(inst, text, target):
    target_id = inst.target_id(target)
    base = inst.target_logit(text, target_id)
    drops = ablation_profile(inst, text, target_id, inst.n_layers)
    return {
        "baseLogit": base,
        "drops": drops.tolist(),
        "peak": int(np.argmax(drops)),
        "top": top_tokens(inst, text),
    }


def main():
    torch.set_num_threads(4)
    hold = REPAIR["induction"]["holdout"][0]
    text = hold["text"]
    target = hold["target"]
    stem = text[: text.rfind(".")].strip()
    # The repeated prompt is "clause. clause-without-object". The stem alone is the first clause.
    first = text.split(".")[0] + "."
    prefix = text[: text.rfind(" ") + 1]

    report = {"prompt": text, "target": target, "firstClause": first, "prefix": prefix}

    gpt = Gpt2Instrument()
    report["gpt2"] = {
        "full": profile_controls(gpt, text, target),
        "firstOnlyTop": top_tokens(gpt, first),
        "attention": induction_attention(gpt, text),
    }
    del gpt

    qwen = QwenInstrument()
    report["qwen"] = {
        "full": profile_controls(qwen, text, target),
        "firstOnlyTop": top_tokens(qwen, first),
        "attention": induction_attention(qwen, text),
    }

    gpt_drop = np.asarray(report["gpt2"]["full"]["drops"])
    q_drop = np.asarray(report["qwen"]["full"]["drops"])
    relative = [float(gpt_drop[int(round(j * (len(gpt_drop) - 1) / (len(q_drop) - 1)))]) for j in range(len(q_drop))]
    report["onePromptRelativeSpearman"] = corr(relative, q_drop)
    report["note"] = "If the first clause alone already predicts the target, the prompt is completion rather than induction."
    OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps({
        "gpt2Top": report["gpt2"]["full"]["top"][:3],
        "gpt2FirstTop": report["gpt2"]["firstOnlyTop"][:3],
        "gpt2Peak": report["gpt2"]["full"]["peak"],
        "qwenTop": report["qwen"]["full"]["top"][:3],
        "qwenFirstTop": report["qwen"]["firstOnlyTop"][:3],
        "qwenPeak": report["qwen"]["full"]["peak"],
        "relativeSpearman": report["onePromptRelativeSpearman"],
    }), flush=True)


if __name__ == "__main__":
    main()
