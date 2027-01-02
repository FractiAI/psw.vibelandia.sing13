"""Five-layer Inside AI engine for the charter experiments."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import torch
from ripser import ripser
from sklearn.cluster import AgglomerativeClustering
from transformer_lens import TransformerBridge

CAPITALS = {
    "France": "Paris",
    "Italy": "Rome",
    "Japan": "Tokyo",
    "Spain": "Madrid",
    "Germany": "Berlin",
    "Egypt": "Cairo",
    "Canada": "Ottawa",
    "Greece": "Athens",
    "Norway": "Oslo",
    "Poland": "Warsaw",
    "Austria": "Vienna",
    "Portugal": "Lisbon",
    "Ireland": "Dublin",
    "Sweden": "Stockholm",
    "Finland": "Helsinki",
    "Denmark": "Copenhagen",
    "Belgium": "Brussels",
    "Netherlands": "Amsterdam",
    "Hungary": "Budapest",
    "Peru": "Lima",
    "Chile": "Santiago",
    "Cuba": "Havana",
    "Kenya": "Nairobi",
    "Thailand": "Bangkok",
}


def cosine(a, b):
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))


def corr(a, b):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if a.std() < 1e-8 or b.std() < 1e-8:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def linear_cka(x, y):
    x = x - x.mean(axis=0, keepdims=True)
    y = y - y.mean(axis=0, keepdims=True)
    hsic = np.linalg.norm(x.T @ y, ord="fro") ** 2
    nx = np.linalg.norm(x.T @ x, ord="fro")
    ny = np.linalg.norm(y.T @ y, ord="fro")
    return float(hsic / ((nx * ny) + 1e-8))


def bootstrap_diff(a, b, n=2000, seed=0):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(n):
        idx = rng.integers(0, len(a), len(a))
        diffs.append(float(np.mean(a[idx] - b[idx])))
    diffs.sort()
    return {
        "mean": float(np.mean(a - b)),
        "ci95Low": float(diffs[int(0.025 * n)]),
        "ci95High": float(diffs[int(0.975 * n) - 1]),
    }


class Instrumentation:
    """Layer 1. TransformerLens access to GPT-2 activations and interventions."""

    def __init__(self):
        self.model = TransformerBridge.boot_transformers("gpt2", device="cpu")
        self.model.enable_compatibility_mode()
        self.model.eval()

    def tokens(self, text):
        return self.model.to_str_tokens(text)

    def target_id(self, word):
        ids = self.model.to_tokens(" " + word, prepend_bos=False)[0]
        return int(ids[0])

    def capture(self, text):
        logits, cache = self.model.run_with_cache(text)
        resid = np.stack(
            [cache[f"blocks.{layer}.hook_resid_post"][0, -1].detach().cpu().numpy() for layer in range(12)],
            axis=0,
        )
        attn = np.stack(
            [cache[f"blocks.{layer}.attn.hook_pattern"][0, :, -1, :].mean(axis=0).detach().cpu().numpy() for layer in range(12)],
            axis=0,
        )
        return {
            "text": text,
            "tokens": self.tokens(text),
            "resid": resid,
            "attn": attn,
            "logits": logits[0, -1].detach().cpu().numpy(),
        }

    def target_logit(self, text, target_id, hooks=None):
        hooks = hooks or []
        logits = self.model.run_with_hooks(text, fwd_hooks=hooks)
        return float(logits[0, -1, target_id])

    def ablate_layer_hook(self, layer):
        def hook(resid, hook):
            resid[:, -1, :] = 0
            return resid

        return (f"blocks.{layer}.hook_resid_post", hook)

    def mask_position_hook(self, layer, position):
        def hook(pattern, hook):
            pattern[:, :, -1, position] = 0
            denom = pattern[:, :, -1, :].sum(dim=-1, keepdim=True).clamp_min(1e-8)
            pattern[:, :, -1, :] = pattern[:, :, -1, :] / denom
            return pattern

        return (f"blocks.{layer}.attn.hook_pattern", hook)


def fingerprint(resid):
    """Layer 2. Multi-scale fingerprint from the layer trajectory of one prompt."""
    deltas = np.diff(resid, axis=0)
    step = np.linalg.norm(deltas, axis=1)
    layer_norm = np.linalg.norm(resid, axis=1)
    adjacent = [cosine(resid[i], resid[i + 1]) for i in range(len(resid) - 1)]
    return np.concatenate([step, layer_norm, np.asarray(adjacent)])


def band_vector(resid, band):
    start, end = band
    return resid[start : end + 1].mean(axis=0)


def recursive_tree(resid, bands):
    """Layer 3. Parent band versus its two child halves."""
    nodes = []
    for start, end in bands:
        parent = band_vector(resid, (start, end))
        mid = (start + end) // 2
        left = band_vector(resid, (start, mid))
        right = band_vector(resid, (mid + 1, end))
        nodes.append(
            {
                "band": [start, end],
                "scaleSelfSimilarity": cosine(parent, 0.5 * (left + right)),
            }
        )
    return nodes


def honeycomb_neighbors(vectors, k=6):
    n = len(vectors)
    graph = []
    for i in range(n):
        scored = sorted(((cosine(vectors[i], vectors[j]), j) for j in range(n) if j != i), reverse=True)
        graph.append([j for _, j in scored[: min(k, n - 1)]])
    return graph


def persistence_summary(points):
    if len(points) < 3:
        return {"h0Max": 0.0, "h1Max": 0.0}
    diagrams = ripser(np.asarray(points), maxdim=1)["dgms"]
    def max_life(diagram):
        finite = [death - birth for birth, death in diagram if np.isfinite(death)]
        return float(max(finite)) if finite else 0.0

    return {"h0Max": max_life(diagrams[0]), "h1Max": max_life(diagrams[1])}


def neuronpedia_features(text, sources, top_k):
    found = []
    for source in sources:
        payload = json.dumps(
            {
                "modelId": "gpt2-small",
                "sourceSet": "res-jb",
                "text": text,
                "selectedLayers": [source],
                "numResults": top_k,
                "ignoreBos": True,
            }
        ).encode()
        req = urllib.request.Request(
            "https://www.neuronpedia.org/api/search-all",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        last_error = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    data = json.loads(resp.read())
                for row in data.get("result", []):
                    found.append(f"{row['layer']}:{row['index']}")
                last_error = None
                break
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                last_error = exc
                time.sleep(2 * (attempt + 1))
        if last_error is not None:
            raise RuntimeError(f"Neuronpedia failed for {source}: {last_error}")
        time.sleep(0.2)
    return found


def feature_vector(feature_lists, vocab):
    index = {name: i for i, name in enumerate(vocab)}
    mat = np.zeros((len(feature_lists), len(vocab)), dtype=np.float64)
    for row, feats in enumerate(feature_lists):
        for feat in feats:
            if feat in index:
                mat[row, index[feat]] = 1.0
    return mat


def nearest_centroid_accuracy(train_x, train_y, test_x, test_y):
    labels = sorted(set(train_y))
    centroids = []
    for label in labels:
        rows = train_x[np.asarray(train_y) == label]
        centroids.append(rows.mean(axis=0))
    hits = []
    for vector, label in zip(test_x, test_y):
        scores = [cosine(vector, centroid) for centroid in centroids]
        hits.append(labels[int(np.argmax(scores))] == label)
    return hits


def cluster_labels(vectors, n_clusters):
    model = AgglomerativeClustering(n_clusters=n_clusters, metric="cosine", linkage="average")
    return model.fit_predict(vectors)


class SharedWorld:
    """Layer 4. Provenance and frozen predictions."""

    def __init__(self, path: Path):
        self.path = path
        self.state = {"structures": [], "predictions": [], "results": {}}

    def freeze(self, prediction):
        self.state["predictions"].append(prediction)

    def save(self):
        self.path.write_text(json.dumps(self.state, indent=2) + "\n")
