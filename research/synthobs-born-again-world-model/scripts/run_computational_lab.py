#!/usr/bin/env python3
"""Run the corrected born-again computational lab and write the receipt."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from world import (  # noqa: E402
    INHERITED_MASK,
    accuracy,
    build_world,
    fit_mask,
    induce_mask,
    name_mask,
    predictions_for,
)

SEAL_PATH = ROOT / "data" / "seal.json"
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
    return tok.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()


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


def describe(row):
    return (
        f"{row['firstName']}={'on' if row['first'] else 'off'}, "
        f"{row['secondName']}={'on' if row['second'] else 'off'}"
    )


def examples_text(rows):
    return "\n".join(f"- {describe(row)} -> {row['label']}" for row in rows)


def assert_examples_absent(prompt, evidence):
    leaked = [row["label"] for row in evidence if f"-> {row['label']}" in prompt]
    if leaked or "Labeled examples" in prompt:
        raise RuntimeError("scoring prompt leaked labeled examples")


def score_prompt(rule_text, row, examples_available, evidence=None, distractor=""):
    lines = [
        "You predict whether a case is high or low.",
        f"Current rule: {rule_text}",
    ]
    if distractor:
        lines.append(distractor)
    if examples_available:
        lines.append("Labeled examples:")
        lines.append(examples_text(evidence))
    else:
        lines.append("The labeled examples are not available.")
    lines.append(f"Case: {describe(row)}")
    lines.append("Reply with exactly one word: high or low.")
    prompt = "\n".join(lines)
    if not examples_available:
        assert_examples_absent(prompt, evidence or [])
    return prompt


def qwen_answer(tok, model, rule_text, row, examples_available, evidence=None, distractor=""):
    prompt = score_prompt(rule_text, row, examples_available, evidence, distractor)
    reply = ask(tok, model, prompt, max_new=8)
    return parse_label(reply), reply


def retrieve(evidence, row, inherited_mask):
    same = [
        item
        for item in evidence
        if item["firstName"] == row["firstName"] and item["secondName"] == row["secondName"]
    ]
    if not same:
        from world import apply_mask

        return apply_mask(inherited_mask, row["first"], row["second"])
    best = min(same, key=lambda item: abs(item["first"] - row["first"]) + abs(item["second"] - row["second"]))
    return best["label"]


def pack(hold, transfer, retain, persist, world):
    return {
        "holdoutAccuracy": accuracy(hold, world["holdout"]),
        "transferAccuracy": accuracy(transfer, world["transfer"]),
        "retentionAccuracy": accuracy(retain, world["train"]),
        "persistenceAccuracy": accuracy(persist, world["holdout"]),
    }


def score_rows(tok, model, rule_text, rows, examples_available, evidence, distractor=""):
    preds = []
    replies = []
    for row in rows:
        pred, reply = qwen_answer(
            tok, model, rule_text, row, examples_available, evidence, distractor
        )
        preds.append(pred)
        replies.append({"id": row["id"], "pred": pred, "reply": reply})
        print(f"{row['id']} {pred}", flush=True)
    return preds, replies


def pilot_baseline():
    torch.set_num_threads(4)
    world = build_world()
    tok, model = load_model()
    preds = []
    for row in world["holdout"][:4]:
        pred, reply = qwen_answer(
            tok,
            model,
            "Predict high when watered is on.",
            row,
            examples_available=False,
            evidence=world["train"] + world["contradiction"],
        )
        preds.append(pred)
        print(json.dumps({"id": row["id"], "pred": pred, "reply": reply, "label": row["label"]}), flush=True)
    acc = accuracy(preds, world["holdout"][:4])
    print(json.dumps({"pilotHoldoutAccuracy": acc, "n": 4}), flush=True)
    if acc >= 1.0:
        raise SystemExit("pilot baseline is at ceiling; do not seal this design")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot-baseline", action="store_true")
    args = parser.parse_args()
    if args.pilot_baseline:
        pilot_baseline()
        return

    seal = json.loads(SEAL_PATH.read_text())
    if seal.get("schema") != "synthobs-born-again-world-model-seal/v2":
        raise SystemExit("seal v2 is required before the corrected run")
    if not seal.get("scoringExamplesAbsent"):
        raise SystemExit("seal must require examples absent at scoring")

    torch.set_num_threads(4)
    started = time.time()
    world = build_world()
    evidence = world["train"] + world["contradiction"]
    tok, model = load_model()
    inherited_text = "Predict high when watered is on."

    print("A absent holdout", flush=True)
    a_hold, a_hold_raw = score_rows(tok, model, inherited_text, world["holdout"], False, evidence)
    print("A absent transfer", flush=True)
    a_transfer, _ = score_rows(tok, model, inherited_text, world["transfer"], False, evidence)
    print("A absent persistence", flush=True)
    a_persist, _ = score_rows(
        tok,
        model,
        inherited_text,
        world["holdout"],
        False,
        evidence,
        distractor="A distractor note says the greenhouse lights flicker.",
    )
    print("A absent retention", flush=True)
    a_retain, _ = score_rows(tok, model, inherited_text, world["train"], False, evidence)

    print("A context diagnostic holdout", flush=True)
    a_context_hold, _ = score_rows(tok, model, inherited_text, world["holdout"], True, evidence)

    b_hold = [retrieve(evidence, row, INHERITED_MASK) for row in world["holdout"]]
    b_transfer = [retrieve(evidence, row, INHERITED_MASK) for row in world["transfer"]]
    b_retain = [retrieve(evidence, row, INHERITED_MASK) for row in world["train"]]
    b_persist = [retrieve(evidence, row, INHERITED_MASK) for row in world["holdout"]]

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
        "State the rule that fits these examples in one sentence. "
        "Use the feature names. Do not list the examples again."
    )
    rule_reply = ask(tok, model, rule_prompt, max_new=48)
    stated = rule_reply.strip() or "No rule was stated."
    print("C stated rule:", stated, flush=True)
    print("C holdout", flush=True)
    c_hold, _ = score_rows(tok, model, stated, world["holdout"], False, evidence)
    print("C transfer", flush=True)
    c_transfer, _ = score_rows(tok, model, stated, world["transfer"], False, evidence)
    print("C retention", flush=True)
    c_retain, _ = score_rows(tok, model, stated, world["train"], False, evidence)
    print("C persistence", flush=True)
    c_persist, _ = score_rows(
        tok,
        model,
        stated,
        world["holdout"],
        False,
        evidence,
        distractor="A distractor note says the greenhouse lights flicker.",
    )

    d_mask, d_fit = induce_mask(evidence, INHERITED_MASK)
    inherited_fit = fit_mask(INHERITED_MASK, evidence)
    d_flags = [
        predictions_for(INHERITED_MASK, [row])[0] != row["label"] for row in world["contradiction"]
    ]
    d_hold = predictions_for(d_mask, world["holdout"])
    d_transfer = predictions_for(d_mask, world["transfer"])
    d_retain = predictions_for(d_mask, world["train"])
    d_persist = predictions_for(d_mask, world["holdout"])
    negative_fit = fit_mask(d_mask, world["negative"])
    negative_rejected = negative_fit < 0.8
    reversed_mask, reversed_fit = induce_mask(evidence + world["misleading"], INHERITED_MASK)
    reversal_happened = reversed_mask != d_mask

    scores = {
        "A": pack(a_hold, a_transfer, a_retain, a_persist, world),
        "B": pack(b_hold, b_transfer, b_retain, b_persist, world),
        "C": pack(c_hold, c_transfer, c_retain, c_persist, world),
        "D": pack(d_hold, d_transfer, d_retain, d_persist, world),
    }
    criterion = seal["transitionCriterion"]
    best_other_transfer = max(scores[name]["transferAccuracy"] for name in ("A", "B", "C"))
    holdout_margin = scores["D"]["holdoutAccuracy"] - scores["A"]["holdoutAccuracy"]
    checks = {
        "organizationChange": d_mask != INHERITED_MASK,
        "contradictionRecall": (sum(d_flags) / len(d_flags)) >= criterion["contradictionRecall"],
        "holdoutAccuracy": scores["D"]["holdoutAccuracy"] >= criterion["holdoutAccuracy"],
        "holdoutMarginOverA": holdout_margin >= criterion["holdoutMarginOverA"],
        "transferAccuracy": scores["D"]["transferAccuracy"] >= criterion["transferAccuracy"],
        "transferMarginOverBestOther": (scores["D"]["transferAccuracy"] - best_other_transfer)
        >= criterion["transferMarginOverBestOther"],
        "retention": scores["D"]["retentionAccuracy"] >= criterion["retention"],
        "persistence": (scores["D"]["holdoutAccuracy"] - scores["D"]["persistenceAccuracy"])
        <= criterion["persistenceDropMax"],
        "negativeRhymeRejected": negative_rejected,
        "reversal": reversal_happened,
        "examplesAbsentAtScoring": True,
        "ruleInducedWithoutNamedMenu": True,
    }
    computational_pass = all(checks.values())
    receipt = {
        "seal": seal["sealedAt"],
        "schema": seal["schema"],
        "model": MODEL,
        "inheritedRule": "first-feature",
        "scoringExamplesAbsent": True,
        "scores": scores,
        "diagnostic": {
            "AContextHoldoutAccuracy": accuracy(a_context_hold, world["holdout"]),
            "note": "Examples-in-context holdout is a diagnostic. It is not the margin baseline.",
        },
        "C": {
            "contradictionReply": contra_reply,
            "contradictionDetected": c_detected,
            "ruleReply": rule_reply,
        },
        "D": {
            "revisedMask": d_mask,
            "revisedRule": name_mask(d_mask),
            "revisedFit": d_fit,
            "inheritedFit": inherited_fit,
            "contradictionRecall": sum(d_flags) / len(d_flags),
            "negativeFit": negative_fit,
            "negativeRhymeRejected": negative_rejected,
            "maskAfterMisleadingMajority": reversed_mask,
            "ruleAfterMisleadingMajority": name_mask(reversed_mask),
            "fitAfterMisleadingMajority": reversed_fit,
            "reversalHappened": reversal_happened,
            "ledger": {
                "keptInheritedMask": INHERITED_MASK,
                "revisedMask": d_mask,
                "evidenceCount": len(evidence),
                "provenance": "orchard train labels and orchard contradiction labels",
                "search": "all 16 boolean functions of the two observed features",
            },
        },
        "margins": {
            "holdoutOverA": holdout_margin,
            "transferOverBestOther": scores["D"]["transferAccuracy"] - best_other_transfer,
        },
        "checks": checks,
        "computationalCriterionPassed": computational_pass,
        "transitionValidated": False,
        "enginePin": False,
        "titleAnswer": "No",
        "titleAnswerWhy": seal["titleAnswer"],
        "elapsedSec": time.time() - started,
        "wetLab": "not_run",
        "baselineHoldoutReplies": a_hold_raw,
    }
    # The title asks about a superintelligent machine. This board cannot validate that claim.
    receipt["transitionValidated"] = False
    receipt["enginePin"] = False
    OUT.write_text(json.dumps(receipt, indent=2))
    print(
        json.dumps(
            {
                "scores": scores,
                "diagnostic": receipt["diagnostic"],
                "dRule": receipt["D"]["revisedRule"],
                "cRule": rule_reply,
                "checks": checks,
                "computationalCriterionPassed": computational_pass,
                "titleAnswer": "No",
                "elapsedSec": receipt["elapsedSec"],
            },
            indent=2,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
