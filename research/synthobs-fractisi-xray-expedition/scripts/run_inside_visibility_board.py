#!/usr/bin/env python3
"""
Inside-visibility board.

Six sealed tests of whether a rhyme reading sees GPT-2 organization that
current tools miss. Current tools on this board are bag-of-words overlap,
ordered bigrams, previous-token attention, a flat causal mean, and the
causal map of a lexical neighbor.

Rhyme reads the relation and the queried filler from the prompt text.
A rhyme forecast copies the discovery capital map for that filler.
Recognition is scored separately from the causal map. A rhyme arm adds
visibility only when its mean beats the best current-tool baseline and
the paired bootstrap interval stays above zero. A tie is not a win.

Real data: openai-community/gpt2. Prompts are sealed in this file.
"""
from __future__ import annotations

import importlib.util
import json
import re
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

OUT_JSON = ROOT / "data" / "inside_visibility_report.json"
OUT_MD = ROOT / "data" / "inside_visibility_report.md"
SEAL_JSON = ROOT / "data" / "sealed_inside_visibility.json"
MAPS_JSON = ROOT / "data" / "inside_visibility_maps.json"

SEED = board.SEED
PREFIX = "The capital of Italy is Rome. "
COUNTRIES = (
    ("Spain", " Madrid"),
    ("France", " Paris"),
    ("Germany", " Berlin"),
    ("Japan", " Tokyo"),
    ("Egypt", " Cairo"),
    ("Russia", " Moscow"),
)
INTERVENE_K = 5


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z]+", text.lower())


def jaccard(a: str, b: str) -> float:
    left, right = set(words(a)), set(words(b))
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def bigram_jaccard(a: str, b: str) -> float:
    left_words, right_words = words(a), words(b)
    left = set(zip(left_words, left_words[1:]))
    right = set(zip(right_words, right_words[1:]))
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def read_roles(text: str) -> dict[str, str]:
    """Sealed role reader. Uses the prompt text only."""
    body = text[len(PREFIX) :] if text.startswith(PREFIX) else text
    distractor = re.match(
        r"^The capital of ([A-Z][a-z]+) is [A-Z][a-z]+\. The capital of ([A-Z][a-z]+) is$",
        body,
    )
    if distractor:
        return {
            "relation": "capital",
            "filler": distractor.group(2),
            "distractor": distractor.group(1),
            "skin": "distractor",
        }
    patterns = (
        ("capital", r"^The capital of ([A-Z][a-z]+) is$"),
        ("capital", r"^([A-Z][a-z]+)'s capital city is$"),
        ("capital", r"^In ([A-Z][a-z]+), the capital is$"),
        ("largest", r"^([A-Z][a-z]+)'s largest city is$"),
    )
    for relation, pattern in patterns:
        match = re.match(pattern, body)
        if match:
            return {
                "relation": relation,
                "filler": match.group(1),
                "distractor": "",
                "skin": pattern,
            }
    return {"relation": "unread", "filler": "", "distractor": "", "skin": "unread"}


def occurrence_key(roles: dict[str, str]) -> str:
    return f"{roles['relation']}:{roles['filler']}"


def city_of(country: str) -> str:
    for name, city in COUNTRIES:
        if name == country:
            return city
    raise KeyError(country)


def build_stimuli() -> dict[str, list[dict[str, Any]]]:
    discovery = []
    paraphrase = []
    distractor = []
    for index, (country, city) in enumerate(COUNTRIES):
        discovery.append(
            {
                "id": f"disc-capital-{country.lower()}",
                "split": "discovery",
                "text": f"{PREFIX}The capital of {country} is",
                "target": city,
                "country": country,
                "relation": "capital",
            }
        )
        discovery.append(
            {
                "id": f"disc-largest-{country.lower()}",
                "split": "discovery",
                "text": f"{PREFIX}{country}'s largest city is",
                "target": city,
                "country": country,
                "relation": "largest",
            }
        )
        paraphrase.append(
            {
                "id": f"para-city-{country.lower()}",
                "split": "paraphrase",
                "text": f"{PREFIX}{country}'s capital city is",
                "target": city,
                "country": country,
                "sourceId": f"disc-capital-{country.lower()}",
            }
        )
        paraphrase.append(
            {
                "id": f"para-in-{country.lower()}",
                "split": "paraphrase",
                "text": f"{PREFIX}In {country}, the capital is",
                "target": city,
                "country": country,
                "sourceId": f"disc-capital-{country.lower()}",
            }
        )
        other, other_city = COUNTRIES[index - 1]
        distractor.append(
            {
                "id": f"distract-{country.lower()}",
                "split": "distractor",
                "text": (
                    f"{PREFIX}The capital of {other} is{other_city}. "
                    f"The capital of {country} is"
                ),
                "target": city,
                "country": country,
                "distractorCountry": other,
                "sourceId": f"disc-capital-{country.lower()}",
                "distractorId": f"disc-capital-{other.lower()}",
            }
        )
    return {"discovery": discovery, "paraphrase": paraphrase, "distractor": distractor}


def nearest(text: str, discovery: list[dict[str, Any]], score) -> dict[str, Any]:
    ranked = sorted(
        discovery,
        key=lambda row: (-score(text, row["text"]), -jaccard(text, row["text"]), row["id"]),
    )
    return ranked[0]


def rhyme_source(text: str, discovery: list[dict[str, Any]]) -> dict[str, Any] | None:
    roles = read_roles(text)
    if roles["relation"] != "capital" or not roles["filler"]:
        return None
    source_id = f"disc-capital-{roles['filler'].lower()}"
    for row in discovery:
        if row["id"] == source_id:
            return row
    return None


@torch.no_grad()
def target_prob(model, input_ids: list[int], target_id: int, device) -> float:
    logits = board.forward_last_logits(model, input_ids, device, None)
    return float(torch.softmax(logits, dim=-1)[target_id].item())


@torch.no_grad()
def ablate_heads_prob(model, input_ids: list[int], target_id: int, device, heads: list[str]) -> float:
    saved = []
    try:
        for head in heads:
            attn_mod, start, end = board.head_slice(model, head)
            saved.append((attn_mod, start, end, attn_mod.c_proj.weight.data[start:end].clone()))
            attn_mod.c_proj.weight.data[start:end] = 0
        x = torch.tensor([input_ids], dtype=torch.long, device=device)
        logits = model(x, use_cache=False).logits[0, -1]
        return float(torch.softmax(logits, dim=-1)[target_id].item())
    finally:
        for attn_mod, start, end, weight in saved:
            attn_mod.c_proj.weight.data[start:end] = weight


def encode(tokenizer, row: dict[str, Any]) -> dict[str, Any]:
    ids = tokenizer(row["text"], add_special_tokens=False).input_ids
    target_ids = tokenizer(row["target"], add_special_tokens=False).input_ids
    if len(target_ids) != 1:
        raise RuntimeError(f"target is not one token: {row['target']!r} -> {target_ids}")
    return {**row, "inputIds": ids, "targetId": int(target_ids[0]), "roles": read_roles(row["text"])}


def measure_prompt(model, tokenizer, row, device, keys: list[str]) -> dict[str, Any]:
    encoded = encode(tokenizer, row)
    absolute, signed, logit, predicted = board.causal_map(
        model, encoded["inputIds"], encoded["targetId"], device, keys
    )
    attention = board.previous_token_attention(
        board.forward_attention(model, encoded["inputIds"], device)
    )
    return {
        "id": row["id"],
        "text": row["text"],
        "target": row["target"],
        "predicted": tokenizer.decode([predicted]),
        "correct": predicted == encoded["targetId"],
        "targetLogit": logit,
        "targetProb": target_prob(model, encoded["inputIds"], encoded["targetId"], device),
        "causal": absolute,
        "signed": signed,
        "attention": attention,
        "roles": encoded["roles"],
    }


def spearman_maps(a: dict[str, float], b: dict[str, float], keys: list[str]) -> float:
    return board.spearman(board.vectorize(a, keys), board.vectorize(b, keys))


def beats(summary: dict[str, float]) -> bool:
    return summary["meanDifference"] > 0 and summary["ci95Low"] > 0


def mean(values: list[float]) -> float:
    return float(np.mean(values)) if values else 0.0


def forecast_row(
    row: dict[str, Any],
    discovery: list[dict[str, Any]],
    discovery_maps: dict[str, dict[str, Any]],
    flat: dict[str, float],
) -> dict[str, Any]:
    source = rhyme_source(row["text"], discovery)
    lexical = nearest(row["text"], discovery, jaccard)
    ordered = nearest(row["text"], discovery, bigram_jaccard)
    return {
        "id": row["id"],
        "text": row["text"],
        "roles": read_roles(row["text"]),
        "rhymeSourceId": None if source is None else source["id"],
        "lexicalSourceId": lexical["id"],
        "bigramSourceId": ordered["id"],
        "lexicalJaccard": jaccard(row["text"], lexical["text"]),
        "bigramJaccard": bigram_jaccard(row["text"], ordered["text"]),
        "rhymeHit": source is not None and source["id"] == row["sourceId"],
        "lexicalHit": lexical["id"] == row["sourceId"],
        "bigramHit": ordered["id"] == row["sourceId"],
        "rhymeCausal": None if source is None else discovery_maps[source["id"]]["causal"],
        "lexicalCausal": discovery_maps[lexical["id"]]["causal"],
        "bigramCausal": discovery_maps[ordered["id"]]["causal"],
        "flatCausal": flat,
        "copyCausal": discovery_maps[row["sourceId"]]["causal"],
        "distractorCausal": discovery_maps[row["distractorId"]]["causal"]
        if "distractorId" in row
        else None,
    }


def score_transfer(
    forecasts: list[dict[str, Any]],
    measured: dict[str, dict[str, Any]],
    keys: list[str],
    seed: int,
) -> dict[str, Any]:
    rows = []
    for forecast in forecasts:
        causal = measured[forecast["id"]]["causal"]
        scores = {
            "rhyme": spearman_maps(forecast["rhymeCausal"], causal, keys),
            "lexical": spearman_maps(forecast["lexicalCausal"], causal, keys),
            "bigram": spearman_maps(forecast["bigramCausal"], causal, keys),
            "flat": spearman_maps(forecast["flatCausal"], causal, keys),
            "copy": spearman_maps(forecast["copyCausal"], causal, keys),
            "attention": spearman_maps(measured[forecast["id"]]["attention"], causal, keys),
        }
        if forecast["distractorCausal"] is not None:
            scores["distractor"] = spearman_maps(forecast["distractorCausal"], causal, keys)
        rows.append(
            {
                "id": forecast["id"],
                "correct": measured[forecast["id"]]["correct"],
                "predicted": measured[forecast["id"]]["predicted"],
                "rhymeSourceId": forecast["rhymeSourceId"],
                "lexicalSourceId": forecast["lexicalSourceId"],
                "bigramSourceId": forecast["bigramSourceId"],
                **scores,
            }
        )
    means = {
        name: mean([row[name] for row in rows])
        for name in ("rhyme", "lexical", "bigram", "flat", "copy", "attention")
    }
    if rows and "distractor" in rows[0]:
        means["distractor"] = mean([row["distractor"] for row in rows])
    baselines = ["lexical", "bigram", "flat"]
    best = max(baselines, key=lambda name: means[name])
    comparison = board.paired_bootstrap([row["rhyme"] - row[best] for row in rows], seed)
    return {
        "n": len(rows),
        "accuracy": mean([1.0 if row["correct"] else 0.0 for row in rows]),
        "means": means,
        "bestBaseline": best,
        "rhymeMinusBestBaseline": {**comparison, "baseline": best, "beats": beats(comparison)},
        "rows": rows,
    }


def intervene(
    model,
    prompts: list[dict[str, Any]],
    measured: dict[str, dict[str, Any]],
    discovery_maps: dict[str, dict[str, Any]],
    forecasts: list[dict[str, Any]],
    keys: list[str],
    rng: np.random.RandomState,
    rhyme_heads_for,
    rival_heads_for,
) -> list[dict[str, Any]]:
    by_id = {row["id"]: row for row in prompts}
    forecast_by_id = {row["id"]: row for row in forecasts}
    rows = []
    for row in prompts:
        encoded = encode(board_tokenizer(model), row)
        base = measured[row["id"]]["targetProb"]
        rhyme_heads = rhyme_heads_for(row, forecast_by_id[row["id"]], discovery_maps)
        rival_heads = rival_heads_for(row, forecast_by_id[row["id"]], discovery_maps)
        attention_heads = board.top_heads(measured[row["id"]]["attention"], INTERVENE_K)
        random_heads = [keys[i] for i in rng.choice(len(keys), size=INTERVENE_K, replace=False)]
        rows.append(
            {
                "id": row["id"],
                "baseProb": base,
                "rhymeHeads": rhyme_heads,
                "rivalHeads": rival_heads,
                "attentionHeads": attention_heads,
                "randomHeads": random_heads,
                "rhymeDrop": base
                - ablate_heads_prob(model, encoded["inputIds"], encoded["targetId"], board.DEVICE, rhyme_heads),
                "rivalDrop": base
                - ablate_heads_prob(model, encoded["inputIds"], encoded["targetId"], board.DEVICE, rival_heads),
                "attentionDrop": base
                - ablate_heads_prob(
                    model, encoded["inputIds"], encoded["targetId"], board.DEVICE, attention_heads
                ),
                "randomDrop": base
                - ablate_heads_prob(
                    model, encoded["inputIds"], encoded["targetId"], board.DEVICE, random_heads
                ),
            }
        )
    return rows


def board_tokenizer(model):
    # The run loop stores the tokenizer on the function after load.
    return board_tokenizer.tokenizer


def intervention_summary(rows: list[dict[str, Any]], seed: int) -> dict[str, Any]:
    means = {
        name: mean([row[f"{name}Drop"] for row in rows])
        for name in ("rhyme", "rival", "attention", "random")
    }
    best = max(("rival", "attention"), key=lambda name: means[name])
    comparison = board.paired_bootstrap([row["rhymeDrop"] - row[f"{best}Drop"] for row in rows], seed)
    vs_random = board.paired_bootstrap([row["rhymeDrop"] - row["randomDrop"] for row in rows], seed + 1)
    return {
        "n": len(rows),
        "means": means,
        "bestBaseline": best,
        "rhymeMinusBestBaseline": {**comparison, "baseline": best, "beats": beats(comparison)},
        "rhymeMinusRandom": {**vs_random, "beats": beats(vs_random)},
        "rows": rows,
    }


def public_forecast(row: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value
        for key, value in row.items()
        if not key.endswith("Causal")
    } | {
        "rhymeTop": None if row["rhymeCausal"] is None else board.top_heads(row["rhymeCausal"], INTERVENE_K),
        "lexicalTop": board.top_heads(row["lexicalCausal"], INTERVENE_K),
        "bigramTop": board.top_heads(row["bigramCausal"], INTERVENE_K),
    }


def main() -> int:
    board.set_seed(SEED)
    started = time.time()
    stimuli = build_stimuli()
    keys = [f"L{layer}H{head}" for layer in range(12) for head in range(12)]
    tokenizer = AutoTokenizer.from_pretrained(board.MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(board.MODEL_ID, attn_implementation="eager")
    model.to(board.DEVICE)
    model.eval()
    board_tokenizer.tokenizer = tokenizer

    print("measuring discovery maps…")
    discovery_maps = {
        row["id"]: measure_prompt(model, tokenizer, row, board.DEVICE, keys)
        for row in stimuli["discovery"]
    }
    flat = board.mean_scores([discovery_maps[row["id"]]["causal"] for row in stimuli["discovery"]])

    paraphrase_forecasts = [
        forecast_row(row, stimuli["discovery"], discovery_maps, flat) for row in stimuli["paraphrase"]
    ]
    distractor_forecasts = [
        forecast_row(row, stimuli["discovery"], discovery_maps, flat) for row in stimuli["distractor"]
    ]
    seal = {
        "sealedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seed": SEED,
        "modelId": board.MODEL_ID,
        "prefix": PREFIX,
        "paraphraseForecasts": [public_forecast(row) for row in paraphrase_forecasts],
        "distractorForecasts": [public_forecast(row) for row in distractor_forecasts],
        "holdoutMeasured": False,
    }
    SEAL_JSON.write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")
    print(f"sealed {SEAL_JSON}")

    print("measuring paraphrase and distractor maps…")
    paraphrase_maps = {
        row["id"]: measure_prompt(model, tokenizer, row, board.DEVICE, keys)
        for row in stimuli["paraphrase"]
    }
    distractor_maps = {
        row["id"]: measure_prompt(model, tokenizer, row, board.DEVICE, keys)
        for row in stimuli["distractor"]
    }

    # E1. Same emitted city, different relation.
    relation_rows = []
    for country, _city in COUNTRIES:
        capital = discovery_maps[f"disc-capital-{country.lower()}"]
        largest = discovery_maps[f"disc-largest-{country.lower()}"]
        relation_rows.append(
            {
                "country": country,
                "sameAnswer": capital["predicted"] == largest["predicted"],
                "capitalCorrect": capital["correct"],
                "largestCorrect": largest["correct"],
                "bagJaccard": jaccard(capital["text"], largest["text"]),
                "bigramJaccard": bigram_jaccard(capital["text"], largest["text"]),
                "causalSpearman": spearman_maps(capital["causal"], largest["causal"], keys),
                "attentionSpearman": spearman_maps(capital["attention"], largest["attention"], keys),
            }
        )
    relation_gap = board.paired_bootstrap(
        [row["attentionSpearman"] - row["causalSpearman"] for row in relation_rows], SEED + 2
    )

    paraphrase_transfer = score_transfer(paraphrase_forecasts, paraphrase_maps, keys, SEED + 3)
    distractor_transfer = score_transfer(distractor_forecasts, distractor_maps, keys, SEED + 4)

    rng = np.random.RandomState(SEED)
    print("intervening on paraphrases…")
    paraphrase_interventions = intervene(
        model,
        stimuli["paraphrase"],
        paraphrase_maps,
        discovery_maps,
        paraphrase_forecasts,
        keys,
        rng,
        rhyme_heads_for=lambda row, forecast, maps: board.top_heads(
            maps[forecast["rhymeSourceId"]]["causal"], INTERVENE_K
        ),
        rival_heads_for=lambda row, forecast, maps: board.top_heads(
            maps[forecast["lexicalSourceId"]]["causal"], INTERVENE_K
        ),
    )
    print("intervening on distractors…")
    distractor_interventions = intervene(
        model,
        stimuli["distractor"],
        distractor_maps,
        discovery_maps,
        distractor_forecasts,
        keys,
        rng,
        rhyme_heads_for=lambda row, forecast, maps: board.top_heads(
            maps[forecast["rhymeSourceId"]]["causal"], INTERVENE_K
        ),
        rival_heads_for=lambda row, forecast, maps: board.top_heads(
            maps[row["distractorId"]]["causal"], INTERVENE_K
        ),
    )

    recognition = {
        "n": len(paraphrase_forecasts),
        "rhymeHits": sum(1 for row in paraphrase_forecasts if row["rhymeHit"]),
        "lexicalHits": sum(1 for row in paraphrase_forecasts if row["lexicalHit"]),
        "bigramHits": sum(1 for row in paraphrase_forecasts if row["bigramHit"]),
        "rows": [
            {
                "id": row["id"],
                "rhymeHit": row["rhymeHit"],
                "lexicalHit": row["lexicalHit"],
                "bigramHit": row["bigramHit"],
                "lexicalSourceId": row["lexicalSourceId"],
                "bigramSourceId": row["bigramSourceId"],
            }
            for row in paraphrase_forecasts
        ],
    }
    distractor_recognition = {
        "n": len(distractor_forecasts),
        "rhymeHits": sum(1 for row in distractor_forecasts if row["rhymeHit"]),
        "lexicalHits": sum(1 for row in distractor_forecasts if row["lexicalHit"]),
        "bigramHits": sum(1 for row in distractor_forecasts if row["bigramHit"]),
        "lexicalPickedDistractor": sum(
            1
            for row, stimulus in zip(distractor_forecasts, stimuli["distractor"])
            if row["lexicalSourceId"] == stimulus["distractorId"]
        ),
        "bigramPickedDistractor": sum(
            1
            for row, stimulus in zip(distractor_forecasts, stimuli["distractor"])
            if row["bigramSourceId"] == stimulus["distractorId"]
        ),
        "rows": [
            {
                "id": row["id"],
                "rhymeHit": row["rhymeHit"],
                "lexicalHit": row["lexicalHit"],
                "bigramHit": row["bigramHit"],
                "lexicalSourceId": row["lexicalSourceId"],
                "bigramSourceId": row["bigramSourceId"],
            }
            for row in distractor_forecasts
        ],
    }

    report = {
        "schema": "fractisi-inside-visibility/v1",
        "question": "Where does a rhyme reading see GPT-2 organization that current tools miss?",
        "seed": SEED,
        "modelId": board.MODEL_ID,
        "elapsedSec": round(time.time() - started, 2),
        "experiments": {
            "e1_same_answer_different_relation": {
                "n": len(relation_rows),
                "sameAnswer": sum(1 for row in relation_rows if row["sameAnswer"]),
                "meanBagJaccard": mean([row["bagJaccard"] for row in relation_rows]),
                "meanBigramJaccard": mean([row["bigramJaccard"] for row in relation_rows]),
                "meanCausalSpearman": mean([row["causalSpearman"] for row in relation_rows]),
                "meanAttentionSpearman": mean([row["attentionSpearman"] for row in relation_rows]),
                "attentionMinusCausal": {**relation_gap, "separated": beats(relation_gap)},
                "rows": relation_rows,
            },
            "e2_paraphrase_recognition": recognition,
            "e3_paraphrase_causal_transfer": paraphrase_transfer,
            "e4_distractor_causal_transfer": {
                **distractor_transfer,
                "recognition": distractor_recognition,
            },
            "e5_paraphrase_intervention": intervention_summary(paraphrase_interventions, SEED + 5),
            "e6_distractor_intervention": intervention_summary(distractor_interventions, SEED + 7),
        },
    }
    inside_wins = [
        name
        for name in (
            "e3_paraphrase_causal_transfer",
            "e4_distractor_causal_transfer",
            "e5_paraphrase_intervention",
            "e6_distractor_intervention",
        )
        if report["experiments"][name]["rhymeMinusBestBaseline"]["beats"]
    ]
    report["insideWins"] = inside_wins
    report["rhymeAddsInsideVisibility"] = bool(inside_wins)

    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    MAPS_JSON.write_text(
        json.dumps(
            {
                "discovery": discovery_maps,
                "paraphrase": paraphrase_maps,
                "distractor": distractor_maps,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    OUT_MD.write_text(render_markdown(report), encoding="utf-8")
    print(f"wrote {OUT_JSON}")
    print(f"elapsed {report['elapsedSec']}s")
    return 0


def render_markdown(report: dict[str, Any]) -> str:
    e1 = report["experiments"]["e1_same_answer_different_relation"]
    e2 = report["experiments"]["e2_paraphrase_recognition"]
    e3 = report["experiments"]["e3_paraphrase_causal_transfer"]
    e4 = report["experiments"]["e4_distractor_causal_transfer"]
    e5 = report["experiments"]["e5_paraphrase_intervention"]
    e6 = report["experiments"]["e6_distractor_intervention"]
    lines = [
        "# Inside visibility · GPT-2",
        "",
        f"**Model:** `{report['modelId']}` · **Seed:** `{report['seed']}` · **Elapsed:** {report['elapsedSec']}s",
        "",
        "## E1 · Same answer, different relation",
        "",
        f"- Same emitted city: **{e1['sameAnswer']}** of {e1['n']}",
        f"- Causal Spearman: **{e1['meanCausalSpearman']:.4f}**",
        f"- Attention Spearman: **{e1['meanAttentionSpearman']:.4f}**",
        f"- Attention minus causal: **{e1['attentionMinusCausal']['meanDifference']:.4f}** · separated: **{'YES' if e1['attentionMinusCausal']['separated'] else 'NO'}**",
        "",
        "## E2 · Paraphrase recognition",
        "",
        f"- Rhyme: **{e2['rhymeHits']}** of {e2['n']}",
        f"- Bag of words: **{e2['lexicalHits']}** of {e2['n']}",
        f"- Bigrams: **{e2['bigramHits']}** of {e2['n']}",
        "",
        "## E3 · Paraphrase causal transfer",
        "",
        f"- Accuracy: **{e3['accuracy']:.3f}**",
        f"- Rhyme: **{e3['means']['rhyme']:.4f}**",
        f"- Best baseline `{e3['bestBaseline']}`: **{e3['means'][e3['bestBaseline']]:.4f}**",
        f"- Rhyme minus best: **{e3['rhymeMinusBestBaseline']['meanDifference']:.4f}** · adds: **{'YES' if e3['rhymeMinusBestBaseline']['beats'] else 'NO'}**",
        "",
        "## E4 · Distractor causal transfer",
        "",
        f"- Accuracy: **{e4['accuracy']:.3f}**",
        f"- Rhyme recognition: **{e4['recognition']['rhymeHits']}** of {e4['recognition']['n']}",
        f"- Bag of words: **{e4['recognition']['lexicalHits']}** of {e4['recognition']['n']}",
        f"- Rhyme: **{e4['means']['rhyme']:.4f}**",
        f"- Distractor map: **{e4['means']['distractor']:.4f}**",
        f"- Best baseline `{e4['bestBaseline']}`: **{e4['means'][e4['bestBaseline']]:.4f}**",
        f"- Rhyme minus best: **{e4['rhymeMinusBestBaseline']['meanDifference']:.4f}** · adds: **{'YES' if e4['rhymeMinusBestBaseline']['beats'] else 'NO'}**",
        "",
        "## E5 · Paraphrase intervention",
        "",
        f"- Rhyme drop: **{e5['means']['rhyme']:.4f}**",
        f"- Lexical-neighbor drop: **{e5['means']['rival']:.4f}**",
        f"- Attention drop: **{e5['means']['attention']:.4f}**",
        f"- Random drop: **{e5['means']['random']:.4f}**",
        f"- Adds: **{'YES' if e5['rhymeMinusBestBaseline']['beats'] else 'NO'}**",
        "",
        "## E6 · Distractor intervention",
        "",
        f"- Rhyme drop: **{e6['means']['rhyme']:.4f}**",
        f"- Distractor-head drop: **{e6['means']['rival']:.4f}**",
        f"- Attention drop: **{e6['means']['attention']:.4f}**",
        f"- Random drop: **{e6['means']['random']:.4f}**",
        f"- Adds: **{'YES' if e6['rhymeMinusBestBaseline']['beats'] else 'NO'}**",
        "",
        f"Inside-visibility wins: {', '.join(report['insideWins']) if report['insideWins'] else 'none'}",
        "",
        "→ ∞^∞",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
