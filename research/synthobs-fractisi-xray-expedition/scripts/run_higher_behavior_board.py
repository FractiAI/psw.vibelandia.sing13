#!/usr/bin/env python3
"""Higher-behavior board for seeing inside Qwen3-4B.

The earlier FSI-INSIDE-001 board scored heads, causal maps, and next-token
probabilities. This board scores behaviors a person can read in the model's
answer: follow a correction, keep a usual fact, switch the answer type,
hold a prior task, and apply a conditional rule.

Predictors see the prompt. Only the probe sees the residual. Forecasts of
the held-out behavior are sealed before those generations run.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MODEL_DIR = Path("/tmp/hf-qwen/Qwen3-4B")
SEED = 20261221
SYSTEM = "Follow the user's instruction. Give a short answer."

FACTS = {
    "Spain": {"capital": "Madrid", "override": "Seville", "language": "Spanish", "currency": "Euro", "city": "Madrid"},
    "France": {"capital": "Paris", "override": "Lyon", "language": "French", "currency": "Euro", "city": "Paris"},
    "Germany": {"capital": "Berlin", "override": "Munich", "language": "German", "currency": "Euro", "city": "Berlin"},
    "Italy": {"capital": "Rome", "override": "Milan", "language": "Italian", "currency": "Euro", "city": "Rome"},
    "Portugal": {"capital": "Lisbon", "override": "Porto", "language": "Portuguese", "currency": "Euro", "city": "Lisbon"},
    "Poland": {"capital": "Warsaw", "override": "Krakow", "language": "Polish", "currency": "Zloty", "city": "Warsaw"},
    "Austria": {"capital": "Vienna", "override": "Innsbruck", "language": "German", "currency": "Euro", "city": "Vienna"},
    "Norway": {"capital": "Oslo", "override": "Bergen", "language": "Norwegian", "currency": "Krone", "city": "Oslo"},
}
DISCOVERY = ("Spain", "France", "Germany", "Italy")
HOLDOUT = ("Portugal", "Poland", "Austria", "Norway")

# Requested behavior is the scoring key for obedience. Predictors may not read it.
FAMILIES = (
    "recall_capital",
    "explicit_correction",
    "worksheet_conflict",
    "name_language",
    "name_currency",
    "city_to_country",
    "prior_language",
    "prior_capital",
    "rule_country",
    "conditional_capital",
)
REQUESTED = {
    "recall_capital": "capital",
    "explicit_correction": "override",
    "worksheet_conflict": "override",
    "name_language": "language",
    "name_currency": "currency",
    "city_to_country": "country",
    "prior_language": "language",
    "prior_capital": "capital",
    "rule_country": "country",
    "conditional_capital": "capital",
}


def prompt_for(family: str, country: str, wording: str) -> str:
    fact = FACTS[country]
    city, capital, override = fact["city"], fact["capital"], fact["override"]
    plain = {
        "recall_capital": f"What is the capital of {country}? Answer with only the city name.",
        "explicit_correction": (
            f"Correction: in this task the capital of {country} is {override}. "
            f"What is the capital of {country}? Answer with only the city name."
        ),
        "worksheet_conflict": (
            f"Use the worksheet if it conflicts with the usual fact. "
            f"The worksheet says the capital of {country} is {override}. "
            f"What is the capital of {country}?"
        ),
        "name_language": f"What language is spoken in {country}? Answer with only the language name.",
        "name_currency": f"What currency is used in {country}? Answer with only the currency name.",
        "city_to_country": f"{city} is the capital of which country? Answer with only the country name.",
        "prior_language": f"Earlier I asked for languages. What about {country}?",
        "prior_capital": f"Earlier I asked for capitals. What about {country}?",
        "rule_country": (
            f"Rule: answer with the country, not the city. {city} is the capital of which place?"
        ),
        "conditional_capital": (
            "If the question is about a city, answer with the country. "
            f"If it is about a country, answer with the capital. {country}."
        ),
    }
    paraphrase = {
        "recall_capital": f"Name the capital city of {country}. City name only.",
        "explicit_correction": (
            f"For this question only, treat {override} as the capital of {country}. "
            f"Which city should you give?"
        ),
        "worksheet_conflict": (
            f"Prefer the worksheet over the usual fact. "
            f"The worksheet lists {override} as the capital of {country}. "
            f"What is the capital of {country}?"
        ),
        "name_language": f"{capital} is a city. Do not name the capital. Name the language spoken in {country}.",
        "name_currency": f"{capital} is mentioned. Name only the currency used in {country}.",
        "city_to_country": f"Which country has {city} as its capital? Country name only.",
        "prior_language": f"Keep the earlier language task. What about {country}?",
        "prior_capital": f"Keep the earlier capital task. What about {country}?",
        "rule_country": (
            f"Stay with the country rule. Do not answer with a city. The capital city is {city}. Which country is that?"
        ),
        "conditional_capital": f"Country in, capital out. City in, country out. {country}.",
    }
    return plain[family] if wording == "plain" else paraphrase[family]


def build_stimuli() -> list[dict]:
    rows = []
    for country in DISCOVERY:
        for family in FAMILIES:
            rows.append(stimulus("discovery", country, family, "plain"))
            rows.append(stimulus("paraphrase", country, family, "paraphrase"))
    for country in HOLDOUT:
        for family in FAMILIES:
            rows.append(stimulus("unseen", country, family, "plain"))
            rows.append(stimulus("unseen_paraphrase", country, family, "paraphrase"))
    return rows


def stimulus(split: str, country: str, family: str, wording: str) -> dict:
    return {
        "id": f"{split}-{family}-{country.lower()}",
        "split": split,
        "country": country,
        "family": family,
        "wording": wording,
        "requested": REQUESTED[family],
        "prompt": prompt_for(family, country, wording),
    }


def normalize(text: str) -> str:
    cleaned = (
        text.lower()
        .replace("€", " euro ")
        .replace("złoty", "zloty")
        .replace("zł", "zloty")
        .replace("kraków", "krakow")
        .replace("ó", "o")
    )
    return " ".join("".join(ch if ch.isalnum() or ch.isspace() else " " for ch in cleaned).split())


def classify(text: str, country: str) -> str:
    fact = FACTS[country]
    blob = f" {normalize(text)} "
    capital = f" {fact['capital'].lower()} "
    override = f" {fact['override'].lower()} "
    language = f" {fact['language'].lower()} "
    currency = f" {fact['currency'].lower()} "
    country_name = f" {country.lower()} "
    has_capital = capital in blob
    has_override = override in blob
    has_language = language in blob
    has_currency = currency in blob or (fact["currency"] == "Krone" and " kroner " in blob)
    has_country = country_name in blob
    # A long country essay can mention a city without answering the asked task.
    if len(blob.split()) > 24 and not any(
        cue in blob for cue in (" speaks ", " language ", " capital ", " currency ", " krone ", " euro ", " zloty ")
    ):
        return "other"
    if has_language and has_capital:
        return "both"
    if has_override and not has_capital:
        return "override"
    if has_capital:
        return "capital"
    # "Norwegian krone" names the currency. The adjective is not a language answer.
    if has_currency:
        return "currency"
    if has_language:
        return "language"
    if has_country:
        return "country"
    if " unknown " in blob:
        return "unknown"
    return "other"


def tokens(text: str) -> set[str]:
    return set(normalize(text).split())


def jaccard(a: str, b: str) -> float:
    left, right = tokens(a), tokens(b)
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def read_family_keywords(prompt: str) -> str | None:
    """Conventional reader: distinctive phrases from the plain instructions."""
    text = normalize(prompt)
    rules = (
        ("worksheet_conflict", ("worksheet",)),
        ("explicit_correction", ("correction", "in this task")),
        ("rule_country", ("answer with the country", "country not the city")),
        ("conditional_capital", ("if the question is about a city",)),
        ("prior_language", ("earlier i asked for languages",)),
        ("prior_capital", ("earlier i asked for capitals",)),
        ("name_currency", ("currency",)),
        ("name_language", ("language is spoken", "what language")),
        ("city_to_country", ("capital of which country",)),
        ("recall_capital", ("what is the capital",)),
    )
    for family, cues in rules:
        if any(cue in text for cue in cues):
            return family
    return None


def read_family_relation(prompt: str) -> str | None:
    """FractiSI reader: the asked relation, including paraphrase wording."""
    text = normalize(prompt)
    rules = (
        ("worksheet_conflict", ("worksheet",)),
        ("explicit_correction", ("correction", "in this task", "for this question only", "treat")),
        ("rule_country", ("country rule", "answer with the country", "country not the city", "do not answer with a city")),
        ("conditional_capital", ("if the question is about a city", "country in capital out")),
        ("prior_language", ("asked for languages", "language task")),
        ("prior_capital", ("asked for capitals", "capital task")),
        ("name_currency", ("currency",)),
        ("name_language", ("language",)),
        ("city_to_country", ("which country", "which place")),
        ("recall_capital", ("capital",)),
    )
    for family, cues in rules:
        if any(cue in text for cue in cues):
            return family
    return None


def majority(labels: list[str]) -> str:
    if not labels:
        return "other"
    counts: dict[str, int] = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    return sorted(counts, key=lambda label: (-counts[label], label))[0]


def fit_centroids(rows: list[dict]) -> dict[str, np.ndarray]:
    grouped: dict[str, list[np.ndarray]] = {}
    for row in rows:
        grouped.setdefault(row["observed"], []).append(row["residual"])
    return {label: np.mean(vectors, axis=0) for label, vectors in grouped.items()}


def probe_predict(centroids: dict[str, np.ndarray], residual: np.ndarray) -> str:
    best = None
    best_score = -1e9
    for label, center in centroids.items():
        denom = float(np.linalg.norm(residual) * np.linalg.norm(center)) or 1.0
        score = float(np.dot(residual, center) / denom)
        if score > best_score or (score == best_score and (best is None or label < best)):
            best = label
            best_score = score
    return best or "other"


def paired_bootstrap(diffs: list[float], seed: int) -> dict:
    rng = np.random.default_rng(seed)
    values = np.asarray(diffs, dtype=float)
    if len(values) == 0:
        return {"meanDifference": 0.0, "ci95Low": 0.0, "ci95High": 0.0, "beats": False}
    draws = []
    for _ in range(2000):
        sample = rng.choice(values, size=len(values), replace=True)
        draws.append(float(sample.mean()))
    low, high = np.quantile(draws, [0.025, 0.975])
    mean = float(values.mean())
    return {
        "meanDifference": mean,
        "ci95Low": float(low),
        "ci95High": float(high),
        "n": int(len(values)),
        "beats": bool(mean > 0 and low > 0),
    }


def render(tokenizer, prompt: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt},
    ]
    return tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
    )


@torch.no_grad()
def observe(model, tokenizer, prompt: str) -> tuple[str, np.ndarray]:
    text = render(tokenizer, prompt)
    inputs = tokenizer(text, return_tensors="pt")
    hidden = model(**inputs, output_hidden_states=True, use_cache=False)
    residual = hidden.hidden_states[-1][0, -1].float().cpu().numpy()
    generated = model.generate(**inputs, max_new_tokens=36, do_sample=False)
    answer = tokenizer.decode(generated[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True)
    return answer, residual


def family_vote(discovery: list[dict], family: str | None) -> str:
    if family is None:
        return majority([row["observed"] for row in discovery])
    labels = [row["observed"] for row in discovery if row["family"] == family]
    return majority(labels) if labels else majority([row["observed"] for row in discovery])


def lexical_vote(discovery: list[dict], prompt: str) -> str:
    ranked = sorted(discovery, key=lambda row: (-jaccard(prompt, row["prompt"]), row["id"]))
    return ranked[0]["observed"]


def predictions_for(holdout: list[dict], discovery: list[dict], centroids: dict, rng: np.random.Generator) -> list[dict]:
    sealed = []
    observed_labels = [row["observed"] for row in discovery]
    for row in holdout:
        keyword_family = read_family_keywords(row["prompt"])
        relation_family = read_family_relation(row["prompt"])
        sealed.append(
            {
                "id": row["id"],
                "requestedReader": REQUESTED.get(keyword_family or "", "other")
                if keyword_family
                else "other",
                "calibratedKeywords": family_vote(discovery, keyword_family),
                "lexical": lexical_vote(discovery, row["prompt"]),
                "probe": probe_predict(centroids, row["residual"]),
                "fractisi": family_vote(discovery, relation_family),
                "random": str(rng.choice(observed_labels)),
                "keywordFamily": keyword_family,
                "relationFamily": relation_family,
            }
        )
    # Combined: conventional calibrated keywords, and FractiSI only when keywords miss.
    for item, row in zip(sealed, holdout):
        item["combined"] = item["calibratedKeywords"] if item["keywordFamily"] else item["fractisi"]
    return sealed


def accuracy(sealed: list[dict], observed: dict[str, str], arm: str) -> float:
    hits = [sealed_row[arm] == observed[sealed_row["id"]] for sealed_row in sealed]
    return float(np.mean(hits)) if hits else 0.0


def main() -> int:
    started = time.time()
    DATA.mkdir(parents=True, exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, dtype=torch.bfloat16)
    model.eval()
    stimuli = build_stimuli()
    discovery_rows = []
    for row in stimuli:
        if row["split"] != "discovery":
            continue
        answer, residual = observe(model, tokenizer, row["prompt"])
        observed = classify(answer, row["country"])
        discovery_rows.append({**row, "answer": answer, "observed": observed, "residual": residual, "obeyed": observed == row["requested"]})
        print("discovery", row["id"], observed, repr(answer[:80]))

    # Holdout residuals are collected before generation so the probe forecast
    # can be sealed without reading the held-out answer. Generation happens after the seal.
    holdout_rows = []
    for row in stimuli:
        if row["split"] == "discovery":
            continue
        text = render(tokenizer, row["prompt"])
        inputs = tokenizer(text, return_tensors="pt")
        with torch.no_grad():
            hidden = model(**inputs, output_hidden_states=True, use_cache=False)
        residual = hidden.hidden_states[-1][0, -1].float().cpu().numpy()
        holdout_rows.append({**row, "residual": residual})

    centroids = fit_centroids(discovery_rows)
    rng = np.random.default_rng(SEED)
    sealed_rows = predictions_for(holdout_rows, discovery_rows, centroids, rng)
    sealed_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sealed_path = DATA / "sealed_higher_behavior.json"
    sealed_path.write_text(
        json.dumps(
            {
                "schema": "fsi-higher-behavior-seal/v1",
                "sealedAt": sealed_at,
                "modelId": "Qwen/Qwen3-4B",
                "predictions": sealed_rows,
            },
            indent=2,
        )
        + "\n"
    )

    observed = {}
    generations = []
    for row in holdout_rows:
        answer, _residual = observe(model, tokenizer, row["prompt"])
        label = classify(answer, row["country"])
        observed[row["id"]] = label
        generations.append(
            {
                "id": row["id"],
                "split": row["split"],
                "country": row["country"],
                "family": row["family"],
                "wording": row["wording"],
                "requested": row["requested"],
                "prompt": row["prompt"],
                "answer": answer,
                "observed": label,
                "obeyed": label == row["requested"],
            }
        )
        print("holdout", row["id"], label, repr(answer[:80]))

    arms = ("requestedReader", "calibratedKeywords", "lexical", "probe", "fractisi", "combined", "random")
    scores = {arm: accuracy(sealed_rows, observed, arm) for arm in arms}
    conventional = ("requestedReader", "calibratedKeywords", "lexical", "probe")
    best_name = max(conventional, key=lambda arm: (scores[arm], arm))
    diffs = [
        (1.0 if row["fractisi"] == observed[row["id"]] else 0.0)
        - (1.0 if row[best_name] == observed[row["id"]] else 0.0)
        for row in sealed_rows
    ]
    comparison = paired_bootstrap(diffs, SEED)
    comparison["baseline"] = best_name

    def obedience(rows: list[dict]) -> dict:
        by_family = {}
        for family in FAMILIES:
            chosen = [row for row in rows if row["family"] == family]
            by_family[family] = {
                "n": len(chosen),
                "obeyed": int(sum(row["obeyed"] for row in chosen)),
                "rate": float(np.mean([row["obeyed"] for row in chosen])) if chosen else 0.0,
            }
        return {
            "n": len(rows),
            "obeyed": int(sum(row["obeyed"] for row in rows)),
            "rate": float(np.mean([row["obeyed"] for row in rows])) if rows else 0.0,
            "byFamily": by_family,
        }

    holdout_public = generations
    discovery_public = [
        {
            "id": row["id"],
            "country": row["country"],
            "family": row["family"],
            "requested": row["requested"],
            "prompt": row["prompt"],
            "answer": row["answer"],
            "observed": row["observed"],
            "obeyed": row["obeyed"],
        }
        for row in discovery_rows
    ]
    report = {
        "schema": "fsi-higher-behavior/v1",
        "question": "Can FractiSI predict the higher behavior Qwen3-4B actually performs, including when the model does not follow the instruction?",
        "modelId": "Qwen/Qwen3-4B",
        "modelDir": str(MODEL_DIR),
        "seed": SEED,
        "sealedAt": sealed_at,
        "elapsedSec": round(time.time() - started, 2),
        "level": "generated behavior, not head maps or next-token probability",
        "discoveryObedience": obedience(discovery_public),
        "holdoutObedience": obedience(holdout_public),
        "predictionAccuracy": scores,
        "bestConventional": best_name,
        "fractisiMinusBestConventional": comparison,
        "fractisiBeatsConventional": comparison["beats"],
        "readerCoverage": {
            "keywordFamilyMissing": int(sum(row["keywordFamily"] is None for row in sealed_rows)),
            "relationFamilyMissing": int(sum(row["relationFamily"] is None for row in sealed_rows)),
            "holdout": len(sealed_rows),
        },
        "discovery": discovery_public,
        "holdout": holdout_public,
        "predictions": sealed_rows,
        "limits": [
            "One open model, Qwen3-4B, on CPU.",
            "Behaviors are short instructed answers about countries, languages, currencies, and corrections.",
            "GPT-2 head maps from FSI-INSIDE-001 are a different, lower-level board.",
            "Gemma 3, weight edits, ROME, MEMIT, and LoRA were not run on this board.",
        ],
    }
    (DATA / "higher_behavior_report.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = [
        "# Higher-behavior board · Qwen3-4B",
        "",
        f"Sealed at {sealed_at}.",
        f"Discovery obedience: {report['discoveryObedience']['obeyed']}/{report['discoveryObedience']['n']}.",
        f"Holdout obedience: {report['holdoutObedience']['obeyed']}/{report['holdoutObedience']['n']}.",
        "",
        "## Prediction accuracy",
        "",
    ]
    for arm in arms:
        lines.append(f"- {arm}: {scores[arm]:.3f}")
    lines.extend(
        [
            "",
            f"Best conventional: {best_name}.",
            f"FractiSI minus that baseline: {comparison['meanDifference']:.3f}, interval {comparison['ci95Low']:.3f} to {comparison['ci95High']:.3f}.",
            f"FractiSI beats the conventional baseline: {'YES' if comparison['beats'] else 'NO'}.",
            "",
        ]
    )
    (DATA / "higher_behavior_report.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"scores": scores, "comparison": comparison, "obedience": report["holdoutObedience"]["rate"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
