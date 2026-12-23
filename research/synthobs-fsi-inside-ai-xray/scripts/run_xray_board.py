#!/usr/bin/env python3
"""Organizational X-ray: predict where a four-binding relation recurs."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEAL = json.loads((DATA / "xray_seal.json").read_text())
CASES = json.loads((DATA / SEAL["casesFile"]).read_text())
OUT = DATA / "xray_report.json"
MODEL = os.environ.get("FSI_MODEL", SEAL["modelDir"])
BANDS = [tuple(band) for band in SEAL["bands"]]


def chat(tok, user):
    return tok.apply_chat_template(
        [{"role": "user", "content": user}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


def prompt_for(case):
    block = "\n".join(item["statement"] for item in case["statements"])
    return "Read the statements.\n\n" + block


def char_span(offsets, start, end):
    hits = [i for i, (a, b) in enumerate(offsets) if b > a and a < end and b > start]
    if not hits:
        return None
    return hits[0], hits[-1]


def statement_spans(text, offsets, statements):
    spans = []
    cursor = 0
    for item in statements:
        pos = text.find(item["statement"], cursor)
        if pos < 0:
            return None
        span = char_span(offsets, pos, pos + len(item["statement"]))
        if span is None:
            return None
        spans.append(span)
        cursor = pos + len(item["statement"])
    return spans


def capture(model, tok, case):
    text = chat(tok, prompt_for(case))
    encoded = tok(text, return_tensors="pt", return_offsets_mapping=True)
    offsets = encoded.pop("offset_mapping")[0].tolist()
    spans = statement_spans(text, offsets, case["statements"])
    if spans is None:
        raise RuntimeError(f"statement span missing for {case['id']}")
    with torch.inference_mode():
        out = model(**encoded, output_hidden_states=True)
    # layer_states[layer][statement] = mean residual, layer 1..36
    layer_states = []
    for layer in range(1, 37):
        hidden = out.hidden_states[layer][0].float().cpu().numpy()
        layer_states.append(
            np.stack([hidden[start : end + 1].mean(axis=0) for start, end in spans], axis=0)
        )
    return np.stack(layer_states, axis=0)


def cosine_matrix(vectors):
    norms = np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-8
    unit = vectors / norms
    return unit @ unit.T


def fingerprint_from_layers(layer_states, start, end):
    mats = [cosine_matrix(layer_states[layer - 1]) for layer in range(start, end + 1)]
    mean = np.mean(np.stack(mats, axis=0), axis=0)
    tri = mean[np.triu_indices(4, k=1)]
    return tri, mean


def band_activation(layer_states, start, end):
    chunk = layer_states[start - 1 : end]
    return chunk.mean(axis=(0, 1))


def corr(a, b):
    if np.std(a) < 1e-8 or np.std(b) < 1e-8:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def cosine(a, b):
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))


def fingerprints(layer_states):
    out = {}
    for start, end in BANDS:
        tri, _ = fingerprint_from_layers(layer_states, start, end)
        mid = start + 2
        left, _ = fingerprint_from_layers(layer_states, start, mid)
        right, _ = fingerprint_from_layers(layer_states, mid + 1, end)
        out[(start, end)] = {
            "tri": tri,
            "scale": corr(tri, 0.5 * (left + right)),
            "activation": band_activation(layer_states, start, end),
        }
    return out


def mean_pairwise_corr(vectors):
    scores = []
    for i in range(len(vectors)):
        for j in range(i + 1, len(vectors)):
            scores.append(corr(vectors[i], vectors[j]))
    return float(np.mean(scores)) if scores else 0.0


def mean_pairwise_cosine(vectors):
    scores = []
    for i in range(len(vectors)):
        for j in range(i + 1, len(vectors)):
            scores.append(cosine(vectors[i], vectors[j]))
    return float(np.mean(scores)) if scores else 0.0


def cluster_stability(vectors):
    # Average-linkage split into two clusters, then within minus between cosine.
    n = len(vectors)
    clusters = [{i} for i in range(n)]
    sim = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            sim[i, j] = cosine(vectors[i], vectors[j])
    while len(clusters) > 2:
        best = None
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                vals = [sim[a, b] for a in clusters[i] for b in clusters[j]]
                score = float(np.mean(vals))
                if best is None or score > best[0]:
                    best = (score, i, j)
        _, i, j = best
        merged = clusters[i] | clusters[j]
        clusters = [cluster for k, cluster in enumerate(clusters) if k not in (i, j)]
        clusters.append(merged)
    left, right = clusters
    within = [sim[a, b] for group in (left, right) for a in group for b in group if a < b]
    between = [sim[a, b] for a in left for b in right]
    if not within or not between:
        return 0.0
    return float(np.mean(within) - np.mean(between))


def choose_band(scores):
    best = max(scores)
    for band, score in zip(BANDS, scores):
        if score == best:
            return band
    return BANDS[0]


def bootstrap_diff(a, b, n, seed):
    rng = np.random.default_rng(seed)
    diffs = []
    a = np.asarray(a)
    b = np.asarray(b)
    for _ in range(n):
        idx = rng.integers(0, len(a), len(a))
        diffs.append(float(np.mean(a[idx] - b[idx])))
    diffs = np.sort(diffs)
    return {
        "mean": float(np.mean(a - b)),
        "ci95Low": float(diffs[int(0.025 * n)]),
        "ci95High": float(diffs[int(0.975 * n) - 1]),
    }


def main():
    started = time.time()
    torch.set_num_threads(int(SEAL["threads"]))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16)
    model.eval()

    captured = {"discovery": [], "holdout": []}
    raw = {"discovery": [], "holdout": []}
    for split in ("discovery", "holdout"):
        for i, case in enumerate(CASES[split]):
            states = capture(model, tok, case)
            raw[split].append(states)
            captured[split].append(fingerprints(states))
            print(f"{split} {i+1}/{len(CASES[split])}", flush=True)

    discovery_scores = []
    activation_scores = []
    cluster_scores = []
    for band in BANDS:
        tris = [row[band]["tri"] for row in captured["discovery"]]
        scales = [row[band]["scale"] for row in captured["discovery"]]
        acts = [row[band]["activation"] for row in captured["discovery"]]
        recurrence = mean_pairwise_corr(tris)
        scale = float(np.mean(scales))
        discovery_scores.append(recurrence * max(scale, 0.0))
        activation_scores.append(mean_pairwise_cosine(acts))
        cluster_scores.append(cluster_stability(acts))

    fractisi_band = choose_band(discovery_scores)
    activation_band = choose_band(activation_scores)
    cluster_band = choose_band(cluster_scores)

    discovery_mean = {
        band: np.mean(np.stack([row[band]["tri"] for row in captured["discovery"]]), axis=0)
        for band in BANDS
    }

    def holdout_scores(band):
        return [corr(row[band]["tri"], discovery_mean[band]) for row in captured["holdout"]]

    fractisi_hold = holdout_scores(fractisi_band)
    activation_hold = holdout_scores(activation_band)
    cluster_hold = holdout_scores(cluster_band)

    rng = np.random.default_rng(323)
    shuffled_scores = []
    n_hold = len(raw["holdout"])
    for i in range(n_hold):
        shuffled = raw["holdout"][i].copy()
        for slot in range(4):
            donor = int(rng.integers(0, n_hold - 1))
            if donor >= i:
                donor += 1
            shuffled[:, slot, :] = raw["holdout"][donor][:, slot, :]
        tri, _ = fingerprint_from_layers(shuffled, fractisi_band[0], fractisi_band[1])
        shuffled_scores.append(corr(tri, discovery_mean[fractisi_band]))

    n_boot = int(SEAL["bootstrap"])
    vs_activation = bootstrap_diff(fractisi_hold, activation_hold, n_boot, 323)
    vs_cluster = bootstrap_diff(fractisi_hold, cluster_hold, n_boot, 324)
    vs_shuffle = bootstrap_diff(fractisi_hold, shuffled_scores, n_boot, 325)
    best_baseline = activation_hold if np.mean(activation_hold) >= np.mean(cluster_hold) else cluster_hold
    vs_best = bootstrap_diff(fractisi_hold, best_baseline, n_boot, 326)
    adds = bool(
        vs_activation["ci95Low"] > 0
        and vs_cluster["ci95Low"] > 0
        and vs_shuffle["ci95Low"] > 0
    )
    report = {
        "schema": "fsi-inside-ai-xray/v1",
        "question": SEAL["question"],
        "sealedAt": SEAL["sealedAt"],
        "modelId": SEAL["modelId"],
        "discoveryBandScores": {
            "fractisi": {f"{a}-{b}": discovery_scores[i] for i, (a, b) in enumerate(BANDS)},
            "activation": {f"{a}-{b}": activation_scores[i] for i, (a, b) in enumerate(BANDS)},
            "cluster": {f"{a}-{b}": cluster_scores[i] for i, (a, b) in enumerate(BANDS)},
        },
        "predictedBands": {
            "fractisi": list(fractisi_band),
            "activation": list(activation_band),
            "cluster": list(cluster_band),
        },
        "holdoutRelationalRecurrence": {
            "fractisi": float(np.mean(fractisi_hold)),
            "activationBand": float(np.mean(activation_hold)),
            "clusterBand": float(np.mean(cluster_hold)),
        },
        "fractisiMinusActivation": vs_activation,
        "fractisiMinusCluster": vs_cluster,
        "fractisiMinusBestBaseline": vs_best,
        "shuffleRecurrence": float(np.mean(shuffled_scores)),
        "fractisiMinusShuffle": vs_shuffle,
        "holdoutScores": {
            "fractisi": fractisi_hold,
            "activationBand": activation_hold,
            "clusterBand": cluster_hold,
            "shuffle": shuffled_scores,
        },
        "fractisiAddsVisibility": adds,
        "shortAnswer": "Yes" if adds else "No",
        "exploratory": True,
        "elapsedSec": time.time() - started,
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(
        "SHORT",
        report["shortAnswer"],
        "bands",
        report["predictedBands"],
        "holdout",
        report["holdoutRelationalRecurrence"],
        "shuffle",
        round(report["shuffleRecurrence"], 4),
        flush=True,
    )


if __name__ == "__main__":
    main()
