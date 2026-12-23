#!/usr/bin/env python3
"""Repair the invalid path score and the untested transfer row."""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from run_xray_gap import (  # noqa: E402
    HOW_DISCOVERY,
    HOW_HOLDOUT,
    LINE,
    QwenInstrument,
    Gpt2Instrument,
    ablation_profile,
    accuracy,
    answer_hit,
    bootstrap_diff,
    chat_prompt,
    corr,
    hotpot_index,
    linear_cka,
)
from xray_features import departure_profile  # noqa: E402

REPAIR = json.loads((ROOT / "data" / "seal_repair.json").read_text())
OUT = ROOT / "data" / "xray_gap_repair_report.json"
PROGRESS = ROOT / "data" / "progress_repair.json"


def mark(message):
    PROGRESS.write_text(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "message": message}, indent=2))
    print(message, flush=True)


def find_span(tok, text, phrase):
    ids = tok(text)["input_ids"]
    pieces = [tok.decode([token_id]) for token_id in ids]
    acc = ""
    bounds = []
    for piece in pieces:
        bounds.append((len(acc), len(acc) + len(piece)))
        acc += piece
    idx = acc.find(phrase)
    if idx < 0:
        return None, None
    end_char = idx + len(phrase) - 1
    start = next(i for i, (a, b) in enumerate(bounds) if a <= idx < b)
    end = next(i for i, (a, b) in enumerate(bounds) if a <= end_char < b)
    return start, end


def within_hits(rows, key):
    hits = []
    for row in rows:
        if row["patchPeak"] is None or row[key] is None:
            continue
        hits.append(1.0 if abs(row[key] - row["patchPeak"]) <= LINE["causeWithinLayers"] else 0.0)
    return hits


def departure_profile_gpt(resid):
    from run_xray_gap import departure_profile_gpt as gpt_departure

    return gpt_departure(resid)


def main():
    started = time.time()
    torch.set_num_threads(4)
    mark("repair load qwen")
    inst = QwenInstrument()
    catalog = hotpot_index()
    rows = []
    for split, ids in (("discovery", HOW_DISCOVERY), ("holdout", HOW_HOLDOUT)):
        for item_id in ids:
            item = catalog[item_id]
            text = chat_prompt(inst.tok, item)
            reply = inst.generate(text, n=12)
            hit = answer_hit(reply, item["answer"])
            target_id = inst.first_id(item["answer"])
            cap = inst.capture(text, attentions=True, keep_states=True)
            start, end = find_span(inst.tok, text, item["bridgeTitle"])
            base = inst.target_logit(text, target_id)
            patch_gain = []
            if start is not None:
                for layer in range(inst.n_layers):
                    source = cap["states"][layer][start : end + 1].mean(axis=0)
                    patch_gain.append(inst.target_logit(text, target_id, layer, patch=source) - base)
            patch_peak = int(np.argmax(patch_gain)) if patch_gain else None
            attn_peak = None
            if cap["attn"] is not None and start is not None:
                attn_peak = int(np.argmax(cap["attn"][:, start : end + 1].sum(axis=1)))
            lens_peak = None
            if start is not None:
                ranks = inst.lens_ranks(cap["states"], len(cap["tokens"]) - 1, inst.first_id(item["bridgeTitle"]))
                lens_peak = int(np.argmin(ranks))
            rows.append({
                "split": split,
                "id": item_id,
                "hit": hit,
                "reply": reply,
                "bridgeTitle": item["bridgeTitle"],
                "bridgeSpan": None if start is None else [start, end],
                "patchPeak": patch_peak,
                "attnPeak": attn_peak,
                "lensPeak": lens_peak,
                "lastLayer": inst.n_layers - 1,
                "fractisiPeak": int(np.argmax(departure_profile(cap["resid"]))),
            })
            print(f"path {split} {item_id} hit={hit} span={rows[-1]['bridgeSpan']} patch={patch_peak} attn={attn_peak} lens={lens_peak} fsi={rows[-1]['fractisiPeak']}", flush=True)

    hold = [row for row in rows if row["split"] == "holdout" and row["hit"] and row["patchPeak"] is not None]
    attn_hits = within_hits(hold, "attnPeak")
    lens_hits = within_hits(hold, "lensPeak")
    last_hits = within_hits(hold, "lastLayer")
    fsi_hits = within_hits(hold, "fractisiPeak")
    current = {
        "attention": accuracy(attn_hits),
        "lens": accuracy(lens_hits),
        "lastLayer": accuracy(last_hits),
    }
    best_name = max(current, key=current.get)
    best_hits = {"attention": attn_hits, "lens": lens_hits, "lastLayer": last_hits}[best_name]
    interval = bootstrap_diff(fsi_hits, best_hits, seed=7) if fsi_hits else None
    g2 = {
        "measuredHoldoutHits": len(hold),
        "attentionHitRate": current["attention"],
        "lensHitRate": current["lens"],
        "lastLayerHitRate": current["lastLayer"],
        "fractisiHitRate": accuracy(fsi_hits),
        "fractisiPeaks": [row["fractisiPeak"] for row in hold],
        "patchPeaks": [row["patchPeak"] for row in hold],
        "bestCurrent": best_name,
        "fractisiMinusBest": interval,
        "eligible": len(hold) >= 6 and max(current.values()) < LINE["pathHitRate"],
        "rows": rows,
    }
    g2["fractisiWin"] = bool(
        g2["eligible"]
        and g2["fractisiHitRate"] >= LINE["pathHitRate"]
        and g2["fractisiHitRate"] > max(current.values())
        and interval is not None
        and interval["ci95Low"] > 0
    )

    mark("repair induction transfer")
    del inst
    gc.collect()
    gpt = Gpt2Instrument()
    gpt_rows = []
    items = [("discovery", item) for item in REPAIR["induction"]["discovery"]] + [("holdout", item) for item in REPAIR["induction"]["holdout"]]
    for split, item in items:
        target_id = gpt.target_id(item["target"])
        resid = gpt.capture_resid(item["text"])
        profile = ablation_profile(gpt, item["text"], target_id, gpt.n_layers)
        gpt_rows.append({
            "split": split,
            "text": item["text"],
            "target": item["target"],
            "hit": bool(gpt.hit(item["text"], item["target"])),
            "resid": resid,
            "profile": profile,
            "departure": departure_profile_gpt(resid),
        })
        print(f"gpt2 repair {split} hit={gpt_rows[-1]['hit']} {item['target']}", flush=True)
    del gpt
    gc.collect()

    inst = QwenInstrument()
    qwen_rows = []
    for split, item in items:
        target_id = inst.target_id(item["target"])
        cap = inst.capture(item["text"])
        profile = ablation_profile(inst, item["text"], target_id, inst.n_layers)
        reply = inst.generate(item["text"], n=2)
        qwen_rows.append({
            "split": split,
            "text": item["text"],
            "target": item["target"],
            "hit": item["target"].lower() in reply.lower(),
            "resid": cap["resid"],
            "profile": profile,
            "departure": departure_profile(cap["resid"]),
        })
        print(f"qwen repair {split} hit={qwen_rows[-1]['hit']} {item['target']}", flush=True)

    gpt_disc = [row for row in gpt_rows if row["split"] == "discovery"]
    gpt_hold = [row for row in gpt_rows if row["split"] == "holdout"]
    q_disc = [row for row in qwen_rows if row["split"] == "discovery"]
    q_hold = [row for row in qwen_rows if row["split"] == "holdout"]
    gpt_profile = np.mean([row["profile"] for row in gpt_hold], axis=0)
    qwen_profile = np.mean([row["profile"] for row in q_hold], axis=0)
    layers = q_hold[0]["resid"].shape[0]
    cka = np.zeros((gpt_hold[0]["resid"].shape[0], layers))
    for i in range(cka.shape[0]):
        gx = np.stack([row["resid"][i] for row in gpt_disc])
        for j in range(layers):
            qx = np.stack([row["resid"][j] for row in q_disc])
            cka[i, j] = linear_cka(gx, qx)
    transferred = [float(gpt_profile[int(np.argmax(cka[:, j]))]) for j in range(layers)]
    relative = [float(gpt_profile[int(round(j * (len(gpt_profile) - 1) / (layers - 1)))]) for j in range(layers)]
    gpt_dep = np.mean([row["departure"] for row in gpt_disc], axis=0)
    q_dep = np.mean([row["departure"] for row in q_disc], axis=0)
    fsi_transfer = []
    for j in range(layers):
        gi = int(np.argmin([abs(float(gpt_dep[i]) - float(q_dep[j])) for i in range(len(gpt_dep))]))
        fsi_transfer.append(float(gpt_profile[gi]))
    gpt_hit = accuracy([1.0 if row["hit"] else 0.0 for row in gpt_hold])
    qwen_hit = accuracy([1.0 if row["hit"] else 0.0 for row in q_hold])
    g9 = {
        "gpt2HoldoutHitRate": gpt_hit,
        "qwenHoldoutHitRate": qwen_hit,
        "ckaSpearman": corr(transferred, qwen_profile),
        "relativeSpearman": corr(relative, qwen_profile),
        "fractisiSpearman": corr(fsi_transfer, qwen_profile),
        "gpt2Profile": gpt_profile.tolist(),
        "qwenProfile": qwen_profile.tolist(),
    }
    g9["currentBest"] = max(g9["ckaSpearman"], g9["relativeSpearman"])
    g9["eligible"] = gpt_hit >= 0.5 and qwen_hit >= 0.5 and g9["currentBest"] < LINE["transferSpearman"]
    g9["fractisiWin"] = bool(
        g9["eligible"]
        and g9["fractisiSpearman"] >= LINE["transferSpearman"]
        and g9["fractisiSpearman"] > g9["currentBest"]
    )

    wins = [key for key, value in (("G2", g2), ("G9", g9)) if value["fractisiWin"]]
    report = {
        "schema": "fsi-inside-ai-xray-gap-repair/v1",
        "sealedAt": REPAIR["sealedAt"],
        "G2": g2,
        "G9": g9,
        "fractisiWins": wins,
        "shortAnswer": "Yes" if wins else "No",
        "elapsedSec": time.time() - started,
    }
    OUT.write_text(json.dumps(report, indent=2))
    mark(f"repair done wins={wins} short={report['shortAnswer']}")


if __name__ == "__main__":
    main()
