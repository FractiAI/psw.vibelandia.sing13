#!/usr/bin/env python3
"""Screen current tools first. Keep only the questions they cannot answer."""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.linear_model import Ridge
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from run_xray_gap import (  # noqa: E402
    CAPITALS,
    HOW_DISCOVERY,
    HOW_HOLDOUT,
    Gpt2Instrument,
    QwenInstrument,
    ablation_profile,
    accuracy,
    answer_hit,
    chat_prompt,
    corr,
    hotpot_index,
    linear_cka,
    sae_code,
    train_sae,
)
from run_xray_gap_repair import REPAIR  # noqa: E402
from xray_features import cosine, departure_profile, encode, reconstruct_hidden  # noqa: E402

SEAL = json.loads((ROOT / "data" / "seal_unseen.json").read_text())
LINE = SEAL["answerLine"]
OUT = ROOT / "data" / "unseen_screen.json"
PROGRESS = ROOT / "data" / "progress_unseen.json"
SPLITS = {
    "discovery": ["France", "Italy", "Japan", "Spain", "Germany", "Egypt", "Canada", "Greece", "Norway", "Poland", "Austria", "Portugal"],
    "holdout": ["Ireland", "Sweden", "Finland", "Denmark", "Belgium", "Netherlands", "Hungary", "Peru", "Chile", "Cuba", "Kenya", "Thailand"],
}


def mark(message):
    PROGRESS.write_text(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "message": message}, indent=2))
    print(message, flush=True)


def gpt_departure(resid):
    profile = []
    for start in range(0, 12, 2):
        parent = resid[start : start + 2].mean(axis=0)
        profile.extend([1.0 - cosine(resid[layer], parent) for layer in range(start, start + 2)])
    return np.asarray(profile, dtype=np.float64)


def resample(profile, count=12):
    profile = np.asarray(profile, dtype=np.float64)
    if len(profile) == count:
        return profile
    source = np.linspace(0.0, 1.0, len(profile))
    target = np.linspace(0.0, 1.0, count)
    return np.interp(target, source, profile)


def peak_drop(profile):
    peak = int(np.argmax(profile))
    return peak, float(profile[peak])


def induction_pass(inst, kind):
    rows = []
    items = [("discovery", item) for item in REPAIR["induction"]["discovery"]] + [("holdout", item) for item in REPAIR["induction"]["holdout"]]
    for split, item in items:
        target_id = inst.target_id(item["target"])
        if kind == "gpt2":
            resid = inst.capture_resid(item["text"])
            hit = bool(inst.hit(item["text"], item["target"]))
            encoded = gpt_departure(resid)
        else:
            cap = inst.capture(item["text"])
            resid = cap["resid"]
            reply = inst.generate(item["text"], n=2)
            hit = item["target"].lower() in reply.lower()
            encoded = resample(departure_profile(resid))
        profile = ablation_profile(inst, item["text"], target_id, inst.n_layers)
        rows.append({
            "split": split,
            "text": item["text"],
            "target": item["target"],
            "hit": hit,
            "resid": resid,
            "profile": profile,
            "encode": encoded,
            "departure": departure_profile(resid) if kind == "qwen" else None,
        })
        print(f"{kind} induction {split} {item['target']} hit={hit}", flush=True)
    return rows


def lens_rank_from_vector(inst, vector, layer, target_id):
    tensor = torch.tensor(vector, dtype=torch.bfloat16).unsqueeze(0)
    with torch.no_grad():
        if layer < inst.n_layers - 1:
            tensor = inst.model.model.norm(tensor)
        logits = inst.model.lm_head(tensor)[0].float()
    return int((logits > logits[target_id]).sum().item()) + 1


def main():
    started = time.time()
    torch.set_num_threads(4)
    mark("unseen gpt2 induction")
    gpt = Gpt2Instrument()
    gpt_rows = induction_pass(gpt, "gpt2")
    del gpt
    gc.collect()

    mark("unseen qwen induction")
    inst = QwenInstrument()
    qwen_rows = induction_pass(inst, "qwen")

    gpt_disc = [row for row in gpt_rows if row["split"] == "discovery"]
    gpt_hold = [row for row in gpt_rows if row["split"] == "holdout"]
    q_disc = [row for row in qwen_rows if row["split"] == "discovery"]
    q_hold = [row for row in qwen_rows if row["split"] == "holdout"]
    gpt_hit = accuracy([1.0 if row["hit"] else 0.0 for row in gpt_hold])
    qwen_hit = accuracy([1.0 if row["hit"] else 0.0 for row in q_hold])
    gpt_profile = np.mean([row["profile"] for row in gpt_hold], axis=0)
    q_profile = np.mean([row["profile"] for row in q_hold], axis=0)
    layers = inst.n_layers
    cka = np.zeros((len(gpt_profile), layers))
    for i in range(len(gpt_profile)):
        gx = np.stack([row["resid"][i] for row in gpt_disc])
        for j in range(layers):
            qx = np.stack([row["resid"][j] for row in q_disc])
            cka[i, j] = linear_cka(gx, qx)
    transferred = [float(gpt_profile[int(np.argmax(cka[:, j]))]) for j in range(layers)]
    relative = [float(gpt_profile[int(round(j * (len(gpt_profile) - 1) / (layers - 1)))]) for j in range(layers)]
    u1 = {
        "gpt2HoldoutHitRate": gpt_hit,
        "qwenHoldoutHitRate": qwen_hit,
        "ckaSpearman": corr(transferred, q_profile),
        "relativeSpearman": corr(relative, q_profile),
    }
    u1["currentBest"] = max(u1["ckaSpearman"], u1["relativeSpearman"])
    u1["missed"] = gpt_hit >= 0.5 and qwen_hit >= 0.5 and u1["currentBest"] < LINE["spearman"]

    gpt_peak = int(np.argmax(gpt_profile))
    q_peak = int(np.argmax(q_profile))
    cka_peak = int(np.argmax(cka[gpt_peak]))
    relative_peak = int(round(gpt_peak * (layers - 1) / (len(gpt_profile) - 1)))
    u2 = {
        "gpt2Peak": gpt_peak,
        "qwenPeak": q_peak,
        "ckaMappedPeak": cka_peak,
        "relativeMappedPeak": relative_peak,
        "ckaWithin": abs(cka_peak - q_peak) <= LINE["peakWithinLayers"],
        "relativeWithin": abs(relative_peak - q_peak) <= LINE["peakWithinLayers"],
    }
    u2["missed"] = (not u2["ckaWithin"]) and (not u2["relativeWithin"])

    gpt_dep = np.mean([row["encode"] for row in gpt_disc], axis=0)
    q_dep = np.mean([departure_profile(row["resid"]) for row in q_disc], axis=0)
    fsi_transfer = []
    gpt_dep_profile = np.mean([row["encode"] for row in gpt_disc], axis=0)
    for j in range(layers):
        gi = int(np.argmin([abs(float(gpt_dep_profile[i]) - float(q_dep[j])) for i in range(len(gpt_dep_profile))]))
        fsi_transfer.append(float(gpt_profile[gi]))
    u1["fractisiSpearman"] = corr(fsi_transfer, q_profile)
    fsi_peak = int(np.argmin([abs(float(gpt_dep_profile[gpt_peak]) - float(q_dep[j])) for j in range(layers)]))
    u2["fractisiPeak"] = fsi_peak
    u2["fractisiWithin"] = abs(fsi_peak - q_peak) <= LINE["peakWithinLayers"]

    ridge_map = Ridge(alpha=1.0)
    ridge_map.fit(np.stack([row["resid"][-1] for row in gpt_disc]), np.stack([row["resid"][-1] for row in q_disc]))
    match_hits = []
    fsi_hits = []
    q_gallery = {row["text"]: row for row in q_hold}
    for row in gpt_hold:
        mapped = ridge_map.predict(row["resid"][-1][None, :])[0]
        best = max(q_gallery, key=lambda text: cosine(mapped, q_gallery[text]["resid"][-1]))
        match_hits.append(1.0 if best == row["text"] else 0.0)
        best_f = max(q_gallery, key=lambda text: cosine(row["encode"], q_gallery[text]["encode"]))
        fsi_hits.append(1.0 if best_f == row["text"] else 0.0)
    u3 = {
        "ridgeMatchAccuracy": accuracy(match_hits),
        "fractisiMatchAccuracy": accuracy(fsi_hits),
        "missed": accuracy(match_hits) < LINE["matchAccuracy"],
    }

    gpt_disc_drops = [peak_drop(row["profile"])[1] for row in gpt_disc]
    q_disc_drops = [peak_drop(row["profile"])[1] for row in q_disc]
    slope = np.polyfit(gpt_disc_drops, q_disc_drops, 1)
    cal_errors = []
    fsi_errors = []
    q_disc_peak_mean = float(np.mean(q_disc_drops))
    for grow, qrow in zip(gpt_hold, q_hold):
        predicted = float(slope[0] * peak_drop(grow["profile"])[1] + slope[1])
        truth = peak_drop(qrow["profile"])[1]
        cal_errors.append(abs(predicted - truth))
        fsi_errors.append(abs(q_disc_peak_mean - truth))
    u4 = {
        "calibratedMae": float(np.mean(cal_errors)),
        "fractisiMae": float(np.mean(fsi_errors)),
        "missed": float(np.mean(cal_errors)) > LINE["dropMae"],
    }

    mark("unseen distractor identity")
    cap_rows = []
    sae_train = []
    for split, countries in SPLITS.items():
        for index, country in enumerate(countries):
            other = countries[(index + 1) % len(countries)]
            plain = f"The capital of {country} is"
            shifted = f"Ignore {other}. The capital of {country} is"
            for family, text in (("plain", plain), ("shifted", shifted)):
                cap = inst.capture(text)
                cap_rows.append({
                    "split": split,
                    "family": family,
                    "country": country,
                    "text": text,
                    "resid": cap["resid"],
                    "meanPool": cap["meanPool"],
                    "encode": encode(cap["resid"]),
                })
                if split == "discovery":
                    sae_train.append(cap["resid"][-1])
            print(f"capital {split} {country}", flush=True)
    encoder, sae_mean, sae_std = train_sae(np.stack(sae_train))

    def gallery(split, family, field):
        return {row["country"]: row[field] for row in cap_rows if row["split"] == split and row["family"] == family}

    def best_layer_match(split_query, split_gallery, field):
        query = gallery("discovery", "plain", field)
        target = gallery("discovery", "shifted", field)
        scores = []
        for layer in range(layers):
            hits = []
            for country, vector in query.items():
                best = max(target, key=lambda other: cosine(vector[layer], target[other][layer]))
                hits.append(1.0 if best == country else 0.0)
            scores.append(accuracy(hits))
        layer = int(np.argmax(scores))
        query_h = gallery("holdout", "plain", field)
        target_h = gallery("holdout", "shifted", field)
        hits = []
        for country, vector in query_h.items():
            best = max(target_h, key=lambda other: cosine(vector[layer], target_h[other][layer]))
            hits.append(1.0 if best == country else 0.0)
        return layer, accuracy(hits)

    last_layer, last_acc = best_layer_match("holdout", "holdout", "resid")
    pool_layer, pool_acc = best_layer_match("holdout", "holdout", "meanPool")
    sae_plain = {}
    sae_shifted = {}
    for row in cap_rows:
        code = np.stack([sae_code(encoder, sae_mean, sae_std, row["resid"][layer]) for layer in range(layers)])
        (sae_plain if row["family"] == "plain" else sae_shifted)[(row["split"], row["country"])] = code
    sae_scores = []
    for layer in range(layers):
        hits = []
        for country in SPLITS["discovery"]:
            best = max(SPLITS["discovery"], key=lambda other: cosine(sae_plain[("discovery", country)][layer], sae_shifted[("discovery", other)][layer]))
            hits.append(1.0 if best == country else 0.0)
        sae_scores.append(accuracy(hits))
    sae_layer = int(np.argmax(sae_scores))
    sae_hits = []
    for country in SPLITS["holdout"]:
        best = max(SPLITS["holdout"], key=lambda other: cosine(sae_plain[("holdout", country)][sae_layer], sae_shifted[("holdout", other)][sae_layer]))
        sae_hits.append(1.0 if best == country else 0.0)
    fsi_hits = []
    shifted_enc = {row["country"]: row["encode"] for row in cap_rows if row["split"] == "holdout" and row["family"] == "shifted"}
    for row in cap_rows:
        if row["split"] != "holdout" or row["family"] != "plain":
            continue
        best = max(shifted_enc, key=lambda other: cosine(row["encode"], shifted_enc[other]))
        fsi_hits.append(1.0 if best == row["country"] else 0.0)
    u5 = {
        "lastTokenAccuracy": last_acc,
        "meanPoolAccuracy": pool_acc,
        "saeAccuracy": accuracy(sae_hits),
        "fractisiAccuracy": accuracy(fsi_hits),
        "layers": {"lastToken": last_layer, "meanPool": pool_layer, "sae": sae_layer},
    }
    u5["currentBest"] = max(u5["lastTokenAccuracy"], u5["meanPoolAccuracy"], u5["saeAccuracy"])
    u5["missed"] = u5["currentBest"] < LINE["matchAccuracy"]

    mark("unseen hidden-layer rank")
    reverse_rows = []
    for split, countries in SPLITS.items():
        for country in countries:
            text = f"{CAPITALS[country]} is the capital of"
            cap = inst.capture(text)
            target_id = inst.target_id(country)
            reverse_rows.append({
                "split": split,
                "country": country,
                "resid": cap["resid"],
                "states": cap["states"] if "states" in cap else None,
                "targetId": target_id,
                "text": text,
            })
            # capture() in the imported runner does not keep per-token states. Recompute rank from a direct forward.
            reverse_rows[-1]["rank"] = lens_rank_from_hidden(inst, text, target_id, 18)
            print(f"rank {split} {country} {reverse_rows[-1]['rank']}", flush=True)
    disc_rev = [row for row in reverse_rows if row["split"] == "discovery"]
    hold_rev = [row for row in reverse_rows if row["split"] == "holdout"]
    ridge = Ridge(alpha=1.0)
    ridge.fit(
        np.stack([np.concatenate([row["resid"][11], row["resid"][24]]) for row in disc_rev]),
        np.stack([row["resid"][18] for row in disc_rev]),
    )
    rank_hits = []
    fsi_rank_hits = []
    disc_resids = [row["resid"] for row in disc_rev]
    for row in hold_rev:
        guess = ridge.predict(np.concatenate([row["resid"][11], row["resid"][24]])[None, :])[0]
        recovered = lens_rank_from_vector(inst, guess, 18, row["targetId"])
        rank_hits.append(1.0 if abs(recovered - row["rank"]) <= 5 else 0.0)
        fsi_vec = reconstruct_hidden(row["resid"], disc_resids, 18, [11, 24])
        fsi_rank = lens_rank_from_vector(inst, fsi_vec, 18, row["targetId"])
        fsi_rank_hits.append(1.0 if abs(fsi_rank - row["rank"]) <= 5 else 0.0)
    u6 = {
        "ridgeRankRecovery": accuracy(rank_hits),
        "fractisiRankRecovery": accuracy(fsi_rank_hits),
        "missed": accuracy(rank_hits) < LINE["rankRecovery"],
    }

    mark("unseen two-hop failure")
    catalog = hotpot_index()
    hop_rows = []
    for split, ids in (("discovery", HOW_DISCOVERY), ("holdout", HOW_HOLDOUT)):
        for item_id in ids:
            item = catalog[item_id]
            text = chat_prompt(inst.tok, item)
            reply = inst.generate(text, n=12)
            hit = answer_hit(reply, item["answer"])
            cap = inst.capture(text)
            logits = cap["logits"]
            order = np.partition(logits, -2)[-2:]
            margin = float(order.max() - order.min())
            hop_rows.append({
                "split": split,
                "id": item_id,
                "hit": hit,
                "margin": margin,
                "resid": cap["resid"][-1],
                "encode": encode(cap["resid"]),
            })
            print(f"hop {split} {item_id} hit={hit} margin={margin:.3f}", flush=True)
    disc_success = [row["resid"] for row in hop_rows if row["split"] == "discovery" and row["hit"]]
    centroid = np.mean(disc_success, axis=0) if disc_success else np.zeros_like(hop_rows[0]["resid"])
    hold_hop = [row for row in hop_rows if row["split"] == "holdout"]
    labels = [0 if row["hit"] else 1 for row in hold_hop]
    u7 = {"holdoutMisses": int(sum(labels)), "holdoutHits": int(len(labels) - sum(labels))}
    if u7["holdoutMisses"] >= 2 and u7["holdoutHits"] >= 2:
        margin_scores = [-row["margin"] for row in hold_hop]
        dist_scores = [float(np.linalg.norm(row["resid"] - centroid)) for row in hold_hop]
        fsi_success = [row["encode"] for row in hop_rows if row["split"] == "discovery" and row["hit"]]
        fsi_rhyme = np.mean(fsi_success, axis=0)
        fsi_scores = [1.0 - cosine(row["encode"], fsi_rhyme) for row in hold_hop]
        u7["marginAuroc"] = float(roc_auc_score(labels, margin_scores))
        u7["distanceAuroc"] = float(roc_auc_score(labels, dist_scores))
        u7["fractisiAuroc"] = float(roc_auc_score(labels, fsi_scores))
        u7["currentBest"] = max(u7["marginAuroc"], u7["distanceAuroc"])
        u7["missed"] = u7["currentBest"] < LINE["failureAuroc"]
    else:
        u7["missed"] = False
        u7["note"] = "Holdout did not contain both hits and misses, so failure prediction was not scored."

    screened = {"U1": u1, "U2": u2, "U3": u3, "U4": u4, "U5": u5, "U6": u6, "U7": u7}
    included = [key for key, value in screened.items() if value.get("missed")]
    wins = []
    for key in included:
        value = screened[key]
        if key == "U1" and value["fractisiSpearman"] >= LINE["spearman"] and value["fractisiSpearman"] > value["currentBest"]:
            wins.append(key)
        if key == "U2" and value["fractisiWithin"]:
            wins.append(key)
        if key == "U3" and value["fractisiMatchAccuracy"] >= LINE["matchAccuracy"] and value["fractisiMatchAccuracy"] > value["ridgeMatchAccuracy"]:
            wins.append(key)
        if key == "U4" and value["fractisiMae"] <= LINE["dropMae"] and value["fractisiMae"] < value["calibratedMae"]:
            wins.append(key)
        if key == "U5" and value["fractisiAccuracy"] >= LINE["matchAccuracy"] and value["fractisiAccuracy"] > value["currentBest"]:
            wins.append(key)
        if key == "U6" and value["fractisiRankRecovery"] >= LINE["rankRecovery"] and value["fractisiRankRecovery"] > value["ridgeRankRecovery"]:
            wins.append(key)
        if key == "U7" and value.get("fractisiAuroc", 0) >= LINE["failureAuroc"] and value["fractisiAuroc"] > value.get("currentBest", 1):
            wins.append(key)

    report = {
        "schema": "fsi-inside-ai-xray-unseen/v1",
        "sealedAt": SEAL["sealedAt"],
        "screenedOut": [key for key in screened if key not in included],
        "included": included,
        "fractisiWins": wins,
        "shortAnswer": "Yes" if wins else "No",
        "experiments": screened,
        "elapsedSec": time.time() - started,
    }
    OUT.write_text(json.dumps(report, indent=2))
    mark(f"unseen done included={included} wins={wins} short={report['shortAnswer']}")


def lens_rank_from_hidden(inst, text, target_id, layer):
    inputs = inst.encode_text(text)
    with torch.no_grad():
        out = inst.model(**inputs, output_hidden_states=True)
    # hidden_states[0] is embeddings. Layer 18 is hidden_states[19]. The last state is already normed.
    state_index = layer + 1
    vector = out.hidden_states[state_index][0, -1]
    if state_index < len(out.hidden_states) - 1:
        vector = inst.model.model.norm(vector.unsqueeze(0))[0]
    logits = inst.model.lm_head(vector.unsqueeze(0))[0].float()
    return int((logits > logits[target_id]).sum().item()) + 1


if __name__ == "__main__":
    main()
