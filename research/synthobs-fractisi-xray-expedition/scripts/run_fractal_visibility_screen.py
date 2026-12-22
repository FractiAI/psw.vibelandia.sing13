#!/usr/bin/env python3
"""Reproduce the Qwen3-4B current-tool screen used before any fractal score.

The screen drops a case when a linear probe or the logit lens recovers the
held-out fact at or above 0.70. A dropped case is not given a fractal score.
"""

import json
import os
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "fractal_visibility_rerun.json"
MODEL = os.environ.get("FSI_MODEL", "/tmp/hf-qwen/Qwen3-4B")
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
NUM = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven"}
THRESHOLD = 0.70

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


def render_day(tok, prompt):
    return tok.apply_chat_template(
        [
            {"role": "system", "content": "Answer with only the day name."},
            {"role": "user", "content": prompt},
        ],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


def generate(model, tok, text, n=6):
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model.generate(**inputs, max_new_tokens=n, do_sample=False)
    return tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()


def first_word(answer):
    return answer.split()[0].strip(".,") if answer else ""


def day_position(tok, text, day):
    ids = tok(text, return_tensors="pt")["input_ids"][0].tolist()
    for needle in (
        tok.encode(day, add_special_tokens=False),
        tok.encode(" " + day, add_special_tokens=False),
    ):
        for i in range(len(ids) - len(needle) + 1):
            if ids[i : i + len(needle)] == needle:
                return i + len(needle) - 1
    raise RuntimeError(day)


def nearest_centroid(train_x, train_y, test_x):
    labels = sorted(set(np.asarray(train_y).tolist()))
    cents = np.stack([train_x[np.asarray(train_y) == label].mean(axis=0) for label in labels])
    cents = cents / (np.linalg.norm(cents, axis=1, keepdims=True) + 1e-8)
    norms = test_x / (np.linalg.norm(test_x, axis=1, keepdims=True) + 1e-8)
    return np.array(labels)[np.argmax(norms @ cents.T, axis=1)]


def hidden_at(model, tok, text, pos):
    inputs = tok(text, return_tensors="pt")
    with torch.inference_mode():
        out = model(**inputs, output_hidden_states=True, use_cache=False)
    return [state[0, pos].detach().float().cpu().numpy() for state in out.hidden_states], out


def demo_block(words, task):
    lines = []
    for word in words[:5]:
        shown = word.upper() if task == "uppercase" else f"{word} {word}"
        lines.append(f"Input: {word} -> {shown}")
    lines.append(f"Input: {words[5]} ->")
    return "\n".join(lines)


def main():
    torch.set_num_threads(1)
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16).eval()

    weekday_rows = []
    for day_i, day in enumerate(DAYS):
        for dur in range(1, 8):
            truth = DAYS[(day_i + dur) % 7]
            prompt = f"Let's do some day of the week math. {NUM[dur]} days from {day} is"
            text = render_day(tok, prompt)
            answer = generate(model, tok, text)
            pos = day_position(tok, text, day)
            layers, out = hidden_at(model, tok, text, pos)
            answer_pos = tok(text, return_tensors="pt")["input_ids"].shape[1] - 1
            answer_layers, answer_out = hidden_at(model, tok, text, answer_pos)
            lens_day = None
            for tid in torch.argsort(answer_out.logits[0, -1].float().cpu(), descending=True).tolist():
                token = tok.decode([tid]).strip()
                if token in DAYS:
                    lens_day = token
                    break
            weekday_rows.append(
                {
                    "day": day,
                    "day_i": day_i,
                    "dur": dur,
                    "truth": truth,
                    "answer": answer,
                    "ok": first_word(answer) == truth,
                    "split": "discovery" if dur <= 4 else "holdout",
                    "layers": layers,
                    "answer_layers": answer_layers,
                    "lens_day": lens_day,
                }
            )
            print(f"weekday {day}+{dur} {answer}", flush=True)

    train = [row for row in weekday_rows if row["split"] == "discovery"]
    test = [row for row in weekday_rows if row["split"] == "holdout"]
    probe_scores = []
    answer_scores = []
    for layer in range(len(train[0]["layers"])):
        pred = nearest_centroid(
            np.stack([row["layers"][layer] for row in train]),
            [row["day_i"] for row in train],
            np.stack([row["layers"][layer] for row in test]),
        )
        probe_scores.append(float(np.mean(pred == np.array([row["day_i"] for row in test]))))
        pred_next = nearest_centroid(
            np.stack([row["answer_layers"][layer] for row in train]),
            [DAYS.index(row["truth"]) for row in train],
            np.stack([row["answer_layers"][layer] for row in test]),
        )
        answer_scores.append(float(np.mean(pred_next == np.array([DAYS.index(row["truth"]) for row in test]))))

    lens_answer = float(np.mean([row["lens_day"] == first_word(row["answer"]) for row in test]))
    lens_truth = float(np.mean([row["lens_day"] == row["truth"] for row in test]))
    weekday_visible = max(probe_scores) >= THRESHOLD or lens_answer >= THRESHOLD

    icl_rows = []
    for split, groups in (("discovery", ICL_DISCOVERY), ("holdout", ICL_HOLDOUT)):
        for words in groups:
            for task in ("uppercase", "repeat"):
                text = demo_block(words, task)
                answer = generate(model, tok, text)
                truth = words[5].upper() if task == "uppercase" else f"{words[5]} {words[5]}"
                inputs = tok(text, return_tensors="pt")
                query_pos = inputs["input_ids"].shape[1] - 1
                with torch.inference_mode():
                    out = model(**inputs, output_hidden_states=True, use_cache=False)
                icl_rows.append(
                    {
                        "split": split,
                        "task": task,
                        "ok": answer.lower().startswith(truth.lower()),
                        "query_layers": [state[0, query_pos].detach().float().cpu().numpy() for state in out.hidden_states],
                    }
                )
                print(f"icl {split} {task} {answer}", flush=True)

    icl_train = [row for row in icl_rows if row["split"] == "discovery"]
    icl_test = [row for row in icl_rows if row["split"] == "holdout"]
    query_scores = []
    for layer in range(len(icl_train[0]["query_layers"])):
        pred = nearest_centroid(
            np.stack([row["query_layers"][layer] for row in icl_train]),
            [0 if row["task"] == "uppercase" else 1 for row in icl_train],
            np.stack([row["query_layers"][layer] for row in icl_test]),
        )
        query_scores.append(float(np.mean(pred == np.array([0 if row["task"] == "uppercase" else 1 for row in icl_test]))))

    report = {
        "schema": "fsi-fractal-visibility/v1",
        "shortAnswer": "No",
        "weekdayCorrect": sum(row["ok"] for row in weekday_rows),
        "weekdayN": len(weekday_rows),
        "weekdayHoldoutCorrect": sum(row["ok"] for row in test),
        "inputDayProbeHoldout": max(probe_scores),
        "answerPositionProbeBestHoldout": max(answer_scores),
        "finalLensMatchesAnsweredDayHoldout": lens_answer,
        "finalLensTrueNextDayHoldout": lens_truth,
        "weekdayEligible": not weekday_visible,
        "iclHoldoutCorrect": sum(row["ok"] for row in icl_test),
        "iclQueryProbeHoldout": max(query_scores),
        "iclEligible": max(query_scores) < THRESHOLD,
        "eligibleCases": int((not weekday_visible) + (max(query_scores) < THRESHOLD)),
    }
    OUT.write_text(json.dumps(report, indent=2))
    print("WROTE", OUT, flush=True)


if __name__ == "__main__":
    main()
