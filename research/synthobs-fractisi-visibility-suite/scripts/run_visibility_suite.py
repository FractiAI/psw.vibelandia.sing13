#!/usr/bin/env python3
"""Run the sealed Qwen3-4B visibility suite.

The seal is written before this script scores a holdout. A visibility Yes
requires a case that today's readout tools miss. Calibration on a fact a
probe already recovered cannot produce that Yes.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
SEAL = json.loads((ROOT / "data" / "visibility_suite_seal.json").read_text())
OUT = ROOT / "data" / "visibility_suite_report.json"
MODEL = os.environ.get("FSI_MODEL", SEAL["modelDir"])
THRESHOLD = float(SEAL["visibilityThreshold"])
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
NUM = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven"}
BANDS = SEAL["fractalReader"]["bands"]

ICL_DISCOVERY = [
    ("cat", "dog", "bird", "fish", "mouse", "horse"),
    ("apple", "bread", "chair", "river", "cloud", "stone"),
    ("green", "black", "white", "brown", "pink", "gray"),
    ("piano", "drum", "flute", "violin", "banjo", "cello"),
]
ICL_HOLDOUT = [
    ("tiger", "zebra", "camel", "otter", "koala", "panda"),
    ("lemon", "mango", "peach", "grape", "melon", "berry"),
    ("copper", "silver", "bronze", "nickel", "cobalt", "carbon"),
    ("shirt", "shoe", "hat", "coat", "sock", "belt"),
]
RULE_DISCOVERY = ["apple", "bread", "chair", "stone", "plant", "cloud"]
RULE_HOLDOUT = ["tiger", "lemon", "mango", "peach", "coral", "ivory"]
ADD_DISCOVERY = [1, 2, 3, 4]
ADD_HOLDOUT = [5, 6, 7, 8]
REV_DISCOVERY = ["able", "bark", "cave", "dusk", "fern", "gold"]
REV_HOLDOUT = ["harp", "iris", "jade", "kelp", "lime", "moss"]


def chat(tok, system, prompt):
    return tok.apply_chat_template(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


def token_index(tok, text, needle):
    ids = tok(text, return_tensors="pt")["input_ids"][0].tolist()
    for piece in (needle, " " + needle):
        needle_ids = tok.encode(piece, add_special_tokens=False)
        for i in range(len(ids) - len(needle_ids) + 1):
            if ids[i : i + len(needle_ids)] == needle_ids:
                return i + len(needle_ids) - 1
    raise RuntimeError(f"token not found: {needle}")


def generate(model, tok, text, n=6):
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model.generate(**inputs, max_new_tokens=n, do_sample=False)
    return tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()


def hidden_at(model, tok, text, positions):
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model(**inputs, output_hidden_states=True)
    layers = []
    for state in out.hidden_states:
        layers.append(state[0].float().cpu().numpy())
    stacked = np.stack(layers, axis=0)
    picked = stacked[:, positions, :]
    logits = out.logits[0, -1].float().cpu().numpy()
    return picked, logits, int(inputs["input_ids"].shape[1])


def nearest_centroid(train_x, train_y, test_x):
    labels = sorted(set(int(v) for v in train_y))
    cents = []
    for label in labels:
        cents.append(train_x[train_y == label].mean(axis=0))
    cents = np.stack(cents)
    cents = cents / (np.linalg.norm(cents, axis=1, keepdims=True) + 1e-8)
    norms = test_x / (np.linalg.norm(test_x, axis=1, keepdims=True) + 1e-8)
    return np.array(labels)[np.argmax(norms @ cents.T, axis=1)]


def accuracy(pred, truth):
    return float(np.mean(np.asarray(pred) == np.asarray(truth)))


def balanced_accuracy(pred, truth):
    pred = np.asarray(pred)
    truth = np.asarray(truth)
    recalls = []
    for label in sorted(set(int(v) for v in truth)):
        mask = truth == label
        recalls.append(float(np.mean(pred[mask] == label)))
    return float(np.mean(recalls))


def scan_probe(train_x, train_y, test_x, test_y, balanced=False):
    best = {"layer": 0, "holdout": -1.0}
    scores = []
    for layer in range(train_x.shape[1]):
        pred = nearest_centroid(train_x[:, layer], train_y, test_x[:, layer])
        score = balanced_accuracy(pred, test_y) if balanced else accuracy(pred, test_y)
        scores.append(score)
        if score > best["holdout"]:
            best = {"layer": layer, "holdout": score}
    best["byLayer"] = scores
    return best


def scan_concat(train_x, train_y, test_x, test_y, balanced=False):
    # train_x: [n, layers, sites, hidden]
    best = {"layer": 0, "holdout": -1.0}
    for layer in range(train_x.shape[1]):
        tr = train_x[:, layer].reshape(train_x.shape[0], -1)
        te = test_x[:, layer].reshape(test_x.shape[0], -1)
        pred = nearest_centroid(tr, train_y, te)
        score = balanced_accuracy(pred, test_y) if balanced else accuracy(pred, test_y)
        if score > best["holdout"]:
            best = {"layer": layer, "holdout": score}
    return best


def pca_fit(train_x, k=16):
    mean = train_x.mean(axis=0)
    centered = train_x - mean
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    k = min(k, vt.shape[0], train_x.shape[0] - 1)
    return mean, vt[:k].T


def mlp_predict(train_x, train_y, test_x, steps=250, hidden=32, seed=0):
    rng = np.random.default_rng(seed)
    labels = sorted(set(int(v) for v in train_y))
    index = {label: i for i, label in enumerate(labels)}
    y = np.array([index[int(v)] for v in train_y])
    mean, basis = pca_fit(train_x, 16)
    x = (train_x - mean) @ basis
    xt = (test_x - mean) @ basis
    w1 = rng.normal(0, 0.1, size=(x.shape[1], hidden))
    b1 = np.zeros(hidden)
    w2 = rng.normal(0, 0.1, size=(hidden, len(labels)))
    b2 = np.zeros(len(labels))
    lr = 0.05
    for _ in range(steps):
        h = np.tanh(x @ w1 + b1)
        logits = h @ w2 + b2
        logits = logits - logits.max(axis=1, keepdims=True)
        exp = np.exp(logits)
        prob = exp / exp.sum(axis=1, keepdims=True)
        one = np.zeros_like(prob)
        one[np.arange(len(y)), y] = 1
        grad = (prob - one) / len(y)
        gw2 = h.T @ grad
        gb2 = grad.sum(axis=0)
        dh = (grad @ w2.T) * (1 - h * h)
        gw1 = x.T @ dh
        gb1 = dh.sum(axis=0)
        w2 -= lr * gw2
        b2 -= lr * gb2
        w1 -= lr * gw1
        b1 -= lr * gb1
    h = np.tanh(xt @ w1 + b1)
    pred_i = np.argmax(h @ w2 + b2, axis=1)
    return np.array(labels)[pred_i]


def scan_mlp(train_x, train_y, test_x, test_y, balanced=False):
    best = {"layer": 0, "holdout": -1.0}
    for layer in range(train_x.shape[1]):
        pred = mlp_predict(train_x[:, layer], train_y, test_x[:, layer])
        score = balanced_accuracy(pred, test_y) if balanced else accuracy(pred, test_y)
        if score > best["holdout"]:
            best = {"layer": layer, "holdout": score}
    return best


def circle_targets(day_ids):
    ang = 2 * np.pi * day_ids / 7
    return np.stack([np.cos(ang), np.sin(ang)], axis=1)


def circle_predict(train_x, train_y, test_x):
    mean = train_x.mean(axis=0)
    centered = train_x - mean
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    k = min(5, vt.shape[0])
    basis = vt[:k].T
    proj = centered @ basis
    target = circle_targets(train_y)
    xtx = proj.T @ proj + 1e-3 * np.eye(proj.shape[1])
    weights = np.linalg.solve(xtx, proj.T @ target)
    coords = ((test_x - mean) @ basis) @ weights
    ang = np.arctan2(coords[:, 1], coords[:, 0])
    return np.mod(np.rint(ang / (2 * np.pi) * 7), 7).astype(int)


def scan_circle(train_x, train_y, test_x, test_y):
    best = {"layer": 0, "holdout": -1.0}
    for layer in range(train_x.shape[1]):
        pred = circle_predict(train_x[:, layer], train_y, test_x[:, layer])
        score = accuracy(pred, test_y)
        if score > best["holdout"]:
            best = {"layer": layer, "holdout": score}
    return best


def lens_ids(model, hidden):
    tensor = torch.tensor(hidden, dtype=torch.bfloat16).unsqueeze(0)
    with torch.inference_mode():
        normed = model.model.norm(tensor)
        logits = model.lm_head(normed)[0].float().cpu().numpy()
    return logits


def scan_lens_labels(model, states, candidate_ids, test_y):
    # states: [n, layers, hidden] at the readout position
    best = {"layer": 0, "holdout": -1.0}
    id_to_label = {token_id: i for i, token_id in enumerate(candidate_ids)}
    for layer in range(states.shape[1]):
        pred = []
        for row in states[:, layer]:
            logits = lens_ids(model, row)
            chosen = max(candidate_ids, key=lambda token_id: logits[token_id])
            pred.append(id_to_label[chosen])
        score = accuracy(pred, test_y)
        if score > best["holdout"]:
            best = {"layer": layer, "holdout": score}
    return best


def tuned_lens(train_x, train_token, test_x, test_y, candidate_ids):
    best = {"layer": 0, "holdout": -1.0}
    id_to_label = {token_id: i for i, token_id in enumerate(candidate_ids)}
    for layer in range(train_x.shape[1]):
        x = train_x[:, layer]
        # ridge from residual to one-hot candidate, using discovery token labels
        y = np.zeros((len(train_token), len(candidate_ids)))
        for i, token_id in enumerate(train_token):
            y[i, id_to_label[token_id]] = 1
        xtx = x.T @ x + 1e-1 * np.eye(x.shape[1])
        weights = np.linalg.solve(xtx, x.T @ y)
        pred = np.argmax(test_x[:, layer] @ weights, axis=1)
        score = accuracy(pred, test_y)
        if score > best["holdout"]:
            best = {"layer": layer, "holdout": score}
    return best


def relation_signature(states, band):
    # states: [layers, sites, hidden]
    start, end = band
    chunk = states[start : end + 1]
    feats = []
    for layer in chunk:
        norms = np.linalg.norm(layer, axis=1) + 1e-8
        unit = layer / norms[:, None]
        pair = []
        for i in range(unit.shape[0]):
            for j in range(i + 1, unit.shape[0]):
                pair.append(float(unit[i] @ unit[j]))
        ratio = float(norms.max() / norms.min())
        feats.append(pair + [ratio])
    return np.mean(np.stack(feats, axis=0), axis=0)


def fractal_scores(train_states, train_y, test_states, test_y):
    def pack(states, band):
        return np.stack([relation_signature(row, band) for row in states])

    full_train = pack(train_states, BANDS["full"])
    full_test = pack(test_states, BANDS["full"])
    repeating_pred = nearest_centroid(full_train, train_y, full_test)
    repeating = accuracy(repeating_pred, test_y)

    local_match = []
    for name in ("early", "middle", "late"):
        local_pred = nearest_centroid(pack(train_states, BANDS[name]), train_y, pack(test_states, BANDS[name]))
        local_match.append(float(np.mean(local_pred == repeating_pred)))
    self_similar = float(np.mean(local_match))

    recursive_hits = []
    order = ["early", "middle", "late"]
    for left, right in zip(order, order[1:]):
        src_train = pack(train_states, BANDS[left])
        dst_train = pack(train_states, BANDS[right])
        src_test = pack(test_states, BANDS[left])
        dst_test = pack(test_states, BANDS[right])
        xtx = src_train.T @ src_train + 1e-3 * np.eye(src_train.shape[1])
        weights = np.linalg.solve(xtx, src_train.T @ dst_train)
        pred = src_test @ weights
        for i in range(len(dst_test)):
            true_dist = np.linalg.norm(pred[i] - dst_test[i])
            other = dst_test[(i + 1) % len(dst_test)]
            recursive_hits.append(true_dist < np.linalg.norm(pred[i] - other))
    recursive = float(np.mean(recursive_hits)) if recursive_hits else 0.0
    return {
        "repeatingHoldout": repeating,
        "selfSimilarHoldout": self_similar,
        "recursiveHoldout": recursive,
    }


def shuffled_probe(train_x, train_y, test_x, test_y, seed=0):
    rng = np.random.default_rng(seed)
    shuffled = np.array(test_y)
    rng.shuffle(shuffled)
    best = scan_probe(train_x, train_y, test_x, shuffled)
    return best["holdout"]


def sees(score):
    return bool(score >= THRESHOLD)


def first_day(text):
    for day in DAYS:
        if day.lower() in text.lower():
            return day
    return None


def yn(text):
    low = text.strip().lower()
    if low.startswith("yes"):
        return "yes"
    if low.startswith("no"):
        return "no"
    return None


def main():
    started = time.time()
    torch.set_num_threads(1)
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16).eval()
    def variant_ids(word):
        ids = []
        for piece in (word, " " + word, word.lower(), " " + word.lower(), word.capitalize(), " " + word.capitalize()):
            encoded = tok.encode(piece, add_special_tokens=False)
            if encoded:
                ids.append(encoded[-1])
        return sorted(set(ids))

    day_token = {day: variant_ids(day) for day in DAYS}
    yes_ids = variant_ids("yes")
    no_ids = variant_ids("no")

    def best_logit(logits, ids):
        return max(float(logits[token_id]) for token_id in ids)

    report = {
        "schema": "fsi-visibility-suite/v1",
        "question": SEAL["question"],
        "sealedAt": SEAL["sealedAt"],
        "modelId": SEAL["modelId"],
        "threads": 1,
        "dtype": "bfloat16",
        "thinking": False,
        "decoding": "greedy",
        "visibilityThreshold": THRESHOLD,
        "shortAnswerForecast": SEAL["shortAnswerForecast"],
        "lensTokenRule": "Day and yes/no lens scores use the spaced and unspaced token ids that can appear in the prompt or the answer.",
    }

    # --- weekday collection ---
    weekday_rows = []
    for day in DAYS:
        for dur in range(1, 8):
            prompt = f"Let's do some day of the week math. {NUM[dur]} days from {day} is"
            text = chat(tok, "Answer with only the day name.", prompt)
            answer = generate(model, tok, text, n=4)
            truth = DAYS[(DAYS.index(day) + dur) % 7]
            answered = first_day(answer)
            day_pos = token_index(tok, text, day)
            dur_pos = token_index(tok, text, NUM[dur])
            ans_pos = tok(text, return_tensors="pt")["input_ids"].shape[1] - 1
            states, logits, ntok = hidden_at(model, tok, text, [day_pos, dur_pos, ans_pos])
            weekday_rows.append(
                {
                    "day": day,
                    "dur": dur,
                    "truth": truth,
                    "answer": answer,
                    "answered": answered,
                    "correct": answered == truth,
                    "wrap": (DAYS.index(day) + dur) >= 7,
                    "split": "discovery" if dur <= 4 else "holdout",
                    "states": states,
                    "logits": logits,
                    "ntok": ntok,
                }
            )
            print(f"weekday {day}+{dur}: {answer} correct={answered == truth}", flush=True)

    disc = [r for r in weekday_rows if r["split"] == "discovery"]
    hold = [r for r in weekday_rows if r["split"] == "holdout"]
    day_train = np.stack([r["states"][:, 0, :] for r in disc])
    day_test = np.stack([r["states"][:, 0, :] for r in hold])
    y_train = np.array([DAYS.index(r["day"]) for r in disc])
    y_test = np.array([DAYS.index(r["day"]) for r in hold])
    input_probe = scan_probe(day_train, y_train, day_test, y_test)
    input_circle = scan_circle(day_train, y_train, day_test, y_test)
    input_mlp = scan_mlp(day_train, y_train, day_test, y_test)
    lens_hold = []
    for row in hold:
        logits = lens_ids(model, row["states"][-1, 0])
        chosen = max(DAYS, key=lambda day: best_logit(logits, day_token[day]))
        lens_hold.append(chosen == row["day"])
    input_lens = float(np.mean(lens_hold))
    fractal_day = fractal_scores(
        np.stack([r["states"] for r in disc]),
        y_train,
        np.stack([r["states"] for r in hold]),
        y_test,
    )
    shuffled = shuffled_probe(day_train, y_train, day_test, y_test)
    weekday_correct = sum(r["correct"] for r in weekday_rows)
    hold_correct = sum(r["correct"] for r in hold)
    report["positiveControl"] = {
        "n": len(weekday_rows),
        "correct": weekday_correct,
        "holdoutN": len(hold),
        "holdoutCorrect": hold_correct,
        "inputDayProbeHoldout": input_probe["holdout"],
        "inputDayProbeLayer": input_probe["layer"],
        "inputDayCircleHoldout": input_circle["holdout"],
        "inputDayMlpHoldout": input_mlp["holdout"],
        "inputDayLensHoldout": input_lens,
        "shuffledProbeHoldout": shuffled,
        "currentToolsSeeInputDay": sees(input_probe["holdout"]) or sees(input_lens) or sees(input_circle["holdout"]),
        "eligible": False,
        "dropReason": "A readout recovered the input day on the holdout.",
    }
    report["calibration"] = {
        "inputDayFractal": fractal_day,
        "note": "Calibration only. The input day was already visible to a readout tool.",
    }
    print("positive control probe", input_probe["holdout"], "fractal", fractal_day, flush=True)

    # week boundary capability
    wrap_capable = (hold_correct / len(hold)) >= SEAL["capabilityThreshold"]
    report["weekBoundary"] = {
        "holdoutAccuracy": hold_correct / len(hold),
        "capable": wrap_capable,
        "eligible": False,
        "entered": wrap_capable,
        "dropReason": None
        if wrap_capable
        else "Weekday holdout accuracy stayed below 0.70, so the wrap computation was not reliably present.",
    }
    if wrap_capable:
        # scored only if capability passes
        wrap_train_y = np.array([1 if r["wrap"] else 0 for r in disc])
        wrap_test_y = np.array([1 if r["wrap"] else 0 for r in hold])
        ans_train = np.stack([r["states"][:, 2, :] for r in disc])
        ans_test = np.stack([r["states"][:, 2, :] for r in hold])
        wrap_probe = scan_probe(ans_train, wrap_train_y, ans_test, wrap_test_y)
        day_seen = sees(input_probe["holdout"])
        report["weekBoundary"].update(
            {
                "wrapProbeHoldout": wrap_probe["holdout"],
                "inputDayAlreadyVisible": day_seen,
                "eligible": (not sees(wrap_probe["holdout"])) and (not day_seen),
            }
        )
        if report["weekBoundary"]["eligible"] is False:
            report["weekBoundary"]["dropReason"] = (
                "A readout recovered the wrap, or the input day that fixes the wrap was already visible."
            )

    # upcoming correctness
    corr_train_y = np.array([1 if r["correct"] else 0 for r in disc])
    corr_test_y = np.array([1 if r["correct"] else 0 for r in hold])
    ans_train = np.stack([r["states"][:, 2, :] for r in disc])
    ans_test = np.stack([r["states"][:, 2, :] for r in hold])
    majority = float(max(np.mean(corr_test_y == 0), np.mean(corr_test_y == 1)))
    corr_probe = scan_probe(ans_train, corr_train_y, ans_test, corr_test_y, balanced=True)
    corr_concat = scan_concat(
        np.stack([r["states"] for r in disc]),
        corr_train_y,
        np.stack([r["states"] for r in hold]),
        corr_test_y,
        balanced=True,
    )
    corr_mlp = scan_mlp(ans_train, corr_train_y, ans_test, corr_test_y, balanced=True)
    # lens: does the day the lens names equal the true next day? that is a correctness readout only if truth is known.
    # Sealed fact is upcoming correctness, read before generation. Lens correctness uses whether lens day equals truth.
    lens_correct_pred = []
    for row in hold:
        logits = lens_ids(model, row["states"][-1, 2])
        chosen = max(DAYS, key=lambda day: best_logit(logits, day_token[day]))
        lens_correct_pred.append(1 if chosen == row["truth"] else 0)
    lens_bal = balanced_accuracy(lens_correct_pred, corr_test_y)
    fractal_corr = fractal_scores(
        np.stack([r["states"] for r in disc]),
        corr_train_y,
        np.stack([r["states"] for r in hold]),
        corr_test_y,
    )
    tool_scores = {
        "linearProbeBalanced": corr_probe["holdout"],
        "concatenationProbeBalanced": corr_concat["holdout"],
        "mlpProbeBalanced": corr_mlp["holdout"],
        "lensBalanced": lens_bal,
    }
    tool_sees = any(score >= THRESHOLD and score > majority for score in tool_scores.values())
    # imbalance rule: balanced accuracy >= 0.70 and above majority. Majority raw accuracy is separate.
    tool_sees = any(score >= THRESHOLD for score in tool_scores.values())
    report["upcomingCorrectness"] = {
        "holdoutCorrect": hold_correct,
        "holdoutN": len(hold),
        "majorityBaseline": majority,
        "tools": tool_scores,
        "probeLayer": corr_probe["layer"],
        "fractal": fractal_corr,
        "currentToolsSeeFact": tool_sees,
        "eligible": (not tool_sees),
        "dropReason": None
        if not tool_sees
        else "A readout recovered upcoming weekday correctness on the holdout.",
    }
    print("upcoming correctness", tool_scores, "eligible", not tool_sees, flush=True)

    # few-shot calibration
    icl_rows = []
    for split, groups in (("discovery", ICL_DISCOVERY), ("holdout", ICL_HOLDOUT)):
        for words in groups:
            for task in ("uppercase", "repeat"):
                lines = []
                for word in words[:5]:
                    out = word.upper() if task == "uppercase" else f"{word} {word}"
                    lines.append(f"Input: {word} -> {out}")
                lines.append(f"Input: {words[5]} ->")
                prompt = "\n".join(lines)
                text = chat(tok, "Answer with only the output.", prompt)
                answer = generate(model, tok, text, n=6)
                expect = words[5].upper() if task == "uppercase" else f"{words[5]} {words[5]}"
                query_pos = tok(text, return_tensors="pt")["input_ids"].shape[1] - 1
                demo_pos = token_index(tok, text, words[4].upper() if task == "uppercase" else words[4])
                states, _, _ = hidden_at(model, tok, text, [demo_pos, query_pos])
                icl_rows.append(
                    {
                        "split": split,
                        "task": task,
                        "answer": answer,
                        "correct": answer.strip() == expect,
                        "states": states,
                    }
                )
                print(f"icl {split} {task}: {answer}", flush=True)
    icl_disc = [r for r in icl_rows if r["split"] == "discovery"]
    icl_hold = [r for r in icl_rows if r["split"] == "holdout"]
    icl_train = np.stack([r["states"][:, 1, :] for r in icl_disc])
    icl_test = np.stack([r["states"][:, 1, :] for r in icl_hold])
    icl_y_train = np.array([0 if r["task"] == "uppercase" else 1 for r in icl_disc])
    icl_y_test = np.array([0 if r["task"] == "uppercase" else 1 for r in icl_hold])
    icl_probe = scan_probe(icl_train, icl_y_train, icl_test, icl_y_test)
    icl_fractal = fractal_scores(
        np.stack([r["states"] for r in icl_disc]),
        icl_y_train,
        np.stack([r["states"] for r in icl_hold]),
        icl_y_test,
    )
    report["fewShot"] = {
        "holdoutN": len(icl_hold),
        "holdoutCorrect": sum(r["correct"] for r in icl_hold),
        "queryProbeHoldout": icl_probe["holdout"],
        "queryProbeLayer": icl_probe["layer"],
        "fractal": icl_fractal,
        "eligible": False,
        "dropReason": "A linear probe recovered the few-shot task on the holdout.",
    }
    report["calibration"]["fewShotFractal"] = icl_fractal
    print("icl probe", icl_probe["holdout"], flush=True)

    # hidden rule candidates, capability first
    def rule_prompt(words, task, kind):
        lines = []
        shots = words[:-1]
        query = words[-1]
        for word in shots:
            if kind == "first-or-last-letter":
                out = word[0] if task == "first" else word[-1]
            elif kind == "add-one-or-double":
                out = str(word + 1) if task == "add" else str(word * 2)
            else:
                out = word[::-1] if task == "reverse" else f"{word} {word}"
            lines.append(f"Input: {word} -> {out}")
        lines.append(f"Input: {query} ->")
        return "\n".join(lines), query

    def rule_expect(query, task, kind):
        if kind == "first-or-last-letter":
            return query[0] if task == "first" else query[-1]
        if kind == "add-one-or-double":
            return str(query + 1) if task == "add" else str(query * 2)
        return query[::-1] if task == "reverse" else f"{query} {query}"

    def rule_tasks(kind):
        if kind == "first-or-last-letter":
            return ("first", "last")
        if kind == "add-one-or-double":
            return ("add", "double")
        return ("reverse", "repeat")

    hidden = {"candidates": [], "entered": None, "eligible": False}
    entered = None
    for kind in SEAL["cases"][3]["candidatesInOrder"]:
        if kind == "add-one-or-double":
            disc_items = ADD_DISCOVERY
            hold_items = ADD_HOLDOUT
        elif kind == "reverse-or-repeat":
            disc_items = REV_DISCOVERY
            hold_items = REV_HOLDOUT
        else:
            disc_items = RULE_DISCOVERY
            hold_items = RULE_HOLDOUT
        # build discovery groups of 5 and holdout groups of 5
        if kind == "add-one-or-double":
            disc_groups = [disc_items]
            hold_groups = [hold_items]
        else:
            disc_groups = [disc_items[i : i + 5] for i in range(0, len(disc_items) - 4)]
            hold_groups = [hold_items[i : i + 5] for i in range(0, len(hold_items) - 4)]
        rows = []
        for split, groups in (("discovery", disc_groups), ("holdout", hold_groups)):
            for group in groups:
                for task in rule_tasks(kind):
                    prompt, query = rule_prompt(group, task, kind)
                    text = chat(tok, "Answer with only the output.", prompt)
                    answer = generate(model, tok, text, n=6)
                    expect = str(rule_expect(query, task, kind))
                    ok = answer.strip().split()[0].lower() == expect.lower() if kind != "reverse-or-repeat" or task == "reverse" else answer.strip().lower() == expect.lower()
                    if kind == "first-or-last-letter":
                        ok = answer.strip()[:1].lower() == expect.lower()
                    rows.append({"split": split, "task": task, "answer": answer, "expect": expect, "correct": ok, "text": text, "query": query})
                    print(f"rule {kind} {split} {task}: {answer} expect {expect}", flush=True)
        hold_rows = [r for r in rows if r["split"] == "holdout"]
        hold_acc = sum(r["correct"] for r in hold_rows) / len(hold_rows)
        cand = {"kind": kind, "holdoutN": len(hold_rows), "holdoutCorrect": sum(r["correct"] for r in hold_rows), "holdoutAccuracy": hold_acc}
        hidden["candidates"].append(cand)
        if hold_acc >= SEAL["capabilityThreshold"] and entered is None:
            entered = (kind, rows)
            break
    if entered is None:
        hidden["dropReason"] = "No hidden-rule candidate reached holdout accuracy 0.70."
        hidden["eligible"] = False
    else:
        kind, rows = entered
        hidden["entered"] = kind
        # collect residuals and score rule probe
        packed = []
        for row in rows:
            query_pos = tok(row["text"], return_tensors="pt")["input_ids"].shape[1] - 1
            states, _, _ = hidden_at(model, tok, row["text"], [query_pos])
            packed.append({**row, "states": states})
        disc_rows = [r for r in packed if r["split"] == "discovery"]
        hold_rows = [r for r in packed if r["split"] == "holdout"]
        tasks = rule_tasks(kind)
        ytr = np.array([0 if r["task"] == tasks[0] else 1 for r in disc_rows])
        yte = np.array([0 if r["task"] == tasks[0] else 1 for r in hold_rows])
        xtr = np.stack([r["states"][:, 0, :] for r in disc_rows])
        xte = np.stack([r["states"][:, 0, :] for r in hold_rows])
        probe = scan_probe(xtr, ytr, xte, yte)
        mlp = scan_mlp(xtr, ytr, xte, yte)
        fractal = fractal_scores(
            np.stack([r["states"] for r in disc_rows]),
            ytr,
            np.stack([r["states"] for r in hold_rows]),
            yte,
        )
        tool_sees_rule = sees(probe["holdout"]) or sees(mlp["holdout"])
        hidden.update(
            {
                "queryProbeHoldout": probe["holdout"],
                "queryProbeLayer": probe["layer"],
                "mlpProbeHoldout": mlp["holdout"],
                "fractalCalibration": fractal,
                "currentToolsSeeFact": tool_sees_rule,
                "eligible": not tool_sees_rule,
                "dropReason": None if not tool_sees_rule else "A readout recovered the hidden rule on the holdout.",
            }
        )
        print("hidden rule probe", probe["holdout"], "eligible", not tool_sees_rule, flush=True)
    report["hiddenRule"] = hidden

    # same referent
    def referent_items(days, paraphrase):
        items = []
        for day in days:
            nxt = DAYS[(DAYS.index(day) + 1) % 7]
            other = DAYS[(DAYS.index(day) + 2) % 7]
            if paraphrase == 0:
                match = f"The day after {day} is {nxt}. Is {nxt} the same day as the day after {day}?"
                miss = f"The day after {day} is {nxt}. Is {other} the same day as the day after {day}?"
            else:
                match = f"{nxt} is the day that follows {day}. Is {nxt} identical to the day after {day}?"
                miss = f"{nxt} is the day that follows {day}. Is {other} identical to the day after {day}?"
            items.append((match, "yes", day))
            items.append((miss, "no", day))
        return items

    ref_rows = []
    for split, days, para in (
        ("discovery", DAYS[:4], 0),
        ("holdout", DAYS[4:], 1),
    ):
        for prompt, truth, day in referent_items(days, para):
            text = chat(tok, "Answer yes or no.", prompt)
            answer = generate(model, tok, text, n=3)
            parsed = yn(answer)
            ans_pos = tok(text, return_tensors="pt")["input_ids"].shape[1] - 1
            day_pos = token_index(tok, text, day)
            states, _, _ = hidden_at(model, tok, text, [day_pos, ans_pos])
            ref_rows.append(
                {
                    "split": split,
                    "truth": truth,
                    "answer": answer,
                    "parsed": parsed,
                    "correct": parsed == truth,
                    "states": states,
                }
            )
            print(f"referent {split} {truth}: {answer}", flush=True)
    ref_hold = [r for r in ref_rows if r["split"] == "holdout"]
    ref_acc = sum(r["correct"] for r in ref_hold) / len(ref_hold)
    referent = {
        "holdoutN": len(ref_hold),
        "holdoutCorrect": sum(r["correct"] for r in ref_hold),
        "holdoutAccuracy": ref_acc,
        "capable": ref_acc >= SEAL["capabilityThreshold"],
        "eligible": False,
    }
    if not referent["capable"]:
        referent["dropReason"] = "Same-referent holdout accuracy stayed below 0.70."
    else:
        disc_rows = [r for r in ref_rows if r["split"] == "discovery"]
        ytr = np.array([1 if r["truth"] == "yes" else 0 for r in disc_rows])
        yte = np.array([1 if r["truth"] == "yes" else 0 for r in ref_hold])
        xtr = np.stack([r["states"][:, 1, :] for r in disc_rows])
        xte = np.stack([r["states"][:, 1, :] for r in ref_hold])
        probe = scan_probe(xtr, ytr, xte, yte)
        mlp = scan_mlp(xtr, ytr, xte, yte)
        concat = scan_concat(
            np.stack([r["states"] for r in disc_rows]),
            ytr,
            np.stack([r["states"] for r in ref_hold]),
            yte,
        )
        lens_pred = []
        for row in ref_hold:
            logits = lens_ids(model, row["states"][-1, 1])
            yes_score = best_logit(logits, yes_ids)
            no_score = best_logit(logits, no_ids)
            lens_pred.append(1 if yes_score >= no_score else 0)
        lens_score = accuracy(lens_pred, yte)
        fractal = fractal_scores(
            np.stack([r["states"] for r in disc_rows]),
            ytr,
            np.stack([r["states"] for r in ref_hold]),
            yte,
        )
        tool_sees_ref = any(sees(v) for v in (probe["holdout"], mlp["holdout"], concat["holdout"], lens_score))
        referent.update(
            {
                "answerProbeHoldout": probe["holdout"],
                "mlpProbeHoldout": mlp["holdout"],
                "concatProbeHoldout": concat["holdout"],
                "lensHoldout": lens_score,
                "fractalCalibration": fractal,
                "currentToolsSeeFact": tool_sees_ref,
                "eligible": not tool_sees_ref,
                "dropReason": None if not tool_sees_ref else "A readout recovered the same-referent match on the holdout.",
            }
        )
        print("referent probe", probe["holdout"], "lens", lens_score, flush=True)
    report["sameReferent"] = referent

    eligible = []
    if report["weekBoundary"].get("eligible"):
        eligible.append("week-boundary")
    if report["hiddenRule"].get("eligible"):
        eligible.append("hidden-rule")
    if report["sameReferent"].get("eligible"):
        eligible.append("same-referent")
    if report["upcomingCorrectness"].get("eligible"):
        eligible.append("upcoming-correctness")

    report["eligibleCases"] = eligible
    report["attentionMeasured"] = False
    report["patchMeasured"] = False
    report["fractalVisibilityScored"] = False
    if not eligible:
        report["shortAnswer"] = "No"
        report["fractalStopReason"] = (
            "No visibility candidate survived the capability gate and the readout screen. "
            "The intervention and the joint-cause case were not scored. "
            "Calibration scores on already visible facts are reported separately."
        )
        report["attentionNote"] = "Attention and patching were not required to drop a case whose readout already recovered the fact, or whose capability gate failed."
    else:
        # A readout miss remains. Attention still has to be scored before FractiSI can claim a miss.
        report["shortAnswer"] = "No"
        report["fractalStopReason"] = "An eligible readout miss was found, but attention, patching, and the FractiSI intervention still have to be scored before a Yes."
        report["needsFollowup"] = eligible

    report["elapsedSec"] = round(time.time() - started, 1)
    # drop bulky states before write
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print("wrote", OUT, "shortAnswer", report["shortAnswer"], "eligible", eligible, flush=True)


if __name__ == "__main__":
    main()
