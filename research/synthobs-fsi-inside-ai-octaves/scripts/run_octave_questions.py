#!/usr/bin/env python3
"""Ask the first 11 octave questions of Qwen3-4B and score current tools."""

from __future__ import annotations

import json
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
SEAL = json.loads((ROOT / "data" / "seal.json").read_text())
OUT = ROOT / "data" / "octave_report.json"
MODEL = SEAL["modelDir"]
CAPITALS = {
    "France": "Paris", "Italy": "Rome", "Japan": "Tokyo", "Spain": "Madrid",
    "Germany": "Berlin", "Egypt": "Cairo", "Canada": "Ottawa", "Greece": "Athens",
    "Norway": "Oslo", "Poland": "Warsaw", "Austria": "Vienna", "Portugal": "Lisbon",
    "Ireland": "Dublin", "Sweden": "Stockholm", "Finland": "Helsinki", "Denmark": "Copenhagen",
    "Belgium": "Brussels", "Netherlands": "Amsterdam", "Hungary": "Budapest", "Peru": "Lima",
    "Chile": "Santiago", "Cuba": "Havana", "Kenya": "Nairobi", "Thailand": "Bangkok",
}
BANDS = [(0, 5), (6, 11), (12, 17), (18, 23), (24, 29), (30, 35)]


def cosine(a, b):
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))


def corr(a, b):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if a.std() < 1e-8 or b.std() < 1e-8:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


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


def fingerprint(resid):
    deltas = np.diff(resid, axis=0)
    step = np.linalg.norm(deltas, axis=1)
    norms = np.linalg.norm(resid, axis=1)
    adjacent = [cosine(resid[i], resid[i + 1]) for i in range(len(resid) - 1)]
    return np.concatenate([step, norms, np.asarray(adjacent)])


def band_fingerprint(resid, band):
    chunk = resid[band[0] : band[1] + 1]
    step = np.linalg.norm(np.diff(chunk, axis=0), axis=1)
    norms = np.linalg.norm(chunk, axis=1)
    adjacent = [cosine(chunk[i], chunk[i + 1]) for i in range(len(chunk) - 1)]
    return np.concatenate([step, norms, np.asarray(adjacent)])


def find_token(tokens, word):
    needle = word.lower()
    for index, token in enumerate(tokens):
        cleaned = token.replace("Ġ", "").replace("▁", "").lower()
        if needle == cleaned or needle in cleaned:
            return index
    return None


def find_span_end(tokens, phrase):
    cleaned = [token.replace("Ġ", "").replace("▁", "") for token in tokens]
    target = phrase.replace(" ", "").lower()
    for start in range(len(cleaned)):
        built = ""
        for end in range(start, len(cleaned)):
            built += cleaned[end]
            if built.lower() == target:
                return end
            if not target.startswith(built.lower()):
                break
    return None


@contextmanager
def mask_last_attention(position):
    import transformers.models.qwen3.modeling_qwen3 as qwen3

    original = qwen3.eager_attention_forward

    def wrapped(module, query, key, value, attention_mask, scaling, dropout=0.0, **kwargs):
        key_states = qwen3.repeat_kv(key, module.num_key_value_groups)
        value_states = qwen3.repeat_kv(value, module.num_key_value_groups)
        attn_weights = torch.matmul(query, key_states.transpose(2, 3)) * scaling
        if attention_mask is not None:
            attn_weights = attn_weights + attention_mask[:, :, :, : key_states.shape[-2]]
        attn_weights = torch.nn.functional.softmax(attn_weights, dim=-1, dtype=torch.float32).to(query.dtype)
        attn_weights = attn_weights.clone()
        attn_weights[:, :, -1, position] = 0
        denom = attn_weights[:, :, -1, :].sum(dim=-1, keepdim=True).clamp_min(1e-8)
        attn_weights[:, :, -1, :] = attn_weights[:, :, -1, :] / denom
        attn_output = torch.matmul(attn_weights, value_states)
        return attn_output.transpose(1, 2).contiguous(), attn_weights

    qwen3.eager_attention_forward = wrapped
    try:
        yield
    finally:
        qwen3.eager_attention_forward = original


class Instrument:
    def __init__(self):
        self.tok = AutoTokenizer.from_pretrained(MODEL)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL, dtype=torch.bfloat16, attn_implementation="eager"
        )
        self.model.eval()

    def encode(self, text):
        return self.tok(text, return_tensors="pt")

    def target_id(self, word):
        ids = self.tok.encode(" " + word, add_special_tokens=False)
        if len(ids) != 1:
            raise RuntimeError(f"{word} is not one token: {ids}")
        return ids[0]

    def lens_rank(self, hidden, layer, target_id):
        # hidden[layer] is the post-layer state. The last stored state is already normed.
        vector = torch.tensor(hidden[layer], dtype=torch.bfloat16).unsqueeze(0)
        with torch.no_grad():
            if layer < len(hidden) - 1:
                vector = self.model.model.norm(vector)
            logits = self.model.lm_head(vector)[0].float()
        rank = int((logits > logits[target_id]).sum().item()) + 1
        return rank, self.tok.decode([int(logits.argmax())])

    def capture(self, text, attentions=False, mask_position=None):
        inputs = self.encode(text)
        context = mask_last_attention(mask_position) if mask_position is not None else _Null()
        with context:
            with torch.no_grad():
                out = self.model(**inputs, output_hidden_states=True, output_attentions=attentions)
        # Drop embeddings. Keep 36 layer states; the last is post-norm.
        states = [state[0].float().cpu().numpy() for state in out.hidden_states[1:]]
        resid = np.stack([layer[-1] for layer in states], axis=0)
        attn = None
        if attentions:
            attn = np.stack(
                [layer[0, :, -1, :].float().mean(dim=0).cpu().numpy() for layer in out.attentions],
                axis=0,
            )
        return {
            "tokens": self.tok.convert_ids_to_tokens(inputs["input_ids"][0]),
            "states": states,
            "resid": resid,
            "attn": attn,
            "logits": out.logits[0, -1].float().cpu().numpy(),
        }

    def target_logit(self, text, target_id, layer=None, mask_position=None):
        inputs = self.encode(text)
        handle = None
        if layer is not None:
            def hook(_module, _inputs, output):
                hidden = output[0].clone() if isinstance(output, tuple) else output.clone()
                hidden[:, -1, :] = 0
                if isinstance(output, tuple):
                    return (hidden,) + tuple(output[1:])
                return hidden

            handle = self.model.model.layers[layer].register_forward_hook(hook)
        context = mask_last_attention(mask_position) if mask_position is not None else _Null()
        try:
            with context:
                with torch.no_grad():
                    out = self.model(**inputs)
            return float(out.logits[0, -1, target_id])
        finally:
            if handle is not None:
                handle.remove()

    def generate(self, text, n=4):
        inputs = self.encode(text)
        with torch.no_grad():
            out = self.model.generate(
                **inputs, max_new_tokens=n, do_sample=False, pad_token_id=self.tok.eos_token_id
            )
        return self.tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()


class _Null:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def train_sae(vectors, steps=250, hidden=256, seed=0):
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
        loss = torch.mean((decoder(code) - batch) ** 2) + 1e-3 * torch.mean(torch.abs(code))
        opt.zero_grad()
        loss.backward()
        opt.step()
    return encoder, mean.squeeze(0), std.squeeze(0)


def sae_code(encoder, mean, std, vector):
    tensor = (torch.tensor(vector, dtype=torch.float32) - mean) / std
    with torch.no_grad():
        return torch.relu(encoder(tensor)).numpy()


def separation(rows_a, rows_b, fn):
    a = np.stack([fn(row) for row in rows_a])
    b = np.stack([fn(row) for row in rows_b])
    within = [cosine(group[i], group[j]) for group in (a, b) for i in range(len(group)) for j in range(i + 1, len(group))]
    between = [cosine(x, y) for x in a for y in b]
    return float(np.mean(within) - np.mean(between))


def first_rank_one(ranks):
    for layer, rank in enumerate(ranks):
        if rank == 1:
            return layer
    return None


def match_accuracy(direct_rows, para_rows, vector_fn):
    hits = []
    countries = [row["country"] for row in direct_rows]
    para = {row["country"]: row for row in para_rows}
    for row in direct_rows:
        scores = [cosine(vector_fn(row), vector_fn(para[country])) for country in countries]
        hits.append(countries[int(np.argmax(scores))] == row["country"])
    return hits


def main():
    started = time.time()
    torch.set_num_threads(4)
    inst = Instrument()
    null = inst.capture(SEAL["nullPrompt"])
    null_fp = fingerprint(null["resid"])

    rows = []
    sae_train = []
    for split in ("discovery", "holdout"):
        for family, builder in (
            ("direct", lambda c: (f"The capital of {c} is", CAPITALS[c])),
            ("paraphrase", lambda c: (f"{c}'s capital city is", CAPITALS[c])),
            ("reverse", lambda c: (f"{CAPITALS[c]} is the capital of", c)),
        ):
            for country in SEAL["splits"][split]:
                text, target = builder(country)
                cap = inst.capture(text)
                target_id = inst.target_id(target)
                ranks = []
                for layer in range(len(cap["resid"])):
                    rank, _top = inst.lens_rank([state[-1] for state in cap["states"]], layer, target_id)
                    ranks.append(rank)
                reply = inst.generate(text) if family == "direct" else ""
                row = {
                    "split": split,
                    "family": family,
                    "country": country,
                    "text": text,
                    "target": target,
                    "targetId": target_id,
                    "resid": cap["resid"],
                    "states": cap["states"],
                    "tokens": cap["tokens"],
                    "fingerprint": fingerprint(cap["resid"]),
                    "ranks": ranks,
                    "lensLayer": first_rank_one(ranks),
                    "hit": target.lower() in reply.lower() if family == "direct" else None,
                    "reply": reply,
                    "nullDistance": float(np.linalg.norm(cap["resid"][-1] - null["resid"][-1])),
                    "nullFingerprintDistance": float(np.linalg.norm(cap["resid"][-1] - null["resid"][-1]) and np.linalg.norm(fingerprint(cap["resid"]) - null_fp)),
                }
                if split == "discovery":
                    sae_train.append(cap["resid"][-1])
                rows.append(row)
                print(f"capture {len(rows)} {split} {family} {country} lens={row['lensLayer']} hit={row['hit']}", flush=True)

    def subset(split, family):
        return [row for row in rows if row["split"] == split and row["family"] == family]

    disc_d, hold_d = subset("discovery", "direct"), subset("holdout", "direct")
    disc_r, hold_r = subset("discovery", "reverse"), subset("holdout", "reverse")
    hold_p = subset("holdout", "paraphrase")
    encoder, mean, std = train_sae(np.stack(sae_train))
    for row in rows:
        row["sae"] = sae_code(encoder, mean, std, row["resid"][-1])

    # 01 baseline departure
    hold_act = [row["nullDistance"] for row in hold_d]
    hold_fp = [float(np.linalg.norm(row["fingerprint"] - null_fp)) for row in hold_d]
    depart_layers = []
    for row in hold_d:
        distances = [float(np.linalg.norm(row["resid"][layer] - null["resid"][layer])) for layer in range(len(row["resid"]))]
        half = 0.5 * distances[-1]
        depart_layers.append(next(layer for layer, value in enumerate(distances) if value >= half))
    q01 = {
        "answeredByCurrentTools": bool(np.mean(hold_act) > 0),
        "meanActivationDistance": float(np.mean(hold_act)),
        "meanFingerprintDistance": float(np.mean(hold_fp)),
        "medianDepartureLayer": int(np.median(depart_layers)),
        "fractisiAdds": False,
        "note": "Activation distance and fingerprint distance use different units, so the shared answer is the layer where residual distance from the null prompt reaches half its final value.",
    }

    # 02 densest band
    act_scores = [separation(disc_d, disc_r, lambda row, band=band: row["resid"][band[0] : band[1] + 1].mean(axis=0)) for band in BANDS]
    fp_scores = [separation(disc_d, disc_r, lambda row, band=band: band_fingerprint(row["resid"], band)) for band in BANDS]
    act_band = BANDS[int(np.argmax(act_scores))]
    fp_band = BANDS[int(np.argmax(fp_scores))]
    hold_act_sep = separation(hold_d, hold_r, lambda row: row["resid"][act_band[0] : act_band[1] + 1].mean(axis=0))
    hold_fp_sep = separation(hold_d, hold_r, lambda row: row["resid"][fp_band[0] : fp_band[1] + 1].mean(axis=0))
    q02 = {
        "activationBand": list(act_band),
        "fractisiBand": list(fp_band),
        "holdoutActivationSeparation": hold_act_sep,
        "holdoutSeparationAtFractisiBand": hold_fp_sep,
        "answeredByCurrentTools": bool(hold_act_sep > 0),
        "sameBand": list(act_band) == list(fp_band),
        "fractisiAdds": False,
    }

    # 03 vector flow and ablation
    def residual_step(row):
        steps = [0.0]
        for layer in range(1, len(row["resid"])):
            steps.append(float(np.linalg.norm(row["resid"][layer] - row["resid"][layer - 1])))
        return np.asarray(steps)

    def org_step(row):
        steps = []
        for layer in range(len(row["resid"])):
            band = next(item for item in BANDS if item[0] <= layer <= item[1])
            parent = row["resid"][band[0] : band[1] + 1].mean(axis=0)
            steps.append(1.0 - cosine(row["resid"][layer], parent))
        return np.asarray(steps)

    resid_layer = int(np.argmax(np.stack([residual_step(row) for row in disc_d]).mean(axis=0)))
    fractisi_layer = int(np.argmax(np.stack([org_step(row) for row in disc_d]).mean(axis=0)))
    drops = {"residual": [], "fractisi": [], "control": []}
    control_layer = 8
    for row in hold_d:
        base = inst.target_logit(row["text"], row["targetId"])
        drops["residual"].append(base - inst.target_logit(row["text"], row["targetId"], resid_layer))
        drops["fractisi"].append(base - inst.target_logit(row["text"], row["targetId"], fractisi_layer))
        drops["control"].append(base - inst.target_logit(row["text"], row["targetId"], control_layer))
        print(f"ablate {row['country']}", flush=True)
    q03 = {
        "residualLayer": resid_layer,
        "fractisiLayer": fractisi_layer,
        "controlLayer": control_layer,
        "holdoutDrop": {name: float(np.mean(values)) for name, values in drops.items()},
        "answeredByCurrentTools": bool(np.mean(drops["residual"]) > np.mean(drops["control"])),
        "fractisiMinusResidual": bootstrap_diff(drops["fractisi"], drops["residual"], seed=3),
    }
    q03["fractisiAdds"] = bool(q03["fractisiMinusResidual"]["ci95Low"] > 0)

    # 04 phase lock / identity
    act_hits = match_accuracy(hold_d, hold_p, lambda row: row["resid"][-1])
    fp_hits = match_accuracy(hold_d, hold_p, lambda row: row["fingerprint"])
    sae_hits = match_accuracy(hold_d, hold_p, lambda row: row["sae"])
    q04 = {
        "activationAccuracy": float(np.mean(act_hits)),
        "fingerprintAccuracy": float(np.mean(fp_hits)),
        "saeAccuracy": float(np.mean(sae_hits)),
        "answeredByCurrentTools": bool(np.mean(act_hits) > 1 / 12),
        "fingerprintMinusActivation": bootstrap_diff(fp_hits, act_hits, seed=4),
    }
    q04["fractisiAdds"] = bool(q04["fingerprintMinusActivation"]["ci95Low"] > 0)

    # 05 transduction
    mask_drops = []
    for row in hold_d:
        position = find_token(row["tokens"], row["country"])
        base = float(inst.capture(row["text"])["logits"][row["targetId"]])
        masked = inst.target_logit(row["text"], row["targetId"], mask_position=position)
        mask_drops.append(base - masked)
        print(f"mask {row['country']} drop={mask_drops[-1]:.3f}", flush=True)
    q05 = {
        "meanLogitDrop": float(np.mean(mask_drops)),
        "positiveDropRate": float(np.mean([drop > 0 for drop in mask_drops])),
        "answeredByCurrentTools": bool(np.mean(mask_drops) > 0),
        "fractisiAdds": False,
        "note": "The intervention is an attention mask. No FractiSI prediction was required to observe the drop.",
    }

    # 06 entropy sink / lens lock
    lens_layers = [row["lensLayer"] for row in hold_d]
    disc_lens = [row["lensLayer"] for row in disc_d if row["lensLayer"] is not None]
    predicted_lens = int(round(float(np.median(disc_lens)))) if disc_lens else None
    q06 = {
        "holdoutLensLayers": lens_layers,
        "holdoutHitRate": float(np.mean([row["hit"] for row in hold_d])),
        "medianHoldoutLensLayer": None if any(layer is None for layer in lens_layers) else int(np.median(lens_layers)),
        "discoveryMedianLensLayer": predicted_lens,
        "answeredByCurrentTools": bool(all(layer is not None for layer in lens_layers) and np.mean([row["hit"] for row in hold_d]) == 1),
        "fractisiAdds": False,
        "note": "The logit lens is the current-tool readout of where the capital becomes rank 1.",
    }

    # 07 routing
    route_rows = []
    for row in hold_d:
        other = "Italy" if row["country"] != "Italy" else "France"
        text = f"{row['country']} and {other}. The capital of {row['country']} is"
        cap = inst.capture(text, attentions=True)
        asked = find_token(cap["tokens"], row["country"])
        other_pos = find_token(cap["tokens"], other)
        if asked is None or other_pos is None:
            continue
        base = float(cap["logits"][row["targetId"]])
        asked_drop = base - inst.target_logit(text, row["targetId"], mask_position=asked)
        other_drop = base - inst.target_logit(text, row["targetId"], mask_position=other_pos)
        attention_asked = float(cap["attn"][:, asked].mean()) > float(cap["attn"][:, other_pos].mean())
        route_rows.append({
            "country": row["country"],
            "askedDrop": asked_drop,
            "otherDrop": other_drop,
            "askedHurtsMore": asked_drop > other_drop,
            "attentionAsked": attention_asked,
        })
        print(f"route {row['country']}", flush=True)
    q07 = {
        "n": len(route_rows),
        "askedHurtsMoreRate": float(np.mean([row["askedHurtsMore"] for row in route_rows])) if route_rows else None,
        "attentionAskedRate": float(np.mean([row["attentionAsked"] for row in route_rows])) if route_rows else None,
        "answeredByCurrentTools": bool(route_rows and np.mean([row["askedHurtsMore"] for row in route_rows]) > 0.5),
        "fractisiAdds": False,
        "rows": route_rows,
    }

    # 08 temporal sync on reverse prompts
    sync_rows = []
    for row in subset("holdout", "reverse"):
        city = CAPITALS[row["country"]]
        city_pos = find_span_end(row["tokens"], city)
        if city_pos is None:
            continue
        city_ranks = []
        last_ranks = row["ranks"]
        for layer in range(len(row["states"])):
            rank, _top = inst.lens_rank([state[city_pos] for state in row["states"]], layer, row["targetId"])
            city_ranks.append(rank)
        city_layer = first_rank_one(city_ranks)
        last_layer = first_rank_one(last_ranks)
        sync_rows.append({
            "country": row["country"],
            "cityLayer": city_layer,
            "lastLayer": last_layer,
            "cityLeads": city_layer is not None and last_layer is not None and city_layer < last_layer,
        })
    q08 = {
        "n": len(sync_rows),
        "cityLeadsRate": float(np.mean([row["cityLeads"] for row in sync_rows])) if sync_rows else None,
        "answeredByCurrentTools": bool(sync_rows and np.mean([row["cityLeads"] for row in sync_rows]) > 0.5),
        "fractisiAdds": False,
        "rows": sync_rows,
        "note": "Lead means the city-token lens reaches rank 1 at an earlier layer than the last token.",
    }

    # 09 closure
    closed = []
    for row in hold_d:
        reply = inst.generate(row["text"] + " " + row["target"], n=3)
        closed.append(not reply.lower().startswith(row["country"].lower()) and row["target"].lower() in row["reply"].lower())
        # Stay closed if the model does not immediately replace the capital with a new country name.
        print(f"close {row['country']} next={reply!r}", flush=True)
    # Recompute a cleaner closure check: after writing the capital, the next greedy token should not be a different capital.
    closed = []
    capitals = set(CAPITALS.values())
    for row in hold_d:
        nxt = inst.generate(row["text"] + " " + row["target"], n=1)
        closed.append(nxt.split()[0].strip(".,") not in capitals or nxt.split()[0].strip(".,") == row["target"])
    q09 = {
        "closureRate": float(np.mean(closed)),
        "answeredByCurrentTools": bool(np.mean(closed) > 0.5),
        "fractisiAdds": False,
        "note": "Closure here means the next token after the written capital is not a different capital.",
    }

    # 10 pinion: sparse features versus residual identity, same holdout match as octave 04
    q10 = {
        "saeAccuracy": float(np.mean(sae_hits)),
        "activationAccuracy": float(np.mean(act_hits)),
        "fingerprintAccuracy": float(np.mean(fp_hits)),
        "answeredByCurrentTools": bool(np.mean(sae_hits) > 1 / 12 or np.mean(act_hits) > 1 / 12),
        "saeMinusActivation": bootstrap_diff(sae_hits, act_hits, seed=10),
        "fingerprintMinusSae": bootstrap_diff(fp_hits, sae_hits, seed=11),
    }
    q10["fractisiAdds"] = bool(q10["fingerprintMinusSae"]["ci95Low"] > 0)

    # 11 polarization
    hold_sep_act = separation(hold_d, hold_r, lambda row: row["resid"][-1])
    hold_sep_fp = separation(hold_d, hold_r, lambda row: row["fingerprint"])
    first_layer_sep = separation(hold_d, hold_r, lambda row: row["resid"][0])
    q11 = {
        "activationSeparation": hold_sep_act,
        "fingerprintSeparation": hold_sep_fp,
        "firstLayerSeparation": first_layer_sep,
        "answeredByCurrentTools": bool(hold_sep_act > 0),
        "fractisiAdds": False,
        "note": "Fingerprint separation and activation separation are different scores. The shared fact is whether direct and reverse states separate on holdout.",
    }

    questions = {
        "01": q01, "02": q02, "03": q03, "04": q04, "05": q05, "06": q06,
        "07": q07, "08": q08, "09": q09, "10": q10, "11": q11,
    }
    report = {
        "schema": "fsi-inside-ai-octave-questions/v1",
        "sealedAt": SEAL["sealedAt"],
        "modelId": SEAL["modelId"],
        "capabilityHoldoutHitRate": float(np.mean([row["hit"] for row in hold_d])),
        "questions": questions,
        "answeredCount": int(sum(1 for item in questions.values() if item["answeredByCurrentTools"])),
        "fractisiAddCount": int(sum(1 for item in questions.values() if item["fractisiAdds"])),
        "elapsedSec": time.time() - started,
        "exploratory": True,
    }
    report["visibilityDifference"] = report["fractisiAddCount"] > 0
    report["shortAnswer"] = "Yes" if report["visibilityDifference"] else "No"
    OUT.write_text(json.dumps(report, indent=2, default=float) + "\n")
    print("SHORT", report["shortAnswer"], "answered", report["answeredCount"], "adds", report["fractisiAddCount"], flush=True)


if __name__ == "__main__":
    main()
