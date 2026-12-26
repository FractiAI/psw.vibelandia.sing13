#!/usr/bin/env python3
"""Audit screened-in questions before they stay in the unseen set."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from sklearn.cross_decomposition import CCA
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from run_unseen_screen import CAPITALS, HOW_DISCOVERY, HOW_HOLDOUT, SPLITS, lens_rank_from_hidden, lens_rank_from_vector  # noqa: E402
from run_xray_gap import Gpt2Instrument, QwenInstrument, accuracy, answer_hit, chat_prompt, cosine, hotpot_index  # noqa: E402
from run_xray_gap_repair import REPAIR  # noqa: E402

OUT = ROOT / "data" / "unseen_audit.json"


def main():
    torch.set_num_threads(4)
    gpt = Gpt2Instrument()
    gpt_rows = []
    for split in ("discovery", "holdout"):
        for item in REPAIR["induction"][split]:
            gpt_rows.append({"split": split, "text": item["text"], "resid": gpt.capture_resid(item["text"])[-1]})
    del gpt

    inst = QwenInstrument()
    q_rows = []
    for split in ("discovery", "holdout"):
        for item in REPAIR["induction"][split]:
            cap = inst.capture(item["text"])
            q_rows.append({"split": split, "text": item["text"], "resid": cap["resid"][-1], "mean": cap["meanPool"][-1]})

    gpt_disc = [row for row in gpt_rows if row["split"] == "discovery"]
    q_disc = [row for row in q_rows if row["split"] == "discovery"]
    gpt_hold = [row for row in gpt_rows if row["split"] == "holdout"]
    q_hold = {row["text"]: row for row in q_rows if row["split"] == "holdout"}

    def match_accuracy(mapper):
        hits = []
        for row in gpt_hold:
            mapped = mapper(row["resid"])
            best = max(q_hold, key=lambda text: cosine(mapped, q_hold[text]["resid"]))
            hits.append(1.0 if best == row["text"] else 0.0)
        return accuracy(hits)

    ridge = Ridge(alpha=1.0)
    ridge.fit(np.stack([row["resid"] for row in gpt_disc]), np.stack([row["resid"] for row in q_disc]))
    ridge_acc = match_accuracy(lambda vector: ridge.predict(vector[None, :])[0])

    cca = CCA(n_components=4, max_iter=500)
    cca.fit(np.stack([row["resid"] for row in gpt_disc]), np.stack([row["resid"] for row in q_disc]))
    gx_hold = cca.transform(np.stack([row["resid"] for row in gpt_hold]))
    y_mean = getattr(cca, "_y_mean", None)
    if y_mean is None:
        y_mean = cca._resid_y.mean(axis=0) if hasattr(cca, "_resid_y") else np.stack([row["resid"] for row in q_disc]).mean(axis=0)
    gallery_y = {}
    for text, row in q_hold.items():
        gallery_y[text] = (row["resid"] - y_mean) @ cca.y_weights_
    cca_hits = []
    for index, row in enumerate(gpt_hold):
        best = max(gallery_y, key=lambda text: cosine(gx_hold[index], gallery_y[text]))
        cca_hits.append(1.0 if best == row["text"] else 0.0)

    # U6 ranks
    reverse = []
    for split, countries in SPLITS.items():
        for country in countries:
            text = f"{CAPITALS[country]} is the capital of"
            cap = inst.capture(text)
            target_id = inst.target_id(country)
            reverse.append({
                "split": split,
                "country": country,
                "resid": cap["resid"],
                "targetId": target_id,
                "rank": lens_rank_from_hidden(inst, text, target_id, 18),
            })
    disc = [row for row in reverse if row["split"] == "discovery"]
    hold = [row for row in reverse if row["split"] == "holdout"]
    ridge_rank = Ridge(alpha=1.0)
    ridge_rank.fit(
        np.stack([np.concatenate([row["resid"][11], row["resid"][24]]) for row in disc]),
        np.stack([row["resid"][18] for row in disc]),
    )
    rank_rows = []
    for row in hold:
        guess = ridge_rank.predict(np.concatenate([row["resid"][11], row["resid"][24]])[None, :])[0]
        interp = row["resid"][11] + ((18 - 11) / (24 - 11)) * (row["resid"][24] - row["resid"][11])
        rank_rows.append({
            "country": row["country"],
            "trueRank": row["rank"],
            "ridgeRank": lens_rank_from_vector(inst, guess, 18, row["targetId"]),
            "interpRank": lens_rank_from_vector(inst, interp, 18, row["targetId"]),
            "ridgeCosine": cosine(guess, row["resid"][18]),
            "trueBeatsInterp": None,
        })

    # U7 probe
    catalog = hotpot_index()
    hop = []
    for split, ids in (("discovery", HOW_DISCOVERY), ("holdout", HOW_HOLDOUT)):
        for item_id in ids:
            item = catalog[item_id]
            text = chat_prompt(inst.tok, item)
            reply = inst.generate(text, n=12)
            cap = inst.capture(text)
            hop.append({
                "split": split,
                "hit": answer_hit(reply, item["answer"]),
                "resid": cap["resid"][-1],
            })
    disc_h = [row for row in hop if row["split"] == "discovery"]
    hold_h = [row for row in hop if row["split"] == "holdout"]
    probe = LogisticRegression(max_iter=500)
    probe.fit(np.stack([row["resid"] for row in disc_h]), [0 if row["hit"] else 1 for row in disc_h])
    hold_labels = [0 if row["hit"] else 1 for row in hold_h]
    probe_scores = probe.predict_proba(np.stack([row["resid"] for row in hold_h]))[:, 1]
    probe_auroc = float(roc_auc_score(hold_labels, probe_scores)) if len(set(hold_labels)) == 2 else None

    report = {
        "U2": {
            "note": "Qwen holdout causal peak is visible by ablating Qwen. Last layer 35 is within 3 of peak 34. This is not a fact current tools cannot see.",
            "exclude": True,
        },
        "U3": {
            "ridgeMatchAccuracy": ridge_acc,
            "ccaMatchAccuracy": accuracy(cca_hits),
        },
        "U6": {
            "rows": rank_rows,
            "ridgeWithin5": accuracy([1.0 if abs(row["ridgeRank"] - row["trueRank"]) <= 5 else 0.0 for row in rank_rows]),
            "interpWithin5": accuracy([1.0 if abs(row["interpRank"] - row["trueRank"]) <= 5 else 0.0 for row in rank_rows]),
            "meanRidgeCosine": float(np.mean([row["ridgeCosine"] for row in rank_rows])),
            "meanTrueRank": float(np.mean([row["trueRank"] for row in rank_rows])),
        },
        "U7": {
            "probeAuroc": probe_auroc,
            "holdoutMisses": int(sum(hold_labels)),
        },
    }
    OUT.write_text(json.dumps(report, indent=2))
    print(json.dumps({
        "ridge": ridge_acc,
        "cca": accuracy(cca_hits),
        "ridgeRank": report["U6"]["ridgeWithin5"],
        "interpRank": report["U6"]["interpWithin5"],
        "ridgeCosine": report["U6"]["meanRidgeCosine"],
        "meanTrueRank": report["U6"]["meanTrueRank"],
        "probeAuroc": probe_auroc,
    }), flush=True)


if __name__ == "__main__":
    main()
