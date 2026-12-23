#!/usr/bin/env python3
"""Corrected Fractal X-Ray and Experiments 1-8 on Qwen3-4B."""

from __future__ import annotations

import json
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from engine import (  # noqa: E402
    CAPITALS,
    SharedWorld,
    bootstrap_diff,
    cluster_labels,
    corr,
    cosine,
    fingerprint,
    honeycomb_neighbors,
    linear_cka,
    nearest_centroid_accuracy,
    persistence_summary,
    recursive_tree,
)

SEAL = json.loads((ROOT / "data" / "seal.json").read_text())
CSEAL = json.loads((ROOT / "data" / "seal_corrected.json").read_text())
OUT = ROOT / "data" / "charter_report.json"
WORLD = ROOT / "data" / "world_state.json"
BANDS = [tuple(band) for band in CSEAL["bandsZeroIndexedInclusive"]]
MODEL = CSEAL["primaryModelDir"]
GPT2 = CSEAL["stackModelDir"]


def prompt(family, country):
    city = CAPITALS[country]
    if family == "direct":
        return f"The capital of {country} is", city
    if family == "paraphrase":
        return f"{country}'s capital city is", city
    return f"{city} is the capital of", country


def band_slice(resid, band):
    start, end = band
    return resid[start : end + 1]


def band_fingerprint(resid, band):
    chunk = band_slice(resid, band)
    deltas = np.diff(chunk, axis=0)
    step = np.linalg.norm(deltas, axis=1) if len(chunk) > 1 else np.zeros(1)
    norms = np.linalg.norm(chunk, axis=1)
    adjacent = [cosine(chunk[i], chunk[i + 1]) for i in range(len(chunk) - 1)]
    return np.concatenate([step, norms, np.asarray(adjacent if adjacent else [0.0])])


def mean_band(resid, band):
    return band_slice(resid, band).mean(axis=0)


def separation(rows_a, rows_b, vector_fn):
    a = np.stack([vector_fn(row) for row in rows_a])
    b = np.stack([vector_fn(row) for row in rows_b])
    within = [
        cosine(group[i], group[j])
        for group in (a, b)
        for i in range(len(group))
        for j in range(i + 1, len(group))
    ]
    between = [cosine(x, y) for x in a for y in b]
    return float(np.mean(within) - np.mean(between))


def prompt_gaps(rows_a, rows_b, disc_a, disc_b, vector_fn):
    cent_a = np.mean([vector_fn(row) for row in disc_a], axis=0)
    cent_b = np.mean([vector_fn(row) for row in disc_b], axis=0)
    gaps = []
    for row in rows_a:
        vec = vector_fn(row)
        gaps.append(cosine(vec, cent_a) - cosine(vec, cent_b))
    for row in rows_b:
        vec = vector_fn(row)
        gaps.append(cosine(vec, cent_b) - cosine(vec, cent_a))
    return gaps


def find_token(tokens, word):
    needle = word.lower()
    for index, token in enumerate(tokens):
        cleaned = token.replace("Ġ", "").replace("▁", "").lower()
        if needle == cleaned or needle in cleaned:
            return index
    return None


def organizational_steps(resid):
    steps = []
    for layer in range(len(resid)):
        band = next(item for item in BANDS if item[0] <= layer <= item[1])
        parent = mean_band(resid, band)
        steps.append(1.0 - cosine(resid[layer], parent))
    return np.asarray(steps, dtype=np.float64)


def residual_steps(resid):
    steps = [float(np.linalg.norm(resid[0]))]
    for layer in range(1, len(resid)):
        steps.append(float(np.linalg.norm(resid[layer] - resid[layer - 1])))
    return np.asarray(steps, dtype=np.float64)


@contextmanager
def mask_last_attention(position):
    import transformers.models.qwen3.modeling_qwen3 as qwen3

    original = qwen3.eager_attention_forward

    def wrapped(module, query, key, value, attention_mask, scaling, dropout=0.0, **kwargs):
        key_states = qwen3.repeat_kv(key, module.num_key_value_groups)
        value_states = qwen3.repeat_kv(value, module.num_key_value_groups)
        attn_weights = torch.matmul(query, key_states.transpose(2, 3)) * scaling
        if attention_mask is not None:
            causal = attention_mask[:, :, :, : key_states.shape[-2]]
            attn_weights = attn_weights + causal
        attn_weights = torch.nn.functional.softmax(attn_weights, dim=-1, dtype=torch.float32).to(query.dtype)
        attn_weights = attn_weights.clone()
        attn_weights[:, :, -1, position] = 0
        denom = attn_weights[:, :, -1, :].sum(dim=-1, keepdim=True).clamp_min(1e-8)
        attn_weights[:, :, -1, :] = attn_weights[:, :, -1, :] / denom
        attn_output = torch.matmul(attn_weights, value_states)
        attn_output = attn_output.transpose(1, 2).contiguous()
        return attn_output, attn_weights

    qwen3.eager_attention_forward = wrapped
    try:
        yield
    finally:
        qwen3.eager_attention_forward = original


class QwenInstrument:
    def __init__(self):
        self.tok = AutoTokenizer.from_pretrained(MODEL)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL, dtype=torch.bfloat16, attn_implementation="eager"
        )
        self.model.eval()

    def encode(self, text):
        return self.tok(text, return_tensors="pt")

    def tokens(self, text):
        ids = self.encode(text)["input_ids"][0]
        return self.tok.convert_ids_to_tokens(ids)

    def target_id(self, word):
        ids = self.tok.encode(" " + word, add_special_tokens=False)
        if len(ids) != 1:
            raise RuntimeError(f"{word} is not one token: {ids}")
        return ids[0]

    def capture(self, text, attentions=False, mask_position=None):
        inputs = self.encode(text)
        context = mask_last_attention(mask_position) if mask_position is not None else nullcontext()
        with context:
            with torch.inference_mode():
                out = self.model(
                    **inputs,
                    output_hidden_states=True,
                    output_attentions=attentions,
                )
        hidden = [state[0].float().cpu().numpy() for state in out.hidden_states[1:]]
        resid = np.stack([layer[-1] for layer in hidden], axis=0)
        attn = None
        if attentions:
            attn = np.stack(
                [layer[0, :, -1, :].float().mean(dim=0).cpu().numpy() for layer in out.attentions],
                axis=0,
            )
        return {
            "tokens": self.tok.convert_ids_to_tokens(inputs["input_ids"][0]),
            "resid": resid,
            "hidden": hidden,
            "attn": attn,
            "logits": out.logits[0, -1].float().cpu().numpy(),
            "tokenResiduals": np.stack([layer for layer in hidden[-1]], axis=0),
        }

    def target_logit(self, text, target_id, layer=None, mask_position=None):
        inputs = self.encode(text)
        handle = None
        if layer is not None:
            def hook(_module, _inputs, output):
                hidden = output[0].clone() if isinstance(output, tuple) else output.clone()
                hidden[:, -1, :] = 0
                if isinstance(output, tuple):
                    return (hidden,) + output[1:]
                return hidden

            handle = self.model.model.layers[layer].register_forward_hook(hook)
        context = mask_last_attention(mask_position) if mask_position is not None else nullcontext()
        try:
            with context:
                with torch.inference_mode():
                    out = self.model(**inputs)
            return float(out.logits[0, -1, target_id])
        finally:
            if handle is not None:
                handle.remove()

    def generate_hit(self, text, target):
        inputs = self.encode(text)
        with torch.inference_mode():
            out = self.model.generate(
                **inputs,
                max_new_tokens=4,
                do_sample=False,
                pad_token_id=self.tok.eos_token_id,
            )
        reply = self.tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True)
        return target.lower() in reply.lower(), reply.strip()


class nullcontext:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def train_sae(vectors, steps=300, hidden=256, seed=0):
    rng = np.random.default_rng(seed)
    x = torch.tensor(np.asarray(vectors), dtype=torch.float32)
    mean = x.mean(0, keepdim=True)
    std = x.std(0, keepdim=True) + 1e-6
    x = (x - mean) / std
    encoder = torch.nn.Linear(x.shape[1], hidden)
    decoder = torch.nn.Linear(hidden, x.shape[1])
    opt = torch.optim.Adam(list(encoder.parameters()) + list(decoder.parameters()), lr=1e-3)
    for _ in range(steps):
        index = torch.tensor(rng.integers(0, len(x), min(64, len(x))))
        batch = x[index]
        code = torch.relu(encoder(batch))
        recon = decoder(code)
        loss = torch.mean((recon - batch) ** 2) + 1e-3 * torch.mean(torch.abs(code))
        opt.zero_grad()
        loss.backward()
        opt.step()
    return encoder, mean.squeeze(0), std.squeeze(0)


def sae_code(encoder, mean, std, vector):
    tensor = (torch.tensor(vector, dtype=torch.float32) - mean) / std
    with torch.no_grad():
        return torch.relu(encoder(tensor)).numpy()


def accuracy(hits):
    return float(np.mean(hits)) if len(hits) else 0.0


def ablation_profile(inst, rows, layers):
    drops = []
    for row in rows:
        base = inst.target_logit(row["text"], row["targetId"])
        layer_drop = [base - inst.target_logit(row["text"], row["targetId"], layer) for layer in range(layers)]
        drops.append(layer_drop)
        print(f"ablate {row['split']} {row['country']}", flush=True)
    return np.asarray(drops, dtype=np.float64)


def main():
    started = time.time()
    torch.set_num_threads(4)
    world = SharedWorld(WORLD)
    inst = QwenInstrument()
    rows = []
    sae_train = []

    for split in ("discovery", "holdout"):
        for family in ("direct", "paraphrase", "reverse"):
            for country in SEAL["splits"][split]:
                text, target = prompt(family, country)
                cap = inst.capture(text)
                target_id = inst.target_id(target)
                hit, reply = (False, "")
                if family == "direct":
                    hit, reply = inst.generate_hit(text, target)
                row = {
                    "split": split,
                    "family": family,
                    "country": country,
                    "text": text,
                    "target": target,
                    "targetId": target_id,
                    "resid": cap["resid"],
                    "tokens": cap["tokens"],
                    "targetLogit": float(cap["logits"][target_id]),
                    "hit": hit,
                    "reply": reply,
                    "fingerprint": fingerprint(cap["resid"]),
                    "tree": recursive_tree(cap["resid"], BANDS),
                }
                if split == "discovery":
                    sae_train.extend(cap["tokenResiduals"])
                rows.append(row)
                print(f"capture {len(rows)} {split} {family} {country} hit={hit}", flush=True)

    def subset(split, family):
        return [row for row in rows if row["split"] == split and row["family"] == family]

    disc_d, disc_r = subset("discovery", "direct"), subset("discovery", "reverse")
    hold_d, hold_r = subset("holdout", "direct"), subset("holdout", "reverse")
    hold_p = subset("holdout", "paraphrase")

    fractisi_scores, activation_scores, homology_scores = [], [], []
    for band in BANDS:
        fp_sep = separation(disc_d, disc_r, lambda row, band=band: band_fingerprint(row["resid"], band))
        tree = float(np.mean([
            next(node["scaleSelfSimilarity"] for node in row["tree"] if node["band"] == [band[0], band[1]])
            for row in disc_d + disc_r
        ]))
        fractisi_scores.append(fp_sep * max(tree, 0.0))
        activation_scores.append(separation(disc_d, disc_r, lambda row, band=band: mean_band(row["resid"], band)))
        points = np.stack([mean_band(row["resid"], band) for row in disc_d + disc_r])
        homology_scores.append(persistence_summary(points)["h1Max"])
    fractisi_band = BANDS[int(np.argmax(fractisi_scores))]
    activation_band = BANDS[int(np.argmax(activation_scores))]
    homology_band = BANDS[int(np.argmax(homology_scores))]
    world.freeze({
        "experiment": "fractal-xray",
        "band": list(fractisi_band),
        "baselineBands": {"activation": list(activation_band), "homology": list(homology_band)},
    })

    def residual_fn(band):
        return lambda row: mean_band(row["resid"], band)

    xray_fp = prompt_gaps(hold_d, hold_r, disc_d, disc_r, residual_fn(fractisi_band))
    xray_act = prompt_gaps(hold_d, hold_r, disc_d, disc_r, residual_fn(activation_band))
    xray_ph = prompt_gaps(hold_d, hold_r, disc_d, disc_r, residual_fn(homology_band))
    shuffle_gaps = []
    cent_a = np.mean([mean_band(row["resid"], fractisi_band) for row in disc_d], axis=0)
    cent_b = np.mean([mean_band(row["resid"], fractisi_band) for row in disc_r], axis=0)
    for row in hold_d + hold_r:
        shuffled = row["resid"][::-1]
        vec = mean_band(shuffled, fractisi_band)
        own, other = (cent_a, cent_b) if row["family"] == "direct" else (cent_b, cent_a)
        shuffle_gaps.append(cosine(vec, own) - cosine(vec, other))

    xray = {
        "status": "ran",
        "predictedBand": list(fractisi_band),
        "activationBand": list(activation_band),
        "homologyBand": list(homology_band),
        "discoveryScores": {
            "fractisi": {f"{a}-{b}": fractisi_scores[i] for i, (a, b) in enumerate(BANDS)},
            "activation": {f"{a}-{b}": activation_scores[i] for i, (a, b) in enumerate(BANDS)},
            "homology": {f"{a}-{b}": homology_scores[i] for i, (a, b) in enumerate(BANDS)},
        },
        "holdoutGap": {
            "fractisi": float(np.mean(xray_fp)),
            "activation": float(np.mean(xray_act)),
            "homology": float(np.mean(xray_ph)),
            "scaleShuffle": float(np.mean(shuffle_gaps)),
        },
        "fractisiMinusActivation": bootstrap_diff(xray_fp, xray_act, seed=11),
        "fractisiMinusHomology": bootstrap_diff(xray_fp, xray_ph, seed=12),
        "sameBandAsActivation": list(fractisi_band) == list(activation_band),
        "treeScaleSelfSimilarity": float(np.mean([node["scaleSelfSimilarity"] for row in disc_d for node in row["tree"]])),
    }
    xray["adds"] = bool(
        xray["fractisiMinusActivation"]["ci95Low"] > 0
        and xray["fractisiMinusHomology"]["ci95Low"] > 0
        and xray["holdoutGap"]["fractisi"] > xray["holdoutGap"]["scaleShuffle"]
    )

    encoder, sae_mean, sae_std = train_sae(np.stack(sae_train))
    for row in rows:
        row["sae"] = sae_code(encoder, sae_mean, sae_std, row["resid"][-1])

    def classify(train_rows, test_rows, label, vector_fn):
        train_y = [row[label] for row in train_rows]
        test_y = [row[label] for row in test_rows]
        return nearest_centroid_accuracy(
            np.stack([vector_fn(row) for row in train_rows]),
            train_y,
            np.stack([vector_fn(row) for row in test_rows]),
            test_y,
        )

    exp1 = {"status": "ran", "tasks": {}}
    family_train, family_test = disc_d + disc_r, hold_d + hold_r
    country_train, country_test = disc_d, hold_d
    for task, train_rows, test_rows, label in (
        ("family", family_train, family_test, "family"),
        ("country", country_train, country_test, "country"),
    ):
        fp_hits = classify(train_rows, test_rows, label, lambda row: row["fingerprint"])
        act_hits = classify(train_rows, test_rows, label, lambda row: row["resid"][-1])
        sae_hits = classify(train_rows, test_rows, label, lambda row: row["sae"])
        train_clusters = cluster_labels(
            np.stack([row["resid"][-1] for row in train_rows]),
            min(len(set(row[label] for row in train_rows)), len(train_rows)),
        )
        cluster_votes = {}
        for cluster, row in zip(train_clusters, train_rows):
            cluster_votes.setdefault(int(cluster), []).append(row[label])
        cluster_label = {
            cluster: max(set(votes), key=votes.count) for cluster, votes in cluster_votes.items()
        }
        train_x = np.stack([row["resid"][-1] for row in train_rows])
        cluster_hits = []
        for row in test_rows:
            nearest = int(np.argmax([cosine(row["resid"][-1], vector) for vector in train_x]))
            cluster_hits.append(cluster_label[int(train_clusters[nearest])] == row[label])
        exp1["tasks"][task] = {
            "fingerprintAccuracy": accuracy(fp_hits),
            "activationAccuracy": accuracy(act_hits),
            "saeAccuracy": accuracy(sae_hits),
            "clusterAccuracy": accuracy(cluster_hits),
            "fingerprintMinusActivation": bootstrap_diff(fp_hits, act_hits, seed=21),
            "fingerprintMinusSae": bootstrap_diff(fp_hits, sae_hits, seed=22),
            "fingerprintMinusCluster": bootstrap_diff(fp_hits, cluster_hits, seed=23),
        }
        task_row = exp1["tasks"][task]
        task_row["adds"] = bool(
            task_row["fingerprintMinusActivation"]["ci95Low"] > 0
            and task_row["fingerprintMinusSae"]["ci95Low"] > 0
            and task_row["fingerprintMinusCluster"]["ci95Low"] > 0
        )
    exp1["adds"] = bool(any(task["adds"] for task in exp1["tasks"].values()))
    exp1["neuronpedia"] = "Neuronpedia has no public Qwen3-4B SAE. The SAE baseline is a local sparse autoencoder trained on discovery token residuals."
    exp1["honeycombNeighbors"] = honeycomb_neighbors(np.stack([row["fingerprint"] for row in disc_d]), 6)

    # Attention baseline needs returned weights. Discovery direct only, before holdout ablation.
    attn_mass = []
    for row in disc_d:
        cap = inst.capture(row["text"], attentions=True)
        country_pos = find_token(cap["tokens"], row["country"])
        if country_pos is None:
            attn_mass.append(cap["attn"].max(axis=1))
        else:
            attn_mass.append(cap["attn"][:, country_pos])
        print(f"attention {row['country']} pos={country_pos}", flush=True)
    attn_mass = np.stack(attn_mass).mean(axis=0)

    org_step = np.stack([organizational_steps(row["resid"]) for row in disc_d]).mean(axis=0)
    resid_step = np.stack([residual_steps(row["resid"]) for row in disc_d]).mean(axis=0)
    fractisi_layer = int(np.argmax(org_step))
    attention_layer = int(np.argmax(attn_mass))
    residual_layer = int(np.argmax(resid_step))
    disc_drops = ablation_profile(inst, disc_d, 36)
    causal_layer = int(np.argmax(disc_drops.mean(axis=0)))
    world.freeze({
        "experiment": "experiment-2",
        "fractisiLayer": fractisi_layer,
        "attentionLayer": attention_layer,
        "residualLayer": residual_layer,
        "causalLayer": causal_layer,
        "predictedDrop": float(disc_drops[:, fractisi_layer].mean()),
    })
    hold_drops = ablation_profile(inst, hold_d, 36)
    exp2 = {
        "status": "ran",
        "fractisiLayer": fractisi_layer,
        "attentionLayer": attention_layer,
        "residualLayer": residual_layer,
        "causalLayer": causal_layer,
        "holdoutDrop": {
            "fractisi": float(hold_drops[:, fractisi_layer].mean()),
            "attention": float(hold_drops[:, attention_layer].mean()),
            "residual": float(hold_drops[:, residual_layer].mean()),
            "causal": float(hold_drops[:, causal_layer].mean()),
        },
        "fractisiMinusAttention": bootstrap_diff(hold_drops[:, fractisi_layer], hold_drops[:, attention_layer], seed=31),
        "fractisiMinusResidual": bootstrap_diff(hold_drops[:, fractisi_layer], hold_drops[:, residual_layer], seed=32),
        "fractisiMinusCausal": bootstrap_diff(hold_drops[:, fractisi_layer], hold_drops[:, causal_layer], seed=33),
    }
    exp2["adds"] = bool(
        exp2["fractisiMinusAttention"]["ci95Low"] > 0
        and exp2["fractisiMinusResidual"]["ci95Low"] > 0
        and exp2["fractisiMinusCausal"]["ci95Low"] > 0
    )

    predicted = {
        "fractisi": float(disc_drops[:, fractisi_layer].mean()),
        "attention": float(disc_drops[:, attention_layer].mean()),
        "residual": float(disc_drops[:, residual_layer].mean()),
        "causal": float(disc_drops[:, causal_layer].mean()),
    }
    errors = {
        name: np.abs(hold_drops[:, layer] - predicted[name])
        for name, layer in (
            ("fractisi", fractisi_layer),
            ("attention", attention_layer),
            ("residual", residual_layer),
            ("causal", causal_layer),
        )
    }
    exp7 = {
        "status": "ran",
        "predictedDrop": predicted,
        "absError": {name: float(values.mean()) for name, values in errors.items()},
        "attentionMinusFractisiError": bootstrap_diff(errors["attention"], errors["fractisi"], seed=41),
        "residualMinusFractisiError": bootstrap_diff(errors["residual"], errors["fractisi"], seed=42),
        "causalMinusFractisiError": bootstrap_diff(errors["causal"], errors["fractisi"], seed=43),
    }
    exp7["adds"] = bool(
        exp7["attentionMinusFractisiError"]["ci95Low"] > 0
        and exp7["residualMinusFractisiError"]["ci95Low"] > 0
        and exp7["causalMinusFractisiError"]["ci95Low"] > 0
    )

    direct = {row["country"]: row for row in hold_d}
    para = {row["country"]: row for row in hold_p}
    countries = list(direct)
    fp_gap, act_gap, sae_gap = [], [], []
    for index, country in enumerate(countries):
        other = countries[(index + 1) % len(countries)]
        fp_gap.append(corr(direct[country]["fingerprint"], para[country]["fingerprint"]) - corr(direct[country]["fingerprint"], para[other]["fingerprint"]))
        act_gap.append(cosine(direct[country]["resid"][-1], para[country]["resid"][-1]) - cosine(direct[country]["resid"][-1], para[other]["resid"][-1]))
        sae_gap.append(cosine(direct[country]["sae"], para[country]["sae"]) - cosine(direct[country]["sae"], para[other]["sae"]))
    exp3 = {
        "status": "ran",
        "fingerprintGap": float(np.mean(fp_gap)),
        "activationGap": float(np.mean(act_gap)),
        "saeGap": float(np.mean(sae_gap)),
        "fingerprintMinusActivation": bootstrap_diff(fp_gap, act_gap, seed=51),
        "fingerprintMinusSae": bootstrap_diff(fp_gap, sae_gap, seed=52),
    }
    exp3["adds"] = bool(
        exp3["fingerprintMinusActivation"]["ci95Low"] > 0 and exp3["fingerprintMinusSae"]["ci95Low"] > 0
    )

    policy_rows = []
    for row in hold_d:
        position = find_token(row["tokens"], row["country"])
        if position is None:
            continue
        policy_a = inst.capture(row["text"])
        policy_b = inst.capture(row["text"], mask_position=position)
        policy_a2 = inst.capture(row["text"])
        policy_rows.append({
            "country": row["country"],
            "fpA": fingerprint(policy_a["resid"]),
            "fpB": fingerprint(policy_b["resid"]),
            "fpA2": fingerprint(policy_a2["resid"]),
            "actA": policy_a["resid"][-1],
            "actB": policy_b["resid"][-1],
            "actA2": policy_a2["resid"][-1],
            "logitDrop": float(policy_a["logits"][row["targetId"]] - policy_b["logits"][row["targetId"]]),
        })
        print(f"policy {row['country']} drop={policy_rows[-1]['logitDrop']:.3f}", flush=True)

    fp_match, act_match = [], []
    for index, row in enumerate(policy_rows):
        fp_scores = [corr(row["fpB"], other["fpA"]) for other in policy_rows]
        act_scores = [cosine(row["actB"], other["actA"]) for other in policy_rows]
        fp_match.append(int(np.argmax(fp_scores)) == index)
        act_match.append(int(np.argmax(act_scores)) == index)
    exp4 = {
        "status": "ran" if policy_rows else "not_run",
        "n": len(policy_rows),
        "meanLogitDrop": float(np.mean([row["logitDrop"] for row in policy_rows])) if policy_rows else None,
        "fingerprintSwitchRecovery": float(np.mean([corr(row["fpA"], row["fpA2"]) for row in policy_rows])) if policy_rows else None,
        "activationSwitchRecovery": float(np.mean([cosine(row["actA"], row["actA2"]) for row in policy_rows])) if policy_rows else None,
        "fingerprintIdentityAccuracy": accuracy(fp_match),
        "activationIdentityAccuracy": accuracy(act_match),
        "fingerprintMinusActivation": bootstrap_diff(fp_match, act_match, seed=61) if policy_rows else None,
        "note": "Policy B masks last-token attention to the country token. Identity is matching policy B back to the same country's policy A.",
    }
    exp4["adds"] = bool(exp4["fingerprintMinusActivation"] and exp4["fingerprintMinusActivation"]["ci95Low"] > 0)

    coord_rows = []
    for row in hold_d:
        other = "Italy" if row["country"] != "Italy" else "France"
        text = f"{row['country']} and {other}. The capital of {row['country']} is"
        cap = inst.capture(text, attentions=True)
        asked = find_token(cap["tokens"], row["country"])
        other_pos = find_token(cap["tokens"], other)
        if asked is None or other_pos is None:
            print(f"coord skip {row['country']} tokens={cap['tokens']}", flush=True)
            continue
        target_id = row["targetId"]
        base = float(cap["logits"][target_id])
        asked_drop = base - inst.target_logit(text, target_id, mask_position=asked)
        other_drop = base - inst.target_logit(text, target_id, mask_position=other_pos)
        last_traj = np.stack([layer[-1] for layer in cap["hidden"]], axis=0)
        def pathway_score(position):
            traj = np.stack([layer[position] for layer in cap["hidden"]], axis=0)
            return float(np.mean([cosine(traj[layer], last_traj[layer]) for layer in range(len(traj))]))
        fractisi_pick_asked = pathway_score(asked) > pathway_score(other_pos)
        attention_pick_asked = float(cap["attn"][:, asked].mean()) > float(cap["attn"][:, other_pos].mean())
        causal_asked = asked_drop > other_drop
        coord_rows.append({
            "country": row["country"],
            "askedDrop": asked_drop,
            "otherDrop": other_drop,
            "causalAsked": causal_asked,
            "fractisiAsked": fractisi_pick_asked,
            "attentionAsked": attention_pick_asked,
            "fractisiCorrect": fractisi_pick_asked == causal_asked,
            "attentionCorrect": attention_pick_asked == causal_asked,
        })
        print(f"coord {row['country']} asked={asked_drop:.3f} other={other_drop:.3f}", flush=True)
    exp5 = {
        "status": "ran" if coord_rows else "not_run",
        "n": len(coord_rows),
        "causalAskedRate": accuracy([row["causalAsked"] for row in coord_rows]) if coord_rows else None,
        "fractisiAccuracy": accuracy([row["fractisiCorrect"] for row in coord_rows]) if coord_rows else None,
        "attentionAccuracy": accuracy([row["attentionCorrect"] for row in coord_rows]) if coord_rows else None,
        "fractisiMinusAttention": bootstrap_diff(
            [row["fractisiCorrect"] for row in coord_rows],
            [row["attentionCorrect"] for row in coord_rows],
            seed=71,
        ) if coord_rows else None,
        "rows": coord_rows,
    }
    exp5["adds"] = bool(exp5["fractisiMinusAttention"] and exp5["fractisiMinusAttention"]["ci95Low"] > 0)

    recomb_rows = []
    for row in hold_d:
        other = "Italy" if row["country"] != "Italy" else "France"
        text_a = row["text"]
        text_b = f"The capital of {other} is"
        text_c = f"The capital of {row['country']} is Paris. The capital of {other} is"
        cap_a = inst.capture(text_a)
        cap_b = inst.capture(text_b)
        cap_c = inst.capture(text_c)
        fa, fb, fc = fingerprint(cap_a["resid"]), fingerprint(cap_b["resid"]), fingerprint(cap_c["resid"])
        additive_fp = 0.5 * (fa + fb)
        additive_resid = 0.5 * (cap_a["resid"][-1] + cap_b["resid"][-1])
        diverge = np.abs(cap_c["resid"] - 0.5 * (cap_a["resid"] + cap_b["resid"])).mean(axis=1)
        # Residual shapes differ if prompts differ in length; last-token layer norms are comparable.
        layer_div = np.linalg.norm(cap_c["resid"] - 0.5 * (cap_a["resid"] + cap_b["resid"]), axis=1)
        layer = int(np.argmax(layer_div))
        control = int((layer + 7) % 36)
        target_id = inst.target_id(CAPITALS[other])
        base = inst.target_logit(text_c, target_id)
        drop = base - inst.target_logit(text_c, target_id, layer)
        control_drop = base - inst.target_logit(text_c, target_id, control)
        restored = inst.target_logit(text_c, target_id)
        recomb_rows.append({
            "country": row["country"],
            "combinedToAdditiveFingerprint": corr(fc, additive_fp),
            "combinedToA": corr(fc, fa),
            "combinedToB": corr(fc, fb),
            "fingerprintNonAdditive": corr(fc, additive_fp) < min(corr(fc, fa), corr(fc, fb)),
            "residualToAdditive": cosine(cap_c["resid"][-1], additive_resid),
            "residualToA": cosine(cap_c["resid"][-1], cap_a["resid"][-1]),
            "residualToB": cosine(cap_c["resid"][-1], cap_b["resid"][-1]),
            "residualNonAdditive": cosine(cap_c["resid"][-1], additive_resid) < min(
                cosine(cap_c["resid"][-1], cap_a["resid"][-1]),
                cosine(cap_c["resid"][-1], cap_b["resid"][-1]),
            ),
            "divergentLayer": layer,
            "divergentDrop": drop,
            "controlDrop": control_drop,
            "restored": abs(restored - base) < 1e-4,
        })
        print(f"recomb {row['country']} layer={layer} drop={drop:.3f}", flush=True)
    fp_nonadd = [row["fingerprintNonAdditive"] for row in recomb_rows]
    resid_nonadd = [row["residualNonAdditive"] for row in recomb_rows]
    exp6 = {
        "status": "ran",
        "n": len(recomb_rows),
        "fingerprintNonAdditiveRate": accuracy(fp_nonadd),
        "residualNonAdditiveRate": accuracy(resid_nonadd),
        "meanDivergentDrop": float(np.mean([row["divergentDrop"] for row in recomb_rows])),
        "meanControlDrop": float(np.mean([row["controlDrop"] for row in recomb_rows])),
        "restoredRate": accuracy([row["restored"] for row in recomb_rows]),
        "fingerprintMinusResidual": bootstrap_diff(fp_nonadd, resid_nonadd, seed=81),
        "divergentMinusControl": bootstrap_diff(
            [row["divergentDrop"] for row in recomb_rows],
            [row["controlDrop"] for row in recomb_rows],
            seed=82,
        ),
        "rows": recomb_rows,
    }
    exp6["adds"] = bool(
        exp6["fingerprintMinusResidual"]["ci95Low"] > 0 and exp6["divergentMinusControl"]["ci95Low"] > 0
    )

    # Cross-model maps. Unload Qwen first only after GPT-2 capture needs memory; both fit if Qwen stays, but keep the sequence simple.
    q_last = np.stack([row["resid"][-1] for row in hold_d])
    q_profiles = hold_drops
    del inst.model
    torch.cuda.empty_cache() if torch.cuda.is_available() else None

    gtok = AutoTokenizer.from_pretrained(GPT2)
    gmodel = AutoModelForCausalLM.from_pretrained(GPT2)
    gmodel.eval()
    g_rows = []
    for row in hold_d:
        inputs = gtok(row["text"], return_tensors="pt")
        with torch.inference_mode():
            out = gmodel(**inputs, output_hidden_states=True)
        resid = np.stack([state[0, -1].numpy() for state in out.hidden_states[1:]], axis=0)
        target_ids = gtok.encode(" " + row["target"], add_special_tokens=False)
        target_id = target_ids[0]
        base = float(out.logits[0, -1, target_id])
        drops = []
        for layer in range(gmodel.config.n_layer):
            def hook(_module, _inputs, output, layer=layer):
                hidden = output[0].clone() if isinstance(output, tuple) else output.clone()
                hidden[:, -1, :] = 0
                if isinstance(output, tuple):
                    return (hidden,) + tuple(output[1:])
                return hidden
            handle = gmodel.transformer.h[layer].register_forward_hook(hook)
            with torch.inference_mode():
                ablated = gmodel(**inputs)
            handle.remove()
            drops.append(base - float(ablated.logits[0, -1, target_id]))
        top = gtok.decode([int(out.logits[0, -1].argmax())])
        g_rows.append({
            "country": row["country"],
            "resid": resid,
            "fingerprint": fingerprint(resid),
            "drops": drops,
            "hit": row["target"].lower() in top.lower(),
            "top": top,
        })
        print(f"gpt2 {row['country']} hit={g_rows[-1]['hit']}", flush=True)

    g_last = np.stack([row["resid"][-1] for row in g_rows])
    cross_cka = linear_cka(g_last, q_last)
    # Resample Qwen ablation profile to 12 GPT-2 layers and compare causal ranks.
    q_resampled = []
    for profile in q_profiles:
        index = np.linspace(0, len(profile) - 1, 12).round().astype(int)
        q_resampled.append(profile[index])
    q_resampled = np.stack(q_resampled)
    g_profile = np.stack([row["drops"] for row in g_rows])
    causal_rhyme = float(np.mean([
        corr(g_profile[:, layer], q_resampled[:, layer]) for layer in range(12)
    ]))
    fp_rhyme = float(np.mean([
        corr(g_rows[i]["fingerprint"], fingerprint(np.stack([
            hold_d[i]["resid"][int(round(j))] for j in np.linspace(0, 35, 12)
        ])))
        for i in range(len(g_rows))
    ]))
    # Layer match: Qwen layer of max mean holdout drop, mapped by fingerprint step rank versus CKA.
    qwen_causal = int(np.argmax(q_profiles.mean(axis=0)))
    gpt_causal = int(np.argmax(g_profile.mean(axis=0)))
    exp8 = {
        "status": "ran",
        "qwenHoldoutHitRate": float(np.mean([row["hit"] for row in hold_d])),
        "gpt2HoldoutHitRate": float(np.mean([row["hit"] for row in g_rows])),
        "crossModelCKA": cross_cka,
        "fingerprintRhyme": fp_rhyme,
        "causalProfileRhyme": causal_rhyme,
        "qwenCausalLayer": qwen_causal,
        "gpt2CausalLayer": gpt_causal,
        "note": "GPT-2 did not produce the capital as the top token. Cross-model causal rhyme is reported, and a functional correspondence is not claimed when GPT-2 capability is zero.",
        "adds": False,
    }

    report = {
        "schema": "fsi-inside-ai-charter-corrected/v1",
        "sealedAt": CSEAL["sealedAt"],
        "modelId": CSEAL["primaryModel"],
        "invalidFirstRun": "data/charter_report_invalid_scoring.json",
        "capability": {
            "discoveryDirectHitRate": float(np.mean([row["hit"] for row in disc_d])),
            "holdoutDirectHitRate": float(np.mean([row["hit"] for row in hold_d])),
        },
        "baselinesOnPrimaryModel": {
            "activations": True,
            "localSae": True,
            "clustering": True,
            "attention": True,
            "ablation": True,
            "cka": True,
            "persistentHomology": True,
            "neuronpedia": False,
            "transformerLens": False,
        },
        "fractalXray": xray,
        "experiment1": exp1,
        "experiment2": exp2,
        "experiment3": exp3,
        "experiment4": exp4,
        "experiment5": exp5,
        "experiment6": exp6,
        "experiment7": exp7,
        "experiment8": exp8,
        "elapsedSec": time.time() - started,
        "exploratory": True,
    }
    adds = [
        xray["adds"], exp1["adds"], exp2["adds"], exp3["adds"], exp4["adds"],
        exp5["adds"], exp6["adds"], exp7["adds"], exp8["adds"],
    ]
    report["visibilityDifference"] = bool(any(adds))
    report["shortAnswer"] = "Yes" if report["visibilityDifference"] else "No"
    # Drop bulky arrays already summarized. Fingerprints stayed in memory only.
    OUT.write_text(json.dumps(report, indent=2, default=float) + "\n")
    world.state["results"] = {"shortAnswer": report["shortAnswer"], "sealedAt": CSEAL["sealedAt"]}
    world.save()
    print("SHORT", report["shortAnswer"], "elapsed", round(report["elapsedSec"], 1), flush=True)


if __name__ == "__main__":
    main()
