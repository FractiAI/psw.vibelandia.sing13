#!/usr/bin/env python3
"""GPT-2 stack receipt: TransformerLens, Neuronpedia SAE, clustering, CKA, persistent homology."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from engine import (  # noqa: E402
    CAPITALS,
    Instrumentation,
    cluster_labels,
    feature_vector,
    fingerprint,
    linear_cka,
    nearest_centroid_accuracy,
    neuronpedia_features,
    persistence_summary,
)

SEAL = json.loads((ROOT / "data" / "seal.json").read_text())
OUT = ROOT / "data" / "gpt2_stack_report.json"


def prompt(family, country):
    city = CAPITALS[country]
    if family == "direct":
        return f"The capital of {country} is", city
    if family == "paraphrase":
        return f"{country}'s capital city is", city
    return f"{city} is the capital of", country


def main():
    started = time.time()
    torch.set_num_threads(4)
    inst = Instrumentation()
    rows = []
    for split in ("discovery", "holdout"):
        for family in ("direct", "paraphrase", "reverse"):
            for country in SEAL["splits"][split]:
                text, target = prompt(family, country)
                cap = inst.capture(text)
                target_id = inst.target_id(target)
                top = inst.model.to_string(int(np.argmax(cap["logits"])))
                row = {
                    "split": split,
                    "family": family,
                    "country": country,
                    "text": text,
                    "target": target,
                    "resid": cap["resid"],
                    "attn": cap["attn"],
                    "fingerprint": fingerprint(cap["resid"]),
                    "topToken": top,
                    "hit": target.lower() in top.lower(),
                    "targetLogit": float(cap["logits"][target_id]),
                }
                rows.append(row)
                print(f"tl {len(rows)} {split} {family} {country} hit={row['hit']} top={top!r}", flush=True)

    sae_ok = True
    sae_error = None
    for row in rows:
        if row["family"] != "direct":
            row["sae"] = []
            continue
        try:
            row["sae"] = neuronpedia_features(row["text"], SEAL["neuronpedia"]["sources"], SEAL["neuronpedia"]["topK"])
            print(f"neuronpedia {row['split']} {row['country']} n={len(row['sae'])}", flush=True)
        except Exception as exc:
            sae_ok = False
            sae_error = str(exc)
            row["sae"] = []
            print(f"neuronpedia failed {exc}", flush=True)
            break

    direct = [row for row in rows if row["family"] == "direct"]
    disc = [row for row in direct if row["split"] == "discovery"]
    hold = [row for row in direct if row["split"] == "holdout"]
    labels_train = [row["country"] for row in disc]
    labels_test = [row["country"] for row in hold]
    act_hits = nearest_centroid_accuracy(
        np.stack([row["resid"][-1] for row in disc]),
        labels_train,
        np.stack([row["resid"][-1] for row in hold]),
        labels_test,
    )
    fp_hits = nearest_centroid_accuracy(
        np.stack([row["fingerprint"] for row in disc]),
        labels_train,
        np.stack([row["fingerprint"] for row in hold]),
        labels_test,
    )
    sae_hits = None
    if sae_ok:
        vocab = sorted({feat for row in disc + hold for feat in row["sae"]})
        sae_hits = nearest_centroid_accuracy(
            feature_vector([row["sae"] for row in disc], vocab),
            labels_train,
            feature_vector([row["sae"] for row in hold], vocab),
            labels_test,
        )
    clusters = cluster_labels(np.stack([row["resid"][-1] for row in disc + hold]), 2)
    early = np.stack([row["resid"][2] for row in hold])
    late = np.stack([row["resid"][-1] for row in hold])
    points = np.stack([row["resid"].mean(axis=0) for row in disc + hold])
    homology = persistence_summary(points)
    report = {
        "schema": "fsi-inside-ai-gpt2-stack/v1",
        "modelId": "gpt2",
        "instrumentation": "TransformerLens TransformerBridge",
        "capability": {
            "discoveryDirectHitRate": float(np.mean([row["hit"] for row in disc])),
            "holdoutDirectHitRate": float(np.mean([row["hit"] for row in hold])),
            "holdoutTopTokens": [row["topToken"] for row in hold],
        },
        "baselinesRun": {
            "transformerLens": True,
            "neuronpediaSae": sae_ok,
            "neuronpediaError": sae_error,
            "clustering": True,
            "cka": True,
            "persistentHomology": True,
        },
        "countryReadout": {
            "activationAccuracy": float(np.mean(act_hits)),
            "fingerprintAccuracy": float(np.mean(fp_hits)),
            "neuronpediaSaeAccuracy": None if sae_hits is None else float(np.mean(sae_hits)),
            "clusterCount": int(len(set(clusters.tolist()))),
        },
        "ckaEarlyLateHoldout": linear_cka(early, late),
        "persistentHomology": homology,
        "note": "This receipt runs the named GPT-2 stack. GPT-2 does not produce the capital, so it is not the primary visibility test.",
        "elapsedSec": time.time() - started,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print("STACK", json.dumps(report["baselinesRun"]), "elapsed", round(report["elapsedSec"], 1), flush=True)


if __name__ == "__main__":
    main()
