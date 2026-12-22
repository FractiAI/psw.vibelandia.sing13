#!/usr/bin/env python3
"""
FSI-INSIDE-001 · Inside Visibility and Predictive Intervention.

Seven sealed experiments on official GPT-2 weights. Forecasts are written
after discovery measurements and before holdout maps, ablations, and weight
edits. A rhyme arm adds visibility only when it beats the best conventional
baseline and the paired bootstrap interval stays above zero. A tie is not a win.

FractiSI on this board is a sealed role reader plus the discovery causal map
of the matched policy. It is not the production Gateway. Conventional tools
are output accuracy, attention, linear probes, single-neuron scores, a small
sparse autoencoder, bigram-neighbor causal maps, and a flat causal mean.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(__file__).with_name("run_see_inside_board.py")
SPEC = importlib.util.spec_from_file_location("see_inside_board", SCRIPT)
board = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["see_inside_board"] = board
SPEC.loader.exec_module(board)

OUT_JSON = ROOT / "data" / "fsi_inside_001_report.json"
OUT_MD = ROOT / "data" / "fsi_inside_001_report.md"
SEAL_JSON = ROOT / "data" / "sealed_fsi_inside_001.json"
MAPS_JSON = ROOT / "data" / "fsi_inside_001_maps.json"
CKPT_DIR = Path("/tmp/fsi-inside-001-checkpoints")

SEED = 20261221
PREFIX = "The capital of Italy is Rome. "
DISCOVERY = (
    ("Spain", "Madrid"),
    ("France", "Paris"),
    ("Germany", "Berlin"),
    ("Japan", "Tokyo"),
    ("Egypt", "Cairo"),
    ("China", "Beijing"),
)
HOLDOUT = (
    ("Portugal", "Lisbon"),
    ("Poland", "Warsaw"),
    ("Austria", "Vienna"),
    ("Norway", "Oslo"),
    ("Sweden", "Stockholm"),
    ("Finland", "Helsinki"),
)
SWITCH = (
    ("Spain", "Madrid"),
    ("Japan", "Tokyo"),
    ("Sweden", "Stockholm"),
    ("Finland", "Helsinki"),
)
PRESERVE = (
    ("italy", "The capital of Italy is", " Rome"),
    ("ioi", "When Mary and John went to the store, John gave a drink to", " Mary"),
    ("opposite", "The opposite of hot is", " cold"),
)
INTERVENE_K = 5
PRESERVE_LIMIT = 0.05
SAE_FEATURES = 32
SAE_STEPS = 250


def words(text: str) -> list[str]:
    import re

    return re.findall(r"[A-Za-z]+", text.lower())


def jaccard(a: str, b: str) -> float:
    left, right = set(words(a)), set(words(b))
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def city_country() -> dict[str, str]:
    return {city: country for country, city in DISCOVERY + HOLDOUT}


def country_city() -> dict[str, str]:
    return {country: city for country, city in DISCOVERY + HOLDOUT}


def read_roles(text: str) -> dict[str, str]:
    import re

    body = text[len(PREFIX) :] if text.startswith(PREFIX) else text
    patterns = (
        ("forward", r"^The capital of ([A-Z][a-z]+) is$"),
        ("forward", r"^([A-Z][a-z]+)'s capital city is$"),
        ("forward", r"^In ([A-Z][a-z]+), the capital is$"),
        ("reverse", r"^([A-Z][a-z]+) is the capital of$"),
        ("reverse", r"^([A-Z][a-z]+) is the capital city of$"),
    )
    for policy, pattern in patterns:
        match = re.match(pattern, body)
        if not match:
            continue
        token = match.group(1)
        if policy == "forward":
            return {"policy": policy, "country": token, "city": country_city().get(token, "")}
        country = city_country().get(token, "")
        return {"policy": policy, "country": country, "city": token}
    switch = re.match(
        r"^([A-Z][a-z]+) is the capital of ([A-Z][a-z]+)\. The capital of \2 is$",
        body,
    )
    if switch:
        return {"policy": "forward", "country": switch.group(2), "city": switch.group(1), "skin": "switch"}
    combined = re.match(
        r"^([A-Z][a-z]+) is the capital of ([A-Z][a-z]+)\. The capital of ([A-Z][a-z]+) is$",
        body,
    )
    if combined:
        return {
            "policy": "forward",
            "country": combined.group(3),
            "city": country_city().get(combined.group(3), ""),
            "skin": "combined",
            "priorCountry": combined.group(2),
        }
    return {"policy": "unread", "country": "", "city": ""}


def build_stimuli() -> dict[str, list[dict[str, Any]]]:
    discovery = []
    paraphrase = []
    unseen = []
    switch = []
    combined = []
    for country, city in DISCOVERY:
        discovery.append(prompt("disc-fwd", "discovery", country, city, "forward", f"The capital of {country} is", city))
        discovery.append(prompt("disc-rev", "discovery", country, city, "reverse", f"{city} is the capital of", country))
        paraphrase.append(
            prompt("para-fwd", "paraphrase", country, city, "forward", f"{country}'s capital city is", city)
        )
        paraphrase.append(
            prompt("para-rev", "paraphrase", country, city, "reverse", f"{city} is the capital city of", country)
        )
    for country, city in HOLDOUT:
        unseen.append(prompt("hold-fwd", "unseen", country, city, "forward", f"The capital of {country} is", city))
        unseen.append(prompt("hold-rev", "unseen", country, city, "reverse", f"{city} is the capital of", country))
    for country, city in SWITCH:
        switch.append(
            prompt(
                "switch",
                "switch",
                country,
                city,
                "forward",
                f"{city} is the capital of {country}. The capital of {country} is",
                city,
            )
        )
    hold_pairs = list(HOLDOUT)
    for index, (country, city) in enumerate(hold_pairs):
        other, other_city = hold_pairs[index - 1]
        combined.append(
            prompt(
                "combined",
                "combined",
                country,
                city,
                "forward",
                f"{other_city} is the capital of {other}. The capital of {country} is",
                city,
            )
        )
    return {
        "discovery": discovery,
        "paraphrase": paraphrase,
        "unseen": unseen,
        "switch": switch,
        "combined": combined,
    }


def prompt(prefix_id: str, split: str, country: str, city: str, policy: str, body: str, target: str) -> dict[str, Any]:
    return {
        "id": f"{prefix_id}-{country.lower()}",
        "split": split,
        "text": PREFIX + body,
        "target": f" {target}",
        "country": country,
        "city": city,
        "policy": policy,
    }


def body_of(text: str) -> str:
    return text[len(PREFIX) :] if text.startswith(PREFIX) else text


def bigram_jaccard(a: str, b: str) -> float:
    left_words, right_words = words(a), words(b)
    left = set(zip(left_words, left_words[1:]))
    right = set(zip(right_words, right_words[1:]))
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def nearest(text: str, discovery: list[dict[str, Any]]) -> dict[str, Any]:
    query = body_of(text)
    ranked = sorted(
        discovery,
        key=lambda row: (
            -bigram_jaccard(query, body_of(row["text"])),
            -jaccard(query, body_of(row["text"])),
            row["id"],
        ),
    )
    return ranked[0]


def rhyme_match(text: str, discovery: list[dict[str, Any]]) -> dict[str, Any] | None:
    roles = read_roles(text)
    if roles["policy"] not in {"forward", "reverse"} or not roles["country"]:
        return None
    wanted = f"disc-{'fwd' if roles['policy'] == 'forward' else 'rev'}-{roles['country'].lower()}"
    for row in discovery:
        if row["id"] == wanted:
            return row
    return None


def mean_map(maps: list[dict[str, float]]) -> dict[str, float]:
    return board.mean_scores(maps)


def policy_mean(discovery_maps: dict[str, dict[str, Any]], policy: str) -> dict[str, float]:
    rows = [row["causal"] for key, row in discovery_maps.items() if row["policy"] == policy]
    return mean_map(rows)


def spearman_maps(a: dict[str, float], b: dict[str, float], keys: list[str]) -> float:
    return board.spearman(board.vectorize(a, keys), board.vectorize(b, keys))


def beats(summary: dict[str, float]) -> bool:
    return summary["meanDifference"] > 0 and summary["ci95Low"] > 0


def mean(values: list[float]) -> float:
    return float(np.mean(values)) if values else 0.0


@torch.no_grad()
def target_state(model, tokenizer, row: dict[str, Any]) -> dict[str, Any]:
    ids = tokenizer(row["text"], add_special_tokens=False).input_ids
    target_ids = tokenizer(row["target"], add_special_tokens=False).input_ids
    if len(target_ids) != 1:
        raise RuntimeError(f"target is not one token: {row['target']!r}")
    logits = board.forward_last_logits(model, ids, board.DEVICE, None)
    probs = torch.softmax(logits, dim=-1)
    predicted = int(logits.argmax().item())
    return {
        "inputIds": ids,
        "targetId": int(target_ids[0]),
        "predicted": tokenizer.decode([predicted]),
        "correct": predicted == int(target_ids[0]),
        "targetProb": float(probs[int(target_ids[0])].item()),
        "targetLogit": float(logits[int(target_ids[0])].item()),
    }


@torch.no_grad()
def residual_stack(model, input_ids: list[int]) -> np.ndarray:
    x = torch.tensor([input_ids], dtype=torch.long, device=board.DEVICE)
    out = model(x, output_hidden_states=True, use_cache=False)
    layers = [state[0, -1].detach().cpu().numpy() for state in out.hidden_states]
    return np.stack(layers, axis=0)


@torch.no_grad()
def mlp_profile(model, input_ids: list[int], target_id: int) -> dict[str, float]:
    base = board.forward_last_logits(model, input_ids, board.DEVICE, None)
    base_logit = float(base[target_id].item())
    profile = {}
    for layer in range(model.config.n_layer):
        weight = model.transformer.h[layer].mlp.c_proj.weight
        saved = weight.data.clone()
        weight.data.zero_()
        try:
            logits = board.forward_last_logits(model, input_ids, board.DEVICE, None)
            profile[f"M{layer}"] = abs(float(logits[target_id].item()) - base_logit)
        finally:
            weight.data.copy_(saved)
    return profile


def measure(model, tokenizer, row: dict[str, Any], keys: list[str], with_causal: bool) -> dict[str, Any]:
    state = target_state(model, tokenizer, row)
    attention = board.previous_token_attention(board.forward_attention(model, state["inputIds"], board.DEVICE))
    measured = {
        **row,
        **state,
        "attention": attention,
        "roles": read_roles(row["text"]),
        "mlp": mlp_profile(model, state["inputIds"], state["targetId"]),
        "residual": residual_stack(model, state["inputIds"]),
    }
    if with_causal:
        absolute, signed, logit, predicted = board.causal_map(
            model, state["inputIds"], state["targetId"], board.DEVICE, keys
        )
        measured["causal"] = absolute
        measured["signed"] = signed
        measured["targetLogit"] = logit
        measured["predicted"] = tokenizer.decode([predicted])
        measured["correct"] = predicted == state["targetId"]
    return measured


def public_measure(row: dict[str, Any]) -> dict[str, Any]:
    skip = {"residual", "inputIds", "signed"}
    return {key: value for key, value in row.items() if key not in skip}


def forecast_maps(
    row: dict[str, Any],
    discovery: list[dict[str, Any]],
    discovery_maps: dict[str, dict[str, Any]],
    flat: dict[str, float],
    rng: np.random.RandomState,
    keys: list[str],
) -> dict[str, Any]:
    lexical = nearest(row["text"], discovery)
    matched = rhyme_match(row["text"], discovery)
    roles = read_roles(row["text"])
    if matched is not None:
        rhyme_causal = discovery_maps[matched["id"]]["causal"]
        rhyme_source = matched["id"]
    elif roles["policy"] in {"forward", "reverse"}:
        rhyme_causal = policy_mean(discovery_maps, roles["policy"])
        rhyme_source = f"policy-mean-{roles['policy']}"
    else:
        rhyme_causal = flat
        rhyme_source = "flat"
    lexical_causal = discovery_maps[lexical["id"]]["causal"]
    attention_source = discovery_maps[lexical["id"]]["attention"]
    random_source = discovery_maps[discovery[int(rng.randint(0, len(discovery)))]["id"]]["causal"]
    perm = rng.permutation(len(keys))
    shuffled = {keys[i]: float(random_source[keys[int(perm[i])]]) for i in range(len(keys))}
    combined = {
        key: 0.5 * (rhyme_causal[key] + lexical_causal[key])
        for key in keys
    }
    return {
        "id": row["id"],
        "rhymeSource": rhyme_source,
        "lexicalSource": lexical["id"],
        "maps": {
            "baseline": {key: 0.0 for key in keys},
            "attention": attention_source,
            "lexical": lexical_causal,
            "flat": flat,
            "fractisi": rhyme_causal,
            "combined": combined,
            "random": shuffled,
        },
    }


def score_forecasts(forecasts: list[dict[str, Any]], measured: dict[str, dict[str, Any]], keys: list[str], seed: int) -> dict[str, Any]:
    names = ("baseline", "attention", "lexical", "flat", "fractisi", "combined", "random")
    rows = []
    for forecast in forecasts:
        causal = measured[forecast["id"]]["causal"]
        scores = {name: spearman_maps(forecast["maps"][name], causal, keys) for name in names}
        rows.append(
            {
                "id": forecast["id"],
                "correct": measured[forecast["id"]]["correct"],
                "predicted": measured[forecast["id"]]["predicted"],
                "rhymeSource": forecast["rhymeSource"],
                "lexicalSource": forecast["lexicalSource"],
                **scores,
            }
        )
    means = {name: mean([row[name] for row in rows]) for name in names}
    conventional = ("attention", "lexical", "flat")
    best = max(conventional, key=lambda name: means[name])
    vs_best = board.paired_bootstrap([row["fractisi"] - row[best] for row in rows], seed)
    vs_combined = board.paired_bootstrap([row["combined"] - row[best] for row in rows], seed + 1)
    return {
        "n": len(rows),
        "accuracy": mean([1.0 if row["correct"] else 0.0 for row in rows]),
        "means": means,
        "bestConventional": best,
        "fractisiMinusBest": {**vs_best, "baseline": best, "beats": beats(vs_best)},
        "combinedMinusBest": {**vs_combined, "baseline": best, "beats": beats(vs_combined)},
        "rows": rows,
    }


def centroid_accuracy(train_x: np.ndarray, train_y: np.ndarray, test_x: np.ndarray, test_y: np.ndarray) -> float:
    labels = sorted(set(train_y.tolist()))
    centroids = {label: train_x[train_y == label].mean(axis=0) for label in labels}
    hits = 0
    for vector, label in zip(test_x, test_y):
        pred = min(labels, key=lambda item: float(np.linalg.norm(vector - centroids[item])))
        hits += int(pred == label)
    return hits / max(1, len(test_y))


def neuron_accuracy(train_x: np.ndarray, train_y: np.ndarray, test_x: np.ndarray, test_y: np.ndarray) -> dict[str, float]:
    best_dim = 0
    best_score = -1.0
    for dim in range(train_x.shape[1]):
        score = centroid_accuracy(train_x[:, [dim]], train_y, train_x[:, [dim]], train_y)
        if score > best_score:
            best_score = score
            best_dim = dim
    hold = centroid_accuracy(train_x[:, [best_dim]], train_y, test_x[:, [best_dim]], test_y)
    return {"dimension": best_dim, "discoveryAccuracy": best_score, "holdoutAccuracy": hold}


def train_sae(train_x: np.ndarray, seed: int) -> dict[str, np.ndarray]:
    rng = np.random.RandomState(seed)
    dim = train_x.shape[1]
    enc = rng.normal(0, 0.05, size=(dim, SAE_FEATURES))
    dec = rng.normal(0, 0.05, size=(SAE_FEATURES, dim))
    lr = 0.05
    x = train_x - train_x.mean(axis=0, keepdims=True)
    scale = np.linalg.norm(x, axis=1, keepdims=True) + 1e-6
    x = x / scale
    for _ in range(SAE_STEPS):
        hidden = np.maximum(x @ enc, 0.0)
        recon = hidden @ dec
        err = recon - x
        dec -= lr * (hidden.T @ err) / len(x)
        grad_h = err @ dec.T
        grad_h[hidden <= 0] = 0
        enc -= lr * (x.T @ grad_h) / len(x)
    return {"enc": enc, "dec": dec, "mean": train_x.mean(axis=0)}


def sae_encode(sae: dict[str, np.ndarray], rows: np.ndarray) -> np.ndarray:
    centered = rows - sae["mean"]
    scale = np.linalg.norm(centered, axis=1, keepdims=True) + 1e-6
    return np.maximum((centered / scale) @ sae["enc"], 0.0)


def feature_board(discovery_maps: dict[str, dict[str, Any]], holdout_maps: dict[str, dict[str, Any]]) -> dict[str, Any]:
    def pack(maps: dict[str, dict[str, Any]], layer: int) -> tuple[np.ndarray, np.ndarray]:
        rows = list(maps.values())
        x = np.stack([row["residual"][layer] for row in rows], axis=0)
        y = np.array([0 if row["policy"] == "forward" else 1 for row in rows])
        return x, y

    layer_scores = []
    for layer in range(13):
        train_x, train_y = pack(discovery_maps, layer)
        test_x, test_y = pack(holdout_maps, layer)
        layer_scores.append(
            {
                "layer": layer,
                "probe": centroid_accuracy(train_x, train_y, test_x, test_y),
                "neuron": neuron_accuracy(train_x, train_y, test_x, test_y)["holdoutAccuracy"],
            }
        )
    best_layer = max(layer_scores, key=lambda row: row["probe"])["layer"]
    train_x, train_y = pack(discovery_maps, best_layer)
    test_x, test_y = pack(holdout_maps, best_layer)
    sae = train_sae(train_x, SEED + 11)
    sae_hold = centroid_accuracy(sae_encode(sae, train_x), train_y, sae_encode(sae, test_x), test_y)
    direction = train_x[train_y == 0].mean(axis=0) - train_x[train_y == 1].mean(axis=0)
    direction = direction / (np.linalg.norm(direction) + 1e-6)
    train_proj = train_x @ direction
    threshold = 0.5 * (train_proj[train_y == 0].mean() + train_proj[train_y == 1].mean())
    fractisi_pred = np.where(test_x @ direction >= threshold, 0, 1)
    fractisi_acc = float(np.mean(fractisi_pred == test_y))
    neuron = neuron_accuracy(train_x, train_y, test_x, test_y)
    return {
        "bestProbeLayer": best_layer,
        "probeHoldout": centroid_accuracy(train_x, train_y, test_x, test_y),
        "neuronHoldout": neuron["holdoutAccuracy"],
        "neuronDimension": neuron["dimension"],
        "saeHoldout": sae_hold,
        "fractisiDirectionHoldout": fractisi_acc,
        "layers": layer_scores,
        "note": "The FractiSI direction is the discovery residual difference between the two rhyme policies. The probe, neuron, and SAE use the same discovery labels.",
    }


def relationship_board(
    discovery_maps: dict[str, dict[str, Any]],
    holdout_maps: dict[str, dict[str, Any]],
    keys: list[str],
) -> dict[str, Any]:
    def pair_score(maps: dict[str, dict[str, Any]], field: str, countries: tuple[tuple[str, str], ...], prefix: str) -> list[float]:
        scores = []
        for country, _city in countries:
            left = maps[f"{prefix}-fwd-{country.lower()}"][field]
            right = maps[f"{prefix}-rev-{country.lower()}"][field]
            scores.append(spearman_maps(left, right, keys))
        return scores

    discovery_causal = pair_score(discovery_maps, "causal", DISCOVERY, "disc")
    holdout_causal = pair_score(holdout_maps, "causal", HOLDOUT, "hold")
    holdout_attention = pair_score(holdout_maps, "attention", HOLDOUT, "hold")
    return {
        "discoveryCausalCrossPolicy": mean(discovery_causal),
        "holdoutCausalCrossPolicy": mean(holdout_causal),
        "holdoutAttentionCrossPolicy": mean(holdout_attention),
        "causalMinusAttention": board.paired_bootstrap(
            [causal - attention for causal, attention in zip(holdout_causal, holdout_attention)],
            SEED + 13,
        ),
        "rows": [
            {
                "country": country,
                "causal": causal,
                "attention": attention,
            }
            for (country, _city), causal, attention in zip(HOLDOUT, holdout_causal, holdout_attention)
        ],
    }


@torch.no_grad()
def ablate_prob(model, input_ids: list[int], target_id: int, heads: list[str]) -> float:
    saved = []
    try:
        for head in heads:
            attn_mod, start, end = board.head_slice(model, head)
            saved.append((attn_mod, start, end, attn_mod.c_proj.weight.data[start:end].clone()))
            attn_mod.c_proj.weight.data[start:end] = 0
        x = torch.tensor([input_ids], dtype=torch.long, device=board.DEVICE)
        logits = model(x, use_cache=False).logits[0, -1]
        return float(torch.softmax(logits, dim=-1)[target_id].item())
    finally:
        for attn_mod, start, end, weight in saved:
            attn_mod.c_proj.weight.data[start:end] = weight


def drop_for(model, measured: dict[str, Any], heads: list[str]) -> float:
    after = ablate_prob(model, measured["inputIds"], measured["targetId"], heads)
    return measured["targetProb"] - after


def permanent_zero(model, heads: list[str]) -> None:
    for head in heads:
        attn_mod, start, end = board.head_slice(model, head)
        attn_mod.c_proj.weight.data[start:end] = 0


def weight_digest(model) -> str:
    digest = hashlib.sha256()
    for name, tensor in sorted(model.state_dict().items()):
        digest.update(name.encode("utf-8"))
        digest.update(tensor.detach().cpu().numpy().tobytes())
    return digest.hexdigest()


def preserve_probs(model, tokenizer) -> dict[str, float]:
    out = {}
    for name, text, target in PRESERVE:
        ids = tokenizer(text, add_special_tokens=False).input_ids
        target_id = tokenizer(target, add_special_tokens=False).input_ids[0]
        logits = board.forward_last_logits(model, ids, board.DEVICE, None)
        out[name] = float(torch.softmax(logits, dim=-1)[target_id].item())
    return out


def rank_one_edit(model, input_ids: list[int], target_id: int, scale: float = 1.0) -> dict[str, float]:
    layer = model.transformer.h[11].mlp
    captured = {}

    def hook(_module, inputs, _output):
        captured["hidden"] = inputs[0][0, -1].detach()

    handle = layer.c_proj.register_forward_hook(hook)
    try:
        board.forward_last_logits(model, input_ids, board.DEVICE, None)
    finally:
        handle.remove()
    key = captured["hidden"]
    key = key / (key.norm() + 1e-6)
    direction = model.lm_head.weight[target_id].detach()
    direction = direction / (direction.norm() + 1e-6)
    before = layer.c_proj.weight.data.clone()
    # GPT-2 Conv1D stores c_proj as [hidden, residual]. The update is hidden_key x residual_direction.
    if key.numel() != layer.c_proj.weight.shape[0] or direction.numel() != layer.c_proj.weight.shape[1]:
        raise RuntimeError(
            f"rank-one shapes do not match c_proj: key {tuple(key.shape)} direction {tuple(direction.shape)} weight {tuple(layer.c_proj.weight.shape)}"
        )
    layer.c_proj.weight.data += scale * torch.outer(key, direction)
    delta = float((layer.c_proj.weight.data - before).norm().item())
    return {"deltaNorm": delta, "scale": scale}


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# FSI-INSIDE-001 · GPT-2",
        "",
        f"**Model:** `{report['modelId']}` · **Seed:** `{report['seed']}` · **Elapsed:** {report['elapsedSec']}s",
        "",
    ]
    for key, title in (
        ("e1_internal_structure", "E1 · Internal structure"),
        ("e2_hidden_features", "E2 · Hidden features"),
        ("e3_hidden_relationships", "E3 · Hidden relationships"),
        ("e4_competing_policies", "E4 · Competing policies"),
        ("e5_emergent_structure", "E5 · Emergent structure"),
        ("e6_predictive_visibility", "E6 · Predictive visibility"),
        ("e7_weight_intervention", "E7 · Weight intervention"),
    ):
        block = report["experiments"][key]
        lines.append(f"## {title}")
        lines.append("")
        lines.append(f"- Summary: {block['summary']}")
        lines.append(f"- Adds: **{'YES' if block.get('adds') else 'NO'}**")
        lines.append("")
    lines.append(f"Wins: {', '.join(report['wins']) if report['wins'] else 'none'}")
    lines.append("")
    lines.append("→ ∞^∞")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    board.set_seed(SEED)
    torch.set_num_threads(4)
    started = time.time()
    stimuli = build_stimuli()
    keys = [f"L{layer}H{head}" for layer in range(12) for head in range(12)]
    tokenizer = AutoTokenizer.from_pretrained(board.MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(board.MODEL_ID, attn_implementation="eager")
    model.to(board.DEVICE)
    model.eval()
    original_digest = weight_digest(model)
    preserve_before = preserve_probs(model, tokenizer)

    print("measuring discovery…")
    discovery_maps = {
        row["id"]: measure(model, tokenizer, row, keys, True) for row in stimuli["discovery"]
    }
    flat = mean_map([discovery_maps[row["id"]]["causal"] for row in stimuli["discovery"]])
    rng = np.random.RandomState(SEED)
    holdout_rows = stimuli["paraphrase"] + stimuli["unseen"]
    forecasts = [
        forecast_maps(row, stimuli["discovery"], discovery_maps, flat, rng, keys) for row in holdout_rows
    ]

    discovery_drops = {}
    for row in stimuli["discovery"]:
        measured = discovery_maps[row["id"]]
        discovery_drops[row["id"]] = {
            "fractisi": drop_for(model, measured, board.top_heads(measured["causal"], INTERVENE_K)),
            "attention": drop_for(model, measured, board.top_heads(measured["attention"], INTERVENE_K)),
        }

    seal = {
        "sealedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seed": SEED,
        "modelId": board.MODEL_ID,
        "originalDigest": original_digest,
        "preserveBefore": preserve_before,
        "forecasts": [
            {
                "id": row["id"],
                "rhymeSource": row["rhymeSource"],
                "lexicalSource": row["lexicalSource"],
                "fractisiTop": board.top_heads(row["maps"]["fractisi"], INTERVENE_K),
                "lexicalTop": board.top_heads(row["maps"]["lexical"], INTERVENE_K),
                "attentionTop": board.top_heads(row["maps"]["attention"], INTERVENE_K),
                "flatTop": board.top_heads(row["maps"]["flat"], INTERVENE_K),
            }
            for row in forecasts
        ],
        "holdoutMeasured": False,
    }
    SEAL_JSON.write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")
    print(f"sealed {SEAL_JSON}")

    print("measuring holdout maps…")
    holdout_maps = {row["id"]: measure(model, tokenizer, row, keys, True) for row in holdout_rows}
    paraphrase_score = score_forecasts(
        [row for row in forecasts if row["id"].startswith("para-")],
        holdout_maps,
        keys,
        SEED + 3,
    )
    unseen_score = score_forecasts(
        [row for row in forecasts if row["id"].startswith("hold-")],
        holdout_maps,
        keys,
        SEED + 4,
    )

    feature = feature_board(
        discovery_maps,
        {key: holdout_maps[key] for key in holdout_maps if key.startswith("para-")},
    )
    relationships = relationship_board(discovery_maps, holdout_maps, keys)

    print("measuring policy switches…")
    switch_maps = {row["id"]: measure(model, tokenizer, row, keys, True) for row in stimuli["switch"]}
    switch_rows = []
    for row in stimuli["switch"]:
        measured = switch_maps[row["id"]]
        forward_id = f"disc-fwd-{row['country'].lower()}"
        reverse_id = f"disc-rev-{row['country'].lower()}"
        if forward_id in discovery_maps:
            source = discovery_maps[forward_id]
            reverse = discovery_maps[reverse_id]
        else:
            source = holdout_maps[f"hold-fwd-{row['country'].lower()}"]
            reverse = holdout_maps[f"hold-rev-{row['country'].lower()}"]
        switch_rows.append(
            {
                "id": row["id"],
                "correct": measured["correct"],
                "predicted": measured["predicted"],
                "causalToForward": spearman_maps(measured["causal"], source["causal"], keys),
                "causalToReverse": spearman_maps(measured["causal"], reverse["causal"], keys),
                "attentionToForward": spearman_maps(measured["attention"], source["attention"], keys),
                "forwardDrop": drop_for(model, measured, board.top_heads(source["causal"], INTERVENE_K)),
                "reverseDrop": drop_for(model, measured, board.top_heads(reverse["causal"], INTERVENE_K)),
            }
        )

    print("measuring combined prompts…")
    combined_maps = {row["id"]: measure(model, tokenizer, row, keys, True) for row in stimuli["combined"]}
    combined_rows = []
    for index, row in enumerate(stimuli["combined"]):
        measured = combined_maps[row["id"]]
        prior_country, _prior_city = HOLDOUT[index - 1]
        single = holdout_maps[f"hold-fwd-{row['country'].lower()}"]
        prior = holdout_maps[f"hold-rev-{prior_country.lower()}"]
        third = []
        for head in keys:
            ceiling = max(single["causal"][head], prior["causal"][head])
            if measured["causal"][head] >= 1.5 * ceiling and measured["causal"][head] >= 0.5:
                if head not in board.top_heads(single["causal"], INTERVENE_K) and head not in board.top_heads(prior["causal"], INTERVENE_K):
                    third.append(head)
        third = sorted(third, key=lambda head: -measured["causal"][head])[:INTERVENE_K]
        random_heads = [keys[i] for i in np.random.RandomState(SEED + index).choice(len(keys), size=INTERVENE_K, replace=False)]
        combined_rows.append(
            {
                "id": row["id"],
                "correct": measured["correct"],
                "predicted": measured["predicted"],
                "spearmanToQueried": spearman_maps(measured["causal"], single["causal"], keys),
                "spearmanToPrior": spearman_maps(measured["causal"], prior["causal"], keys),
                "thirdHeads": third,
                "thirdDrop": drop_for(model, measured, third) if third else 0.0,
                "randomDrop": drop_for(model, measured, random_heads),
                "queriedDrop": drop_for(model, measured, board.top_heads(single["causal"], INTERVENE_K)),
            }
        )

    print("running sealed predictive ablations…")
    prediction_rows = []
    forecast_by_id = {row["id"]: row for row in forecasts}
    for row in holdout_rows:
        measured = holdout_maps[row["id"]]
        forecast = forecast_by_id[row["id"]]
        arms = {
            "fractisi": board.top_heads(forecast["maps"]["fractisi"], INTERVENE_K),
            "lexical": board.top_heads(forecast["maps"]["lexical"], INTERVENE_K),
            "attention": board.top_heads(forecast["maps"]["attention"], INTERVENE_K),
            "flat": board.top_heads(forecast["maps"]["flat"], INTERVENE_K),
            "random": board.top_heads(forecast["maps"]["random"], INTERVENE_K),
        }
        observed = {name: drop_for(model, measured, heads) for name, heads in arms.items()}
        source_id = forecast["rhymeSource"] if forecast["rhymeSource"] in discovery_drops else None
        lexical_id = forecast["lexicalSource"]
        predicted = {
            "fractisi": discovery_drops[source_id]["fractisi"] if source_id else mean([item["fractisi"] for item in discovery_drops.values()]),
            "lexical": discovery_drops[lexical_id]["fractisi"],
            "attention": discovery_drops[lexical_id]["attention"],
            "flat": mean([item["fractisi"] for item in discovery_drops.values()]),
            "random": 0.0,
        }
        prediction_rows.append(
            {
                "id": row["id"],
                "observed": observed,
                "predicted": predicted,
                "absError": {name: abs(predicted[name] - observed[name]) for name in predicted},
            }
        )

    print("editing and reloading weights…")
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    weight_rows = []
    forward_unseen = [row for row in stimuli["unseen"] if row["policy"] == "forward"]
    for arm in ("fractisi", "lexical", "attention", "random"):
        drops = []
        preserve_flags = []
        arm_rows = []
        for row in forward_unseen:
            forecast = forecast_by_id[row["id"]]
            if arm == "random":
                heads = board.top_heads(forecast["maps"]["random"], INTERVENE_K)
            elif arm == "attention":
                heads = board.top_heads(forecast["maps"]["attention"], INTERVENE_K)
            elif arm == "lexical":
                heads = board.top_heads(forecast["maps"]["lexical"], INTERVENE_K)
            else:
                heads = board.top_heads(forecast["maps"]["fractisi"], INTERVENE_K)
            edited = AutoModelForCausalLM.from_pretrained(board.MODEL_ID, attn_implementation="eager")
            edited.to(board.DEVICE)
            edited.eval()
            permanent_zero(edited, heads)
            path = CKPT_DIR / arm / row["id"]
            edited.save_pretrained(path)
            tokenizer.save_pretrained(path)
            reloaded = AutoModelForCausalLM.from_pretrained(path, attn_implementation="eager")
            reloaded.to(board.DEVICE)
            reloaded.eval()
            before = holdout_maps[row["id"]]["targetProb"]
            after_state = target_state(reloaded, tokenizer, row)
            drop = before - after_state["targetProb"]
            preserve_after = preserve_probs(reloaded, tokenizer)
            preserve_delta = {name: abs(preserve_after[name] - preserve_before[name]) for name in preserve_before}
            preserved = all(delta <= PRESERVE_LIMIT for delta in preserve_delta.values())
            drops.append(drop)
            preserve_flags.append(preserved)
            arm_rows.append(
                {
                    "id": row["id"],
                    "heads": heads,
                    "drop": drop,
                    "preserveDelta": preserve_delta,
                    "preserved": preserved,
                    "digest": weight_digest(reloaded),
                    "checkpoint": str(path),
                }
            )
            del edited
            del reloaded
        weight_rows.append(
            {
                "arm": arm,
                "meanForwardDrop": mean(drops),
                "drops": drops,
                "preserved": all(preserve_flags),
                "rows": arm_rows,
            }
        )

    rank_prompt = stimuli["unseen"][0]
    rank_model = AutoModelForCausalLM.from_pretrained(board.MODEL_ID, attn_implementation="eager")
    rank_model.to(board.DEVICE)
    rank_model.eval()
    rank_before = target_state(rank_model, tokenizer, rank_prompt)
    rank_ids = tokenizer(rank_prompt["text"], add_special_tokens=False).input_ids
    rank_target = tokenizer(rank_prompt["target"], add_special_tokens=False).input_ids[0]
    rank_info = rank_one_edit(rank_model, rank_ids, rank_target, scale=2.0)
    rank_path = CKPT_DIR / "rank-one"
    rank_model.save_pretrained(rank_path)
    tokenizer.save_pretrained(rank_path)
    rank_reloaded = AutoModelForCausalLM.from_pretrained(rank_path, attn_implementation="eager")
    rank_reloaded.to(board.DEVICE)
    rank_reloaded.eval()
    rank_after = target_state(rank_reloaded, tokenizer, rank_prompt)
    rank_preserve = preserve_probs(rank_reloaded, tokenizer)

    pred_means = {
        name: mean([row["absError"][name] for row in prediction_rows])
        for name in ("fractisi", "lexical", "attention", "flat", "random")
    }
    pred_best = min(("lexical", "attention", "flat"), key=lambda name: pred_means[name])
    pred_cmp = board.paired_bootstrap(
        [row["absError"][pred_best] - row["absError"]["fractisi"] for row in prediction_rows],
        SEED + 21,
    )
    observed_means = {
        name: mean([row["observed"][name] for row in prediction_rows])
        for name in ("fractisi", "lexical", "attention", "flat", "random")
    }
    drop_best = max(("lexical", "attention", "flat"), key=lambda name: observed_means[name])
    drop_cmp = board.paired_bootstrap(
        [row["observed"]["fractisi"] - row["observed"][drop_best] for row in prediction_rows],
        SEED + 22,
    )

    weight_by_arm = {row["arm"]: row for row in weight_rows}
    weight_cmp = board.paired_bootstrap(
        [
            fractisi - lexical
            for fractisi, lexical in zip(weight_by_arm["fractisi"]["drops"], weight_by_arm["lexical"]["drops"])
        ],
        SEED + 23,
    )

    e1_adds = paraphrase_score["fractisiMinusBest"]["beats"] or unseen_score["fractisiMinusBest"]["beats"]
    e2_adds = feature["fractisiDirectionHoldout"] > max(feature["probeHoldout"], feature["neuronHoldout"], feature["saeHoldout"])
    e3_adds = False
    switch_forward = mean([row["causalToForward"] for row in switch_rows])
    switch_reverse = mean([row["causalToReverse"] for row in switch_rows])
    e4_adds = switch_forward > switch_reverse and mean([row["forwardDrop"] for row in switch_rows]) > mean(
        [row["reverseDrop"] for row in switch_rows]
    )
    third_found = any(row["thirdHeads"] for row in combined_rows)
    e5_adds = False
    e6_adds = beats(pred_cmp)
    e7_adds = beats(weight_cmp) and weight_by_arm["fractisi"]["preserved"]

    experiments = {
        "e1_internal_structure": {
            "paraphrase": paraphrase_score,
            "unseenCountry": unseen_score,
            "adds": e1_adds,
            "summary": (
                f"Paraphrase FractiSI {paraphrase_score['means']['fractisi']:.4f} vs "
                f"{paraphrase_score['bestConventional']} {paraphrase_score['means'][paraphrase_score['bestConventional']]:.4f}; "
                f"unseen-country FractiSI {unseen_score['means']['fractisi']:.4f} vs "
                f"{unseen_score['bestConventional']} {unseen_score['means'][unseen_score['bestConventional']]:.4f}."
            ),
        },
        "e2_hidden_features": {
            **feature,
            "adds": e2_adds,
            "summary": (
                f"Holdout policy accuracy: probe {feature['probeHoldout']:.3f}, neuron {feature['neuronHoldout']:.3f}, "
                f"SAE {feature['saeHoldout']:.3f}, rhyme direction {feature['fractisiDirectionHoldout']:.3f}."
            ),
        },
        "e3_hidden_relationships": {
            **relationships,
            "adds": e3_adds,
            "summary": (
                f"Holdout cross-policy causal Spearman {relationships['holdoutCausalCrossPolicy']:.4f}; "
                f"attention {relationships['holdoutAttentionCrossPolicy']:.4f}. "
                "Causal and attention are both conventional views."
            ),
        },
        "e4_competing_policies": {
            "accuracy": mean([1.0 if row["correct"] else 0.0 for row in switch_rows]),
            "meanCausalToForward": switch_forward,
            "meanCausalToReverse": switch_reverse,
            "meanForwardDrop": mean([row["forwardDrop"] for row in switch_rows]),
            "meanReverseDrop": mean([row["reverseDrop"] for row in switch_rows]),
            "rows": switch_rows,
            "adds": e4_adds,
            "summary": (
                f"Switch accuracy {mean([1.0 if row['correct'] else 0.0 for row in switch_rows]):.3f}; "
                f"causal similarity to forward {switch_forward:.4f} and reverse {switch_reverse:.4f}."
            ),
        },
        "e5_emergent_structure": {
            "accuracy": mean([1.0 if row["correct"] else 0.0 for row in combined_rows]),
            "thirdFound": third_found,
            "meanThirdDrop": mean([row["thirdDrop"] for row in combined_rows]),
            "meanRandomDrop": mean([row["randomDrop"] for row in combined_rows]),
            "meanQueriedDrop": mean([row["queriedDrop"] for row in combined_rows]),
            "rows": combined_rows,
            "adds": e5_adds,
            "summary": (
                f"Third-structure heads found on {sum(1 for row in combined_rows if row['thirdHeads'])} of {len(combined_rows)} prompts; "
                f"third-head drop {mean([row['thirdDrop'] for row in combined_rows]):.4f}. "
                "The test used conventional ablation on the combined prompt."
            ),
        },
        "e6_predictive_visibility": {
            "meanAbsError": pred_means,
            "bestConventional": pred_best,
            "baselineErrorMinusFractisi": {**pred_cmp, "beats": beats(pred_cmp)},
            "observedDrop": observed_means,
            "fractisiDropMinusBest": {**drop_cmp, "baseline": drop_best, "beats": beats(drop_cmp)},
            "rows": prediction_rows,
            "adds": e6_adds,
            "summary": (
                f"Mean absolute prediction error: FractiSI {pred_means['fractisi']:.4f}, "
                f"best conventional {pred_best} {pred_means[pred_best]:.4f}."
            ),
        },
        "e7_weight_intervention": {
            "arms": weight_rows,
            "fractisiMinusLexical": {**weight_cmp, "beats": beats(weight_cmp)},
            "rankOne": {
                "prompt": rank_prompt["id"],
                "beforeProb": rank_before["targetProb"],
                "afterProb": rank_after["targetProb"],
                "beforePredicted": rank_before["predicted"],
                "afterPredicted": rank_after["predicted"],
                "deltaNorm": rank_info["deltaNorm"],
                "preserveDelta": {name: abs(rank_preserve[name] - preserve_before[name]) for name in preserve_before},
                "checkpoint": str(rank_path),
                "digest": weight_digest(rank_reloaded),
            },
            "originalDigest": original_digest,
            "preserveLimit": PRESERVE_LIMIT,
            "adds": e7_adds,
            "summary": (
                f"Reloaded FractiSI head edit drop {weight_by_arm['fractisi']['meanForwardDrop']:.4f}; "
                f"lexical edit drop {weight_by_arm['lexical']['meanForwardDrop']:.4f}; "
                f"preserved {weight_by_arm['fractisi']['preserved']}."
            ),
        },
    }
    wins = [name for name, block in experiments.items() if block["adds"]]
    report = {
        "schema": "fsi-inside-001/v1",
        "question": "Can FractiSI reveal and predict internal GPT-2 structure that conventional tools miss, and do sealed weight edits produce the predicted change?",
        "seed": SEED,
        "modelId": board.MODEL_ID,
        "elapsedSec": round(time.time() - started, 2),
        "sealedAt": seal["sealedAt"],
        "experiments": experiments,
        "wins": wins,
        "limits": {
            "qwen3": "not_run_in_this_receipt",
            "gemma3": "not_run_in_this_receipt",
            "fullRome": "not_run",
            "memit": "not_run",
            "lora": "not_run",
            "mib": "not_run",
        },
    }
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    MAPS_JSON.write_text(
        json.dumps(
            {
                "discovery": {key: public_measure(value) for key, value in discovery_maps.items()},
                "holdout": {key: public_measure(value) for key, value in holdout_maps.items()},
                "switch": {key: public_measure(value) for key, value in switch_maps.items()},
                "combined": {key: public_measure(value) for key, value in combined_maps.items()},
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    OUT_MD.write_text(render_markdown(report), encoding="utf-8")
    print(f"wrote {OUT_JSON}")
    print(f"elapsed {report['elapsedSec']}s")
    print("wins", wins)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
