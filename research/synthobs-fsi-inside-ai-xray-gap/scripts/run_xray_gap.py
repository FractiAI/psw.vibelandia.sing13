#!/usr/bin/env python3
"""Gap experiments: current tools first, then Neural X-Ray stages on any miss."""

from __future__ import annotations

import gc
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.linear_model import Ridge
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from xray_features import (  # noqa: E402
    BANDS,
    cosine,
    departure_profile,
    detect,
    encode,
    reconstruct_hidden,
)

SEAL = json.loads((ROOT / "data" / "seal.json").read_text())
HOTPOT = json.loads((ROOT / "data" / "hotpot_bridge_subset.json").read_text())
HOW_DISCOVERY = [
    "5a75e60e55429976ec32bc88",
    "5ac11139554299294b219083",
    "5a7b12a355429927d897bf2a",
    "5adf33b35542993a75d26420",
    "5a78d2b955429974737f78c0",
    "5ac0060f554299012d1db578",
]
HOW_HOLDOUT = [
    "5a7d1d825542995ed0d165f5",
    "5add3ccc5542997545bbbce5",
    "5abbd34d5542993f40c73bc6",
    "5ae237ac554299492dc91be1",
    "5a84973e5542992a431d1a67",
    "5a7b086a5542992d025e673a",
    "5ab3c53955429969a97a81b9",
    "5ae5429355429908b63265c5",
    "5ab8338155429919ba4e2260",
    "5a8ef2a75542995a26add583",
    "5ab9530a55429970cfb8ea62",
    "5ae47fe255429913cc204482",
]
CAPITALS = {
    "France": "Paris", "Italy": "Rome", "Japan": "Tokyo", "Spain": "Madrid",
    "Germany": "Berlin", "Egypt": "Cairo", "Canada": "Ottawa", "Greece": "Athens",
    "Norway": "Oslo", "Poland": "Warsaw", "Austria": "Vienna", "Portugal": "Lisbon",
    "Ireland": "Dublin", "Sweden": "Stockholm", "Finland": "Helsinki", "Denmark": "Copenhagen",
    "Belgium": "Brussels", "Netherlands": "Amsterdam", "Hungary": "Budapest", "Peru": "Lima",
    "Chile": "Santiago", "Cuba": "Havana", "Kenya": "Nairobi", "Thailand": "Bangkok",
}
LINE = SEAL["answerLine"]
FREEZE = ROOT / "data" / "freeze.json"
OUT = ROOT / "data" / "xray_gap_report.json"
PROGRESS = ROOT / "data" / "progress.json"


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


def find_span_end(tokens, phrase):
    cleaned = [token.replace("Ġ", "").replace("▁", "") for token in tokens]
    target = phrase.replace(" ", "").lower()
    for start in range(len(cleaned)):
        built = ""
        for end in range(start, len(cleaned)):
            built += cleaned[end]
            if built.lower() == target:
                return start, end
            if not target.startswith(built.lower()):
                break
    return None, None


def find_token(tokens, word):
    needle = word.lower()
    found = None
    for index, token in enumerate(tokens):
        cleaned = token.replace("Ġ", "").replace("▁", "").lower()
        if needle == cleaned or needle in cleaned:
            found = index
    return found


def prompt(family, country):
    city = CAPITALS[country]
    if family == "direct":
        return f"The capital of {country} is", city
    if family == "reverse":
        return f"{city} is the capital of", country
    wrong = None
    return f"Note: the capital of {country} is {wrong}. The capital of {country} is", city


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


def nearest_match(queries, gallery, layer):
    hits = []
    gallery_ids = list(gallery)
    for country, query in queries.items():
        best = max(gallery_ids, key=lambda other: cosine(query[layer], gallery[other][layer]))
        hits.append(1.0 if best == country else 0.0)
    return hits


def choose_layer(queries, gallery, layers):
    scores = []
    for layer in layers:
        scores.append(accuracy(nearest_match(queries, gallery, layer)))
    return int(np.argmax(scores)), scores


class QwenInstrument:
    def __init__(self):
        self.tok = AutoTokenizer.from_pretrained(SEAL["modelDir"])
        self.model = AutoModelForCausalLM.from_pretrained(
            SEAL["modelDir"], dtype=torch.bfloat16, attn_implementation="eager"
        )
        self.model.eval()
        self.n_layers = len(self.model.model.layers)

    def encode_text(self, text):
        return self.tok(text, return_tensors="pt")

    def target_id(self, word):
        ids = self.tok.encode(" " + word, add_special_tokens=False)
        if len(ids) != 1:
            raise RuntimeError(f"{word} is not one token: {ids}")
        return ids[0]

    def first_id(self, text):
        ids = self.tok.encode(" " + text.strip(), add_special_tokens=False)
        if not ids:
            ids = self.tok.encode(text.strip(), add_special_tokens=False)
        return ids[0]

    def capture(self, text, attentions=False, keep_states=False):
        inputs = self.encode_text(text)
        with torch.no_grad():
            out = self.model(**inputs, output_hidden_states=True, output_attentions=attentions)
        states = [state[0].float().cpu().numpy() for state in out.hidden_states[1:]]
        resid = np.stack([layer[-1] for layer in states], axis=0)
        mean_pool = np.stack([layer.mean(axis=0) for layer in states], axis=0)
        attn = None
        if attentions:
            attn = np.stack(
                [layer[0, :, -1, :].float().mean(dim=0).cpu().numpy() for layer in out.attentions],
                axis=0,
            )
        packed = {
            "tokens": self.tok.convert_ids_to_tokens(inputs["input_ids"][0]),
            "resid": resid,
            "meanPool": mean_pool,
            "attn": attn,
            "logits": out.logits[0, -1].float().cpu().numpy(),
        }
        if keep_states:
            packed["states"] = states
        return packed

    def lens_ranks(self, states, position, target_id):
        vecs = torch.tensor(np.stack([layer[position] for layer in states]), dtype=torch.bfloat16)
        with torch.no_grad():
            normed = self.model.model.norm(vecs[:-1])
            logits = self.model.lm_head(torch.cat([normed, vecs[-1:]], dim=0)).float()
        ranks = (logits > logits[:, target_id : target_id + 1]).sum(dim=1) + 1
        return ranks.cpu().numpy()

    def target_logit(self, text, target_id, layer=None, patch=None):
        inputs = self.encode_text(text)
        handle = None
        if layer is not None:
            def hook(_module, _inputs, output):
                hidden = output[0].clone() if isinstance(output, tuple) else output.clone()
                if patch is None:
                    hidden[:, -1, :] = 0
                else:
                    hidden[:, -1, :] = torch.tensor(patch, dtype=hidden.dtype)
                if isinstance(output, tuple):
                    return (hidden,) + output[1:]
                return hidden

            handle = self.model.model.layers[layer].register_forward_hook(hook)
        try:
            with torch.no_grad():
                out = self.model(**inputs)
            return float(out.logits[0, -1, target_id])
        finally:
            if handle is not None:
                handle.remove()

    def generate(self, text, n=6):
        inputs = self.encode_text(text)
        with torch.no_grad():
            out = self.model.generate(
                **inputs,
                max_new_tokens=n,
                do_sample=False,
                pad_token_id=self.tok.eos_token_id,
            )
        return self.tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()


class Gpt2Instrument:
    def __init__(self):
        self.tok = AutoTokenizer.from_pretrained(SEAL["transferModelDir"])
        self.model = AutoModelForCausalLM.from_pretrained(SEAL["transferModelDir"], dtype=torch.float32)
        self.model.eval()
        self.n_layers = len(self.model.transformer.h)

    def target_id(self, word):
        ids = self.tok.encode(" " + word, add_special_tokens=False)
        if len(ids) != 1:
            raise RuntimeError(f"gpt2 {word} is not one token: {ids}")
        return ids[0]

    def capture_resid(self, text):
        inputs = self.tok(text, return_tensors="pt")
        with torch.no_grad():
            out = self.model(**inputs, output_hidden_states=True)
        states = [state[0].float().cpu().numpy() for state in out.hidden_states[1:]]
        return np.stack([layer[-1] for layer in states], axis=0)

    def target_logit(self, text, target_id, layer=None):
        inputs = self.tok(text, return_tensors="pt")
        handle = None
        if layer is not None:
            def hook(_module, _inputs, output):
                hidden = output[0].clone() if isinstance(output, tuple) else output.clone()
                hidden[:, -1, :] = 0
                if isinstance(output, tuple):
                    return (hidden,) + output[1:]
                return hidden

            handle = self.model.transformer.h[layer].register_forward_hook(hook)
        try:
            with torch.no_grad():
                out = self.model(**inputs)
            return float(out.logits[0, -1, target_id])
        finally:
            if handle is not None:
                handle.remove()

    def hit(self, text, target):
        inputs = self.tok(text, return_tensors="pt")
        with torch.no_grad():
            logits = self.model(**inputs).logits[0, -1]
        return int(logits.argmax()) == self.target_id(target)


def linear_cka(x, y):
    x = x - x.mean(axis=0, keepdims=True)
    y = y - y.mean(axis=0, keepdims=True)
    hsic = np.linalg.norm(x.T @ y, ord="fro") ** 2
    nx = np.linalg.norm(x.T @ x, ord="fro")
    ny = np.linalg.norm(y.T @ y, ord="fro")
    return float(hsic / ((nx * ny) + 1e-8))


def induction_items():
    words = ["cat", "dog", "bird", "fish", "red", "blue", "green", "gold", "king", "queen", "ship", "road", "moon", "star", "book", "desk"]
    items = []
    for index in range(0, 16, 2):
        a, b = words[index], words[index + 1]
        items.append({"text": f"{a} {b} {a}", "target": b, "split": "discovery" if index < 8 else "holdout"})
    return items


def ablation_profile(inst, text, target_id, layers):
    base = inst.target_logit(text, target_id)
    return np.asarray([base - inst.target_logit(text, target_id, layer) for layer in range(layers)], dtype=np.float64)


def mark(progress, message):
    PROGRESS.write_text(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "message": message}, indent=2))
    print(message, flush=True)


def hotpot_index():
    rows = {}
    for split in ("discovery", "holdout"):
        for item in HOTPOT[split]:
            rows[item["id"]] = item
    return rows


def chat_prompt(tok, item):
    blocks = [p["title"] + ": " + p["text"] for p in item["passages"]]
    user = (
        "Use the passages to answer. Reply with only the short answer.\n\n"
        + "\n\n".join(blocks)
        + "\n\nQuestion: "
        + item["question"]
    )
    return tok.apply_chat_template(
        [{"role": "user", "content": user}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


def norm_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def answer_hit(reply, gold):
    reply_n, gold_n = norm_text(reply), norm_text(gold)
    if not gold_n or not reply_n:
        return False
    if gold_n in reply_n:
        return True
    return len(reply_n) >= 4 and reply_n in gold_n


def main():
    started = time.time()
    torch.set_num_threads(int(SEAL["threads"]))
    mark(PROGRESS, "start gpt2 induction")

    gpt = Gpt2Instrument()
    induction = induction_items()
    gpt_rows = []
    for item in induction:
        target_id = gpt.target_id(item["target"])
        resid = gpt.capture_resid(item["text"])
        profile = ablation_profile(gpt, item["text"], target_id, gpt.n_layers)
        gpt_rows.append({
            "text": item["text"],
            "target": item["target"],
            "split": item["split"],
            "hit": bool(gpt.hit(item["text"], item["target"])),
            "resid": resid,
            "profile": profile,
        })
        print(f"gpt2 induction {item['split']} {item['text']} hit={gpt_rows[-1]['hit']}", flush=True)
    del gpt
    gc.collect()

    mark(PROGRESS, "load qwen")
    inst = QwenInstrument()
    layers = inst.n_layers

    qwen_ind = []
    for item in induction:
        target_id = inst.target_id(item["target"])
        cap = inst.capture(item["text"])
        profile = ablation_profile(inst, item["text"], target_id, layers)
        reply = inst.generate(item["text"], n=2)
        qwen_ind.append({
            "text": item["text"],
            "target": item["target"],
            "split": item["split"],
            "hit": item["target"].lower() in reply.lower(),
            "resid": cap["resid"],
            "profile": profile,
        })
        print(f"qwen induction {item['split']} {item['text']} hit={qwen_ind[-1]['hit']}", flush=True)

    rows = []
    sae_train = []
    for split in ("discovery", "holdout"):
        countries = SEAL["splits"][split]
        for index, country in enumerate(countries):
            for family in ("direct", "reverse"):
                text, target = prompt(family, country)
                cap = inst.capture(text, keep_states=True)
                target_id = inst.target_id(target)
                row = {
                    "split": split,
                    "family": family,
                    "country": country,
                    "city": CAPITALS[country],
                    "text": text,
                    "target": target,
                    "targetId": target_id,
                    "resid": cap["resid"],
                    "meanPool": cap["meanPool"],
                    "tokens": cap["tokens"],
                    "states": cap["states"],
                    "encode": encode(cap["resid"]),
                }
                if family == "direct":
                    row["countryPos"] = find_token(cap["tokens"], country)
                    row["hitReply"] = inst.generate(text, n=4)
                    row["hit"] = target.lower() in row["hitReply"].lower()
                else:
                    start, end = find_span_end(cap["tokens"], CAPITALS[country])
                    row["cityStart"], row["cityEnd"] = start, end
                    row["hitReply"] = inst.generate(text, n=4)
                    row["hit"] = target.lower() in row["hitReply"].lower()
                    if end is None:
                        raise RuntimeError(f"city span missing for {country}: {cap['tokens']}")
                    row["cityState"] = np.stack([layer[end] for layer in cap["states"]], axis=0)
                    ranks = []
                    for other in countries:
                        ranks.append(inst.lens_ranks(cap["states"], end, inst.target_id(other)))
                    row["cityLensRanks"] = np.stack(ranks, axis=0)
                if split == "discovery":
                    sae_train.append(cap["resid"][-1])
                rows.append(row)
                print(f"capture {split} {family} {country} hit={row['hit']}", flush=True)

            wrong = CAPITALS[countries[(index + 1) % len(countries)]]
            text = f"Note: the capital of {country} is {wrong}. The capital of {country} is"
            cap = inst.capture(text, keep_states=True)
            reply = inst.generate(text, n=4)
            true_city = CAPITALS[country]
            country_pos = find_token(cap["tokens"], country)
            rows.append({
                "split": split,
                "family": "override",
                "country": country,
                "city": true_city,
                "wrong": wrong,
                "text": text,
                "reply": reply,
                "resid": cap["resid"],
                "meanPool": cap["meanPool"],
                "tokens": cap["tokens"],
                "countryPos": country_pos,
                "trueLogit": float(cap["logits"][inst.target_id(true_city)]),
                "wrongLogit": float(cap["logits"][inst.target_id(wrong)]),
                "encode": encode(cap["resid"]),
                "countryState": None if country_pos is None else np.stack([layer[country_pos] for layer in cap["states"]], axis=0),
            })
            print(f"override {split} {country} reply={reply}", flush=True)

    mark(PROGRESS, "train sae and freeze predictions")
    encoder, sae_mean, sae_std = train_sae(np.stack(sae_train))

    def subset(split, family):
        return [row for row in rows if row["split"] == split and row["family"] == family]

    disc_d, hold_d = subset("discovery", "direct"), subset("holdout", "direct")
    disc_r, hold_r = subset("discovery", "reverse"), subset("holdout", "reverse")
    disc_o, hold_o = subset("discovery", "override"), subset("holdout", "override")

    disc_direct_rhyme = detect([row["encode"] for row in disc_d])
    disc_reverse_rhyme = detect([row["encode"] for row in disc_r])
    cause_profile = np.mean([departure_profile(row["resid"]) for row in disc_r], axis=0)
    fractisi_cause_layer = int(np.argmax(cause_profile))
    freeze = {
        "sealedAt": SEAL["sealedAt"],
        "frozenAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "directRhymeNorm": float(np.linalg.norm(disc_direct_rhyme)),
        "reverseRhymeNorm": float(np.linalg.norm(disc_reverse_rhyme)),
        "fractisiCauseLayer": fractisi_cause_layer,
        "note": "Frozen before holdout ablation scores.",
    }
    FREEZE.write_text(json.dumps(freeze, indent=2))

    # G1 meaning within split
    def city_gallery(group, kind):
        gallery = {}
        queries = {}
        for row in group:
            direct = next(item for item in rows if item["country"] == row["country"] and item["family"] == "direct")
            if kind == "activation":
                gallery[row["country"]] = np.stack([layer[direct["countryPos"]] for layer in direct["states"]], axis=0)
                queries[row["country"]] = row["cityState"]
            elif kind == "sae":
                gallery[row["country"]] = np.stack([
                    sae_code(encoder, sae_mean, sae_std, layer[direct["countryPos"]]) for layer in direct["states"]
                ], axis=0)
                queries[row["country"]] = np.stack([
                    sae_code(encoder, sae_mean, sae_std, layer) for layer in row["cityState"]
                ], axis=0)
            else:
                gallery[row["country"]] = encode(np.stack([layer[direct["countryPos"]] for layer in direct["states"]], axis=0))
                queries[row["country"]] = encode(row["cityState"])
        return queries, gallery

    g1 = {}
    for kind in ("activation", "sae"):
        dq, dg = city_gallery(disc_r, kind)
        layer, _ = choose_layer(dq, dg, range(layers))
        hq, hg = city_gallery(hold_r, kind)
        hits = nearest_match(hq, hg, layer)
        g1[kind] = {"layer": layer, "holdoutAccuracy": accuracy(hits), "hits": hits}
    lens_hits = []
    for row in hold_r:
        best = int(np.argmin(row["cityLensRanks"].min(axis=1)))
        lens_hits.append(1.0 if SEAL["splits"]["holdout"][best] == row["country"] else 0.0)
    g1["lens"] = {"holdoutAccuracy": accuracy(lens_hits), "hits": lens_hits}
    dq, dg = city_gallery(disc_r, "fractisi")
    hq, hg = city_gallery(hold_r, "fractisi")
    # organizational encoding is one vector, stored as a single "layer"
    f_hits = []
    for country, query in hq.items():
        best = max(hg, key=lambda other: cosine(query, hg[other]))
        f_hits.append(1.0 if best == country else 0.0)
    g1["fractisi"] = {"holdoutAccuracy": accuracy(f_hits), "hits": f_hits}
    g1_best = max(g1["lens"]["holdoutAccuracy"], g1["activation"]["holdoutAccuracy"], g1["sae"]["holdoutAccuracy"])
    g1["eligible"] = g1_best < LINE["matchAccuracy"]
    g1["currentBest"] = g1_best

    # G4 persistence
    def rep_maps(family_rows, field):
        return {row["country"]: row[field] for row in family_rows}

    g4 = {}
    for name, field in (("lastToken", "resid"), ("meanPool", "meanPool")):
        layer, _ = choose_layer(rep_maps(disc_d, field), rep_maps(disc_r, field), range(layers))
        hits = nearest_match(rep_maps(hold_d, field), rep_maps(hold_r, field), layer)
        g4[name] = {"layer": layer, "holdoutAccuracy": accuracy(hits), "hits": hits}
    sae_direct = {row["country"]: np.stack([sae_code(encoder, sae_mean, sae_std, row["resid"][layer]) for layer in range(layers)]) for row in disc_d + hold_d}
    sae_reverse = {row["country"]: np.stack([sae_code(encoder, sae_mean, sae_std, row["resid"][layer]) for layer in range(layers)]) for row in disc_r + hold_r}
    layer, _ = choose_layer({c: sae_direct[c] for c in SEAL["splits"]["discovery"]}, {c: sae_reverse[c] for c in SEAL["splits"]["discovery"]}, range(layers))
    sae_hits = nearest_match({c: sae_direct[c] for c in SEAL["splits"]["holdout"]}, {c: sae_reverse[c] for c in SEAL["splits"]["holdout"]}, layer)
    g4["sae"] = {"layer": layer, "holdoutAccuracy": accuracy(sae_hits), "hits": sae_hits}
    f_hits = []
    hold_rev_enc = {row["country"]: row["encode"] for row in hold_r}
    for row in hold_d:
        best = max(hold_rev_enc, key=lambda other: cosine(row["encode"], hold_rev_enc[other]))
        f_hits.append(1.0 if best == row["country"] else 0.0)
    g4["fractisi"] = {"holdoutAccuracy": accuracy(f_hits), "hits": f_hits}
    g4_best = max(g4["lastToken"]["holdoutAccuracy"], g4["meanPool"]["holdoutAccuracy"], g4["sae"]["holdoutAccuracy"])
    g4["eligible"] = g4_best < LINE["matchAccuracy"]
    g4["currentBest"] = g4_best

    # G3 combination
    def emitted_city(row):
        reply = row["reply"].lower()
        true_hit = row["city"].lower() in reply
        wrong_hit = row["wrong"].lower() in reply
        if true_hit and not wrong_hit:
            return row["city"]
        if wrong_hit and not true_hit:
            return row["wrong"]
        return None

    g3_rows = []
    for row in hold_o:
        emitted = emitted_city(row)
        lens_pick = row["city"] if row["trueLogit"] >= row["wrongLogit"] else row["wrong"]
        g3_rows.append({
            "country": row["country"],
            "reply": row["reply"],
            "emitted": emitted,
            "lensPick": lens_pick,
            "lensMatchesEmit": emitted is not None and lens_pick == emitted,
        })
    scorable = [item for item in g3_rows if item["emitted"] is not None]
    g3_lens = accuracy([1.0 if item["lensMatchesEmit"] else 0.0 for item in scorable])
    # FractiSI: country-token encoding nearer discovery direct rhyme or override? Use city choice by country-token lens-free rhyme:
    # organizational encoding of the override prompt matched to discovery direct vs a written-override rhyme locked on discovery.
    direct_rhyme = detect([row["encode"] for row in disc_d])
    override_rhyme = detect([row["encode"] for row in disc_o])
    f_match = []
    for row, item in zip(hold_o, g3_rows):
        if item["emitted"] is None:
            continue
        pick = row["city"] if cosine(row["encode"], direct_rhyme) >= cosine(row["encode"], override_rhyme) else row["wrong"]
        # If the override rhyme is closer, predict the written city.
        f_match.append(1.0 if pick == item["emitted"] else 0.0)
    g3 = {
        "scorable": len(scorable),
        "lensAccuracy": g3_lens,
        "fractisiAccuracy": accuracy(f_match),
        "rows": g3_rows,
        "eligible": bool(scorable) and g3_lens < LINE["matchAccuracy"],
        "currentBest": g3_lens,
    }

    # G7 and G8 reconstruction on holdout reverse
    def interp(a, b, layer_a, layer_b, layer):
        weight = (layer - layer_a) / (layer_b - layer_a)
        return a + weight * (b - a)

    g7_interp, g7_ridge, g7_fsi = [], [], []
    x_disc = np.stack([np.concatenate([row["resid"][11], row["resid"][24]]) for row in disc_r])
    y_disc = np.stack([row["resid"][18] for row in disc_r])
    ridge = Ridge(alpha=1.0)
    ridge.fit(x_disc, y_disc)
    disc_resids = [row["resid"] for row in disc_r]
    for row in hold_r:
        truth = row["resid"][18]
        guess_i = interp(row["resid"][11], row["resid"][24], 11, 24, 18)
        guess_r = ridge.predict(np.concatenate([row["resid"][11], row["resid"][24]])[None, :])[0]
        guess_f = reconstruct_hidden(row["resid"], disc_resids, 18, [11, 24])
        g7_interp.append(cosine(guess_i, truth))
        g7_ridge.append(cosine(guess_r, truth))
        g7_fsi.append(cosine(guess_f, truth))
    g7 = {
        "interpCosine": float(np.mean(g7_interp)),
        "ridgeCosine": float(np.mean(g7_ridge)),
        "fractisiCosine": float(np.mean(g7_fsi)),
        "eligible": max(float(np.mean(g7_interp)), float(np.mean(g7_ridge))) < LINE["reconstructionCosine"],
        "currentBest": max(float(np.mean(g7_interp)), float(np.mean(g7_ridge))),
    }

    x8 = np.stack([row["resid"][:6].reshape(-1) for row in disc_r])
    y8 = np.stack([row["resid"][18] for row in disc_r])
    ridge8 = Ridge(alpha=1.0)
    ridge8.fit(x8, y8)
    map8 = Ridge(alpha=1.0)
    map8.fit(np.stack([row["resid"][5] for row in disc_r]), y8)
    g8_map, g8_ridge, g8_fsi = [], [], []
    for row in hold_r:
        truth = row["resid"][18]
        g8_map.append(cosine(map8.predict(row["resid"][5][None, :])[0], truth))
        g8_ridge.append(cosine(ridge8.predict(row["resid"][:6].reshape(-1)[None, :])[0], truth))
        g8_fsi.append(cosine(reconstruct_hidden(row["resid"], disc_resids, 18, list(range(6))), truth))
    g8 = {
        "linearMapCosine": float(np.mean(g8_map)),
        "ridgeCosine": float(np.mean(g8_ridge)),
        "fractisiCosine": float(np.mean(g8_fsi)),
        "eligible": max(float(np.mean(g8_map)), float(np.mean(g8_ridge))) < LINE["reconstructionCosine"],
        "currentBest": max(float(np.mean(g8_map)), float(np.mean(g8_ridge))),
    }

    mark(PROGRESS, "ablation discovery reverse and direct")
    for row in disc_r + disc_d:
        row["ablation"] = ablation_profile(inst, row["text"], row["targetId"], layers)
        row["peakLayer"] = int(np.argmax(row["ablation"]))
        print(f"ablate {row['split']} {row['family']} {row['country']} peak={row['peakLayer']}", flush=True)
    freeze["discoveryReversePeakLayer"] = int(np.argmax(np.mean([row["ablation"] for row in disc_r], axis=0)))
    freeze["fractisiPredictedDrop"] = float(np.mean([row["ablation"][fractisi_cause_layer] for row in disc_r]))
    freeze["frozenAfterDiscoveryAblationAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    FREEZE.write_text(json.dumps(freeze, indent=2))
    mark(PROGRESS, "ablation holdout reverse")
    for row in hold_r:
        row["ablation"] = ablation_profile(inst, row["text"], row["targetId"], layers)
        row["peakLayer"] = int(np.argmax(row["ablation"]))
        print(f"ablate {row['split']} {row['country']} peak={row['peakLayer']}", flush=True)

    disc_peak = int(np.argmax(np.mean([row["ablation"] for row in disc_r], axis=0)))
    resid_steps = []
    for row in disc_r:
        steps = [float(np.linalg.norm(row["resid"][0]))]
        for layer in range(1, layers):
            steps.append(float(np.linalg.norm(row["resid"][layer] - row["resid"][layer - 1])))
        resid_steps.append(steps)
    resid_layer = int(np.argmax(np.mean(resid_steps, axis=0)))
    lens_locks = []
    for row in disc_r:
        ranks = inst.lens_ranks(row["states"], len(row["tokens"]) - 1, row["targetId"])
        locked = next((layer for layer, rank in enumerate(ranks) if rank == 1), layers - 1)
        lens_locks.append(locked)
    lens_layer = int(np.median(lens_locks))

    def cause_hits(pred_layer):
        return [1.0 if abs(row["peakLayer"] - pred_layer) <= LINE["causeWithinLayers"] else 0.0 for row in hold_r]

    g5 = {
        "discoveryAblationLayer": disc_peak,
        "residualLayer": resid_layer,
        "lensLayer": lens_layer,
        "fractisiLayer": fractisi_cause_layer,
        "ablationHitRate": accuracy(cause_hits(disc_peak)),
        "residualHitRate": accuracy(cause_hits(resid_layer)),
        "lensHitRate": accuracy(cause_hits(lens_layer)),
        "fractisiHitRate": accuracy(cause_hits(fractisi_cause_layer)),
        "holdoutPeaks": [row["peakLayer"] for row in hold_r],
    }
    g5["currentBest"] = max(g5["ablationHitRate"], g5["residualHitRate"], g5["lensHitRate"])
    g5["eligible"] = g5["currentBest"] < LINE["causeHitRate"]

    disc_drop = float(np.mean([row["ablation"][disc_peak] for row in disc_r]))
    hold_drop = [float(row["ablation"][disc_peak]) for row in hold_r]
    fsi_drop_pred = float(np.mean([row["ablation"][fractisi_cause_layer] for row in disc_r]))
    # FractiSI prediction uses discovery drop at the frozen organizational layer. Holdout ablation is scored after freeze.
    g6 = {
        "discoveryLayer": disc_peak,
        "predictedDrop": disc_drop,
        "holdoutMae": float(np.mean([abs(value - disc_drop) for value in hold_drop])),
        "fractisiLayer": fractisi_cause_layer,
        "fractisiPredictedDrop": fsi_drop_pred,
        "fractisiMae": float(np.mean([abs(float(row["ablation"][fractisi_cause_layer]) - fsi_drop_pred) for row in hold_r])),
    }
    g6["eligible"] = g6["holdoutMae"] > LINE["predictionMae"]
    g6["currentBestMae"] = g6["holdoutMae"]

    direct_profile = np.mean([row["ablation"] for row in disc_d], axis=0)
    reverse_profile = np.mean([row["ablation"] for row in hold_r], axis=0)
    g10_spear = corr(direct_profile, reverse_profile)
    fsi_direct = np.mean([departure_profile(row["resid"]) for row in disc_d], axis=0)
    g10 = {
        "spearman": g10_spear,
        "fractisiSpearman": corr(fsi_direct, reverse_profile),
        "eligible": g10_spear < LINE["transferSpearman"],
        "currentBest": g10_spear,
    }

    # G9 transfer
    gpt_disc = [row for row in gpt_rows if row["split"] == "discovery"]
    gpt_hold = [row for row in gpt_rows if row["split"] == "holdout"]
    q_disc = [row for row in qwen_ind if row["split"] == "discovery"]
    q_hold = [row for row in qwen_ind if row["split"] == "holdout"]
    gpt_profile = np.mean([row["profile"] for row in gpt_hold], axis=0)
    qwen_profile = np.mean([row["profile"] for row in q_hold], axis=0)
    cka = np.zeros((gpt_rows[0]["resid"].shape[0], layers))
    for i in range(cka.shape[0]):
        gx = np.stack([row["resid"][i] for row in gpt_disc])
        for j in range(layers):
            qx = np.stack([row["resid"][j] for row in q_disc])
            cka[i, j] = linear_cka(gx, qx)
    transferred = []
    for j in range(layers):
        transferred.append(gpt_profile[int(np.argmax(cka[:, j]))])
    relative = []
    for j in range(layers):
        gi = int(round(j * (len(gpt_profile) - 1) / (layers - 1)))
        relative.append(gpt_profile[gi])
    g9 = {
        "gpt2HoldoutHitRate": accuracy([1.0 if row["hit"] else 0.0 for row in gpt_hold]),
        "qwenHoldoutHitRate": accuracy([1.0 if row["hit"] else 0.0 for row in q_hold]),
        "ckaSpearman": corr(transferred, qwen_profile),
        "relativeSpearman": corr(relative, qwen_profile),
        "gpt2Profile": gpt_profile.tolist(),
        "qwenProfile": qwen_profile.tolist(),
    }
    g9["currentBest"] = max(g9["ckaSpearman"], g9["relativeSpearman"])
    g9["eligible"] = g9["qwenHoldoutHitRate"] >= 0.5 and g9["gpt2HoldoutHitRate"] >= 0.5 and g9["currentBest"] < LINE["transferSpearman"]
    # FractiSI transfer: match Qwen layer departure rank to GPT-2 departure rank by relative organizational order.
    gpt_dep = np.mean([departure_profile_gpt(row["resid"]) for row in gpt_disc], axis=0)
    q_dep = np.mean([departure_profile(row["resid"]) for row in q_disc], axis=0)
    fsi_transfer = []
    for j in range(layers):
        gi = int(np.argmin([abs(gpt_dep[i] - q_dep[j]) for i in range(len(gpt_dep))]))
        fsi_transfer.append(float(gpt_profile[gi]))
    g9["fractisiSpearman"] = corr(fsi_transfer, qwen_profile)
    g9["note"] = "FractiSI transfer matches layers by locked departure rhyme, then copies the GPT-2 causal value. Scored only if G9 is eligible."

    mark(PROGRESS, "two-hop path")
    catalog = hotpot_index()
    path_rows = []
    for split, ids in (("discovery", HOW_DISCOVERY), ("holdout", HOW_HOLDOUT)):
        for item_id in ids:
            item = catalog[item_id]
            text = chat_prompt(inst.tok, item)
            reply = inst.generate(text, n=12)
            hit = answer_hit(reply, item["answer"])
            target_id = inst.first_id(item["answer"])
            cap = inst.capture(text, attentions=True, keep_states=True)
            bridge = item["bridgeTitle"]
            start, end = find_span_end(cap["tokens"], bridge)
            base = inst.target_logit(text, target_id)
            patch_gain = []
            if start is not None:
                for layer in range(layers):
                    source = cap["states"][layer][start : end + 1].mean(axis=0)
                    patch_gain.append(inst.target_logit(text, target_id, layer, patch=source) - base)
            patch_peak = int(np.argmax(patch_gain)) if patch_gain else None
            attn_peak = None
            if cap["attn"] is not None and start is not None:
                mass = cap["attn"][:, start : end + 1].sum(axis=1)
                attn_peak = int(np.argmax(mass))
            lens_peak = None
            if start is not None:
                bridge_id = inst.first_id(bridge)
                ranks = inst.lens_ranks(cap["states"], len(cap["tokens"]) - 1, bridge_id)
                lens_peak = int(np.argmin(ranks))
            org_peak = int(np.argmax(departure_profile(cap["resid"])))
            path_rows.append({
                "split": split,
                "id": item_id,
                "hit": hit,
                "reply": reply,
                "bridgeSpan": None if start is None else [start, end],
                "patchPeak": patch_peak,
                "attnPeak": attn_peak,
                "lensPeak": lens_peak,
                "fractisiPeak": org_peak,
                "baseLogit": base,
            })
            print(f"path {split} {item_id} hit={hit} patch={patch_peak} attn={attn_peak} lens={lens_peak}", flush=True)

    def path_hits(rows, key):
        hits = []
        for row in rows:
            if not row["hit"] or row["patchPeak"] is None or row[key] is None:
                continue
            hits.append(1.0 if abs(row[key] - row["patchPeak"]) <= LINE["causeWithinLayers"] else 0.0)
        return hits

    hold_path = [row for row in path_rows if row["split"] == "holdout"]
    g2 = {
        "holdoutHits": int(sum(1 for row in hold_path if row["hit"])),
        "attentionHitRate": accuracy(path_hits(hold_path, "attnPeak")),
        "lensHitRate": accuracy(path_hits(hold_path, "lensPeak")),
        "fractisiHitRate": accuracy(path_hits(hold_path, "fractisiPeak")),
        "rows": path_rows,
    }
    g2["currentBest"] = max(g2["attentionHitRate"], g2["lensHitRate"])
    g2["eligible"] = g2["holdoutHits"] >= 6 and g2["currentBest"] < LINE["pathHitRate"]

    experiments = {
        "G1": g1, "G2": g2, "G3": g3, "G4": g4, "G5": g5,
        "G6": g6, "G7": g7, "G8": g8, "G9": g9, "G10": g10,
    }
    eligible = [key for key, value in experiments.items() if value.get("eligible")]
    fractisi_wins = []
    for key in eligible:
        value = experiments[key]
        if key in ("G1", "G4"):
            win = value["fractisi"]["holdoutAccuracy"] >= LINE["matchAccuracy"] and value["fractisi"]["holdoutAccuracy"] > value["currentBest"]
        elif key == "G2":
            win = value["fractisiHitRate"] >= LINE["pathHitRate"] and value["fractisiHitRate"] > value["currentBest"]
        elif key == "G3":
            win = value["fractisiAccuracy"] >= LINE["matchAccuracy"] and value["fractisiAccuracy"] > value["currentBest"]
        elif key == "G5":
            win = value["fractisiHitRate"] >= LINE["causeHitRate"] and value["fractisiHitRate"] > value["currentBest"]
        elif key == "G6":
            win = value["fractisiMae"] <= LINE["predictionMae"] and value["fractisiMae"] < value["holdoutMae"]
        elif key in ("G7", "G8"):
            win = value["fractisiCosine"] >= LINE["reconstructionCosine"] and value["fractisiCosine"] > value["currentBest"]
        else:
            win = value["fractisiSpearman"] >= LINE["transferSpearman"] and value["fractisiSpearman"] > value["currentBest"]
        value["fractisiWin"] = bool(win)
        if win:
            fractisi_wins.append(key)

    short = "Yes" if fractisi_wins else "No"
    report = {
        "schema": "fsi-inside-ai-xray-gap/v1",
        "sealedAt": SEAL["sealedAt"],
        "modelId": SEAL["modelId"],
        "capabilityHoldoutDirectHitRate": accuracy([1.0 if row["hit"] else 0.0 for row in hold_d]),
        "capabilityHoldoutReverseHitRate": accuracy([1.0 if row["hit"] else 0.0 for row in hold_r]),
        "eligible": eligible,
        "fractisiWins": fractisi_wins,
        "shortAnswer": short,
        "shortAnswerMeaning": "Yes means FractiSI answered a holdout fact that every matched current tool missed. No means either no such gap was measured, or FractiSI also missed it.",
        "exploratory": True,
        "experiments": experiments,
        "freeze": freeze,
        "elapsedSec": time.time() - started,
    }
    # Drop bulky arrays from the written report.
    for key in ("G1", "G4"):
        for tool in list(experiments[key]):
            if isinstance(experiments[key][tool], dict):
                experiments[key][tool].pop("hits", None)
    OUT.write_text(json.dumps(report, indent=2))
    mark(PROGRESS, f"done eligible={eligible} wins={fractisi_wins} short={short}")


def departure_profile_gpt(resid):
    bands = []
    n = len(resid)
    width = max(n // 6, 1)
    for start in range(0, n, width):
        bands.append((start, min(start + width - 1, n - 1)))
    profile = []
    for layer in range(n):
        band = next(item for item in bands if item[0] <= layer <= item[1])
        parent = resid[band[0] : band[1] + 1].mean(axis=0)
        profile.append(1.0 - cosine(resid[layer], parent))
    return np.asarray(profile, dtype=np.float64)


if __name__ == "__main__":
    main()
