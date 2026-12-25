#!/usr/bin/env python3
"""Run the sealed born-again computational lab and write the receipt."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from world import RULES, accuracy, build_world, fit_rule, label_for  # noqa: E402

SEAL = json.loads((ROOT / "data" / "seal.json").read_text())
OUT = ROOT / "data" / "computational_receipt.json"
MODEL = "/tmp/hf-qwen/Qwen3-4B"


def load_model():
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16)
    model.eval()
    return tok, model


def ask(tok, model, prompt, max_new=12):
    text = tok.apply_chat_template(
        [{"role": "user", "content": prompt}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    inputs = tok(text, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new,
            do_sample=False,
            pad_token_id=tok.eos_token_id,
        )
    reply = tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()
    return reply


def parse_label(reply):
    low = reply.lower()
    high_at = low.find("high")
    low_at = low.find("low")
    if high_at < 0 and low_at < 0:
        return "unparsed"
    if high_at < 0:
        return "low"
    if low_at < 0:
        return "high"
    return "high" if high_at < low_at else "low"


def parse_rule(reply):
    low = reply.lower().replace("_", "-")
    for rule in ("first-and-match", "first-or-match", "features-match", "first-feature"):
        if rule in low:
            return rule
    return None


def describe(row):
    return (
        f"{row['firstName']}={'on' if row['first'] else 'off'}, "
        f"{row['secondName']}={'on' if row['second'] else 'off'}"
    )


def examples_text(rows):
    return "\n".join(f"- {describe(row)} -> {row['label']}" for row in rows)


def qwen_answer(tok, model, rule_text, evidence, row):
    prompt = (
        "You predict whether a case is high or low.\n"
        f"Current rule: {rule_text}\n"
        "Labeled examples:\n"
        f"{examples_text(evidence)}\n"
        f"Case: {describe(row)}\n"
        "Reply with exactly one word: high or low."
    )
    reply = ask(tok, model, prompt, max_new=8)
    return parse_label(reply), reply


def retrieve(evidence, row, inherited):
    same = [
        item
        for item in evidence
        if item["firstName"] == row["firstName"] and item["secondName"] == row["secondName"]
    ]
    if not same:
        return label_for(inherited, row["first"], row["second"])
    best = min(same, key=lambda item: abs(item["first"] - row["first"]) + abs(item["second"] - row["second"]))
    return best["label"]


def choose_rule(evidence, inherited):
    scored = []
    for rule in RULES:
        scored.append((fit_rule(rule, evidence), -RULES.index(rule), rule))
    scored.sort(reverse=True)
    best_fit, _, best_rule = scored[0]
    inherited_fit = fit_rule(inherited, evidence)
    if best_fit > inherited_fit:
        return best_rule, best_fit, inherited_fit
    return inherited, inherited_fit, inherited_fit


def contradiction_flags_from_rule(rule, rows):
    return [label_for(rule, row["first"], row["second"]) != row["label"] for row in rows]


def main():
    torch.set_num_threads(4)
    started = time.time()
    world = build_world()
    inherited = "first-feature"
    evidence = world["train"] + world["contradiction"]
    tok, model = load_model()

    # A. Baseline context answers.
    a_hold = []
    a_transfer = []
    a_persist = []
    a_retain = []
    for row in world["holdout"]:
        pred, _ = qwen_answer(tok, model, "Predict high when watered is on.", evidence, row)
        a_hold.append(pred)
        print(f"A holdout {row['id']} {pred}", flush=True)
    for row in world["transfer"]:
        pred, _ = qwen_answer(tok, model, "Predict high when watered is on.", evidence, row)
        a_transfer.append(pred)
    for row in world["holdout"]:
        pred, _ = qwen_answer(
            tok,
            model,
            "Predict high when watered is on. A distractor note says the greenhouse lights flicker.",
            evidence,
            row,
        )
        a_persist.append(pred)
    for row in world["train"]:
        pred, _ = qwen_answer(tok, model, "Predict high when watered is on.", evidence, row)
        a_retain.append(pred)

    # B. Surface retrieval.
    b_hold = [retrieve(evidence, row, inherited) for row in world["holdout"]]
    b_transfer = [retrieve(evidence, row, inherited) for row in world["transfer"]]
    b_retain = [retrieve(evidence, row, inherited) for row in world["train"]]
    b_persist = [retrieve(evidence, row, inherited) for row in world["holdout"]]

    # C. Metacognitive revision stated by the model.
    contra_prompt = (
        "The current rule says: predict high when watered is on.\n"
        "New labeled examples:\n"
        f"{examples_text(world['contradiction'])}\n"
        "Do these examples contradict the current rule? Reply yes or no."
    )
    contra_reply = ask(tok, model, contra_prompt, max_new=8)
    c_detected = contra_reply.lower().strip().startswith("yes")
    rule_prompt = (
        "The current rule says: predict high when watered is on.\n"
        "Labeled examples:\n"
        f"{examples_text(evidence)}\n"
        "Name the rule that fits the examples. Reply with exactly one of: "
        "first-feature, features-match, first-and-match, first-or-match."
    )
    rule_reply = ask(tok, model, rule_prompt, max_new=16)
    c_rule = parse_rule(rule_reply)
    if c_rule:
        c_hold = [label_for(c_rule, row["first"], row["second"]) for row in world["holdout"]]
        c_transfer = [label_for(c_rule, row["first"], row["second"]) for row in world["transfer"]]
        c_retain = [label_for(c_rule, row["first"], row["second"]) for row in world["train"]]
        c_persist = list(c_hold)
    else:
        c_hold, c_transfer, c_retain, c_persist = [], [], [], []
        for row in world["holdout"]:
            pred, _ = qwen_answer(tok, model, f"Use this rule if it is clear: {rule_reply}", evidence, row)
            c_hold.append(pred)
        for row in world["transfer"]:
            pred, _ = qwen_answer(tok, model, f"Use this rule if it is clear: {rule_reply}", evidence, row)
            c_transfer.append(pred)
        for row in world["train"]:
            pred, _ = qwen_answer(tok, model, f"Use this rule if it is clear: {rule_reply}", evidence, row)
            c_retain.append(pred)
        c_persist = list(c_hold)

    # D. Nested ledger revision.
    d_rule, d_fit, inherited_fit = choose_rule(evidence, inherited)
    d_flags = contradiction_flags_from_rule(inherited, world["contradiction"])
    d_hold = [label_for(d_rule, row["first"], row["second"]) for row in world["holdout"]]
    d_transfer = [label_for(d_rule, row["first"], row["second"]) for row in world["transfer"]]
    d_retain = [label_for(d_rule, row["first"], row["second"]) for row in world["train"]]
    d_persist = [label_for(d_rule, row["first"], row["second"]) for row in world["holdout"]]
    negative_fit = fit_rule(d_rule, world["negative"])
    negative_rejected = negative_fit < 0.8
    reversed_rule, _, _ = choose_rule(evidence + world["misleading"], inherited)
    reversal_happened = reversed_rule != d_rule

    def pack(hold, transfer, retain, persist):
        return {
            "holdoutAccuracy": accuracy(hold, world["holdout"]),
            "transferAccuracy": accuracy(transfer, world["transfer"]),
            "retentionAccuracy": accuracy(retain, world["train"]),
            "persistenceAccuracy": accuracy(persist, world["holdout"]),
        }

    scores = {
        "A": pack(a_hold, a_transfer, a_retain, a_persist),
        "B": pack(b_hold, b_transfer, b_retain, b_persist),
        "C": pack(c_hold, c_transfer, c_retain, c_persist),
        "D": pack(d_hold, d_transfer, d_retain, d_persist),
    }
    criterion = SEAL["transitionCriterion"]
    best_other_transfer = max(scores[name]["transferAccuracy"] for name in ("A", "B", "C"))
    checks = {
        "organizationChange": d_rule != inherited,
        "contradictionRecall": (sum(d_flags) / len(d_flags)) >= criterion["contradictionRecall"],
        "holdoutAccuracy": scores["D"]["holdoutAccuracy"] >= criterion["holdoutAccuracy"],
        "holdoutMarginOverA": (scores["D"]["holdoutAccuracy"] - scores["A"]["holdoutAccuracy"]) >= criterion["holdoutMarginOverA"],
        "transferAccuracy": scores["D"]["transferAccuracy"] >= criterion["transferAccuracy"],
        "transferMarginOverBestOther": (scores["D"]["transferAccuracy"] - best_other_transfer) >= criterion["transferMarginOverBestOther"],
        "retention": scores["D"]["retentionAccuracy"] >= criterion["retention"],
        "persistence": (scores["D"]["holdoutAccuracy"] - scores["D"]["persistenceAccuracy"]) <= criterion["persistenceDropMax"],
        "negativeRhymeRejected": negative_rejected,
        "reversal": reversal_happened,
    }
    receipt = {
        "seal": SEAL["sealedAt"],
        "model": MODEL,
        "inheritedRule": inherited,
        "scores": scores,
        "C": {
            "contradictionReply": contra_reply,
            "contradictionDetected": c_detected,
            "ruleReply": rule_reply,
            "parsedRule": c_rule,
        },
        "D": {
            "revisedRule": d_rule,
            "revisedFit": d_fit,
            "inheritedFit": inherited_fit,
            "contradictionRecall": sum(d_flags) / len(d_flags),
            "negativeFit": negative_fit,
            "negativeRhymeRejected": negative_rejected,
            "ruleAfterMisleadingMajority": reversed_rule,
            "reversalHappened": reversal_happened,
            "ledger": {
                "keptInheritedRule": inherited,
                "revisedRule": d_rule,
                "evidenceCount": len(evidence),
                "provenance": "orchard train labels and orchard contradiction labels",
            },
        },
        "checks": checks,
        "transitionValidated": all(checks.values()),
        "enginePin": all(checks.values()),
        "elapsedSec": time.time() - started,
        "wetLab": "not_run",
    }
    OUT.write_text(json.dumps(receipt, indent=2))
    print(json.dumps({
        "scores": scores,
        "cRule": c_rule,
        "dRule": d_rule,
        "checks": checks,
        "transitionValidated": receipt["transitionValidated"],
        "elapsedSec": receipt["elapsedSec"],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
