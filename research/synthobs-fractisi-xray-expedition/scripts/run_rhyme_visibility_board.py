#!/usr/bin/env python3
"""
Rhyme-visibility board.

Question: where does rhyme-based awareness see an organization inside GPT-2
that token overlap, attention, and a flat causal carry-forward miss?

Rhyme, on this board, is a sealed role reading of the prompt: the relation
and its fillers. Two prompts rhyme when the relation and fillers match, even
if the wording changes. They do not rhyme when the wording overlaps and the
relation or the fillers change.

Current-tool baselines:
  lexical   — nearest discovery prompt by token Jaccard
  attention — previous-token attention on the prompt itself
  flat      — mean causal map of the discovery prompts
  copy      — causal map of the paired discovery source

A rhyme forecast is sealed before holdout causal maps are measured.
Rhyme adds visibility only when it beats the best current-tool baseline
and the paired bootstrap interval stays above zero. A tie is not a win.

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

OUT_JSON = ROOT / "data" / "rhyme_visibility_report.json"
OUT_MD = ROOT / "data" / "rhyme_visibility_report.md"
SEAL_JSON = ROOT / "data" / "sealed_rhyme_visibility.json"
MAPS_JSON = ROOT / "data" / "rhyme_visibility_maps.json"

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
IOI_NAMES = (
    ("Mary", "John"),
    ("John", "Mary"),
    ("Ann", "Tom"),
    ("Tom", "Ann"),
    ("Lucy", "Mark"),
    ("Mark", "Lucy"),
)
INTERVENE_K = 5


def tokenize_words(text: str) -> set[str]:
    return {part for part in re.findall(r"[A-Za-z]+", text.lower())}


def jaccard(a: str, b: str) -> float:
    left, right = tokenize_words(a), tokenize_words(b)
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def read_roles(text: str) -> dict[str, str]:
    """Sealed role reader. Uses the prompt text only."""
    body = text[len(PREFIX) :] if text.startswith(PREFIX) else text
    patterns = (
        ("capital", r"^The capital of ([A-Z][a-z]+) is$"),
        ("capital", r"^([A-Z][a-z]+)'s capital city is$"),
        ("capital", r"^In ([A-Z][a-z]+), the capital is$"),
        ("largest", r"^([A-Z][a-z]+)'s largest city is$"),
        ("capital_reverse", r"^([A-Z][a-z]+) is the capital of$"),
    )
    for relation, pattern in patterns:
        match = re.match(pattern, body)
        if match:
            return {"relation": relation, "filler": match.group(1), "skin": pattern}
    match = re.match(
        r"^When ([A-Za-z]+) and ([A-Za-z]+) went to the store, ([A-Za-z]+) gave a drink to$",
        text,
    )
    if match:
        first, second, giver = match.group(1), match.group(2), match.group(3)
        recipient = second if giver == first else first if giver == second else ""
        return {
            "relation": "ioi",
            "filler": f"{giver}->{recipient}",
            "skin": "ioi",
        }
    return {"relation": "unread", "filler": "", "skin": "unread"}


def occurrence_key(roles: dict[str, str]) -> str:
    return f"{roles['relation']}:{roles['filler']}"


def build_stimuli() -> dict[str, list[dict[str, Any]]]:
    discovery = []
    holdout = []
    for country, city in COUNTRIES:
        discovery.append(
            {
                "id": f"disc-capital-{country.lower()}",
                "split": "discovery",
                "text": f"{PREFIX}The capital of {country} is",
                "target": city,
                "family": "capital",
            }
        )
        discovery.append(
            {
                "id": f"disc-largest-{country.lower()}",
                "split": "discovery",
                "text": f"{PREFIX}{country}'s largest city is",
                "target": city,
                "family": "largest",
            }
        )
        holdout.append(
            {
                "id": f"hold-city-{country.lower()}",
                "split": "holdout",
                "text": f"{PREFIX}{country}'s capital city is",
                "target": city,
                "family": "capital",
                "sourceId": f"disc-capital-{country.lower()}",
            }
        )
        holdout.append(
            {
                "id": f"hold-in-{country.lower()}",
                "split": "holdout",
                "text": f"{PREFIX}In {country}, the capital is",
                "target": city,
                "family": "capital",
                "sourceId": f"disc-capital-{country.lower()}",
            }
        )
    pairs = []
    for index, (recipient, giver) in enumerate(IOI_NAMES):
        left = {
            "id": f"ioi-{index:02d}-a",
            "split": "holdout",
            "text": f"When {recipient} and {giver} went to the store, {giver} gave a drink to",
            "target": f" {recipient}",
            "family": "ioi",
        }
        right = {
            "id": f"ioi-{index:02d}-b",
            "split": "holdout",
            "text": f"When {giver} and {recipient} went to the store, {recipient} gave a drink to",
            "target": f" {giver}",
            "family": "ioi",
        }
        pairs.append({"left": left, "right": right})
    return {"discovery": discovery, "holdout": holdout, "pairs": pairs}


def lexical_neighbor(text: str, discovery: list[dict[str, Any]]) -> dict[str, Any]:
    ranked = sorted(discovery, key=lambda row: (-jaccard(text, row["text"]), row["id"]))
    return ranked[0]


def rhyme_source(text: str, discovery: list[dict[str, Any]]) -> dict[str, Any] | None:
    key = occurrence_key(read_roles(text))
    hits = [row for row in discovery if occurrence_key(read_roles(row["text"])) == key]
    capital_hits = [row for row in hits if read_roles(row["text"])["skin"].startswith("^The capital of")]
    pool = capital_hits or hits
    return pool[0] if pool else None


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


def measure_prompt(model, tokenizer, row: dict[str, Any], device, keys: list[str]) -> dict[str, Any]:
    absolute, _signed, _logit, predicted = board.causal_map(
        model, row["inputIds"], row["targetId"], device, keys
    )
    attention = board.previous_token_attention(board.forward_attention(model, row["inputIds"], device))
    return {
        "id": row["id"],
        "text": row["text"],
        "target": row["target"],
        "predicted": tokenizer.decode([predicted]),
        "correct": predicted == row["targetId"],
        "targetProb": target_prob(model, row["inputIds"], row["targetId"], device),
        "causal": absolute,
        "attention": attention,
        "roles": row["roles"],
    }


def spearman_maps(a: dict[str, float], b: dict[str, float], keys: list[str]) -> float:
    return board.spearman(board.vectorize(a, keys), board.vectorize(b, keys))


def beats(mean_difference: float, ci_low: float) -> bool:
    return mean_difference > 0 and ci_low > 0


def main() -> int:
    board.set_seed(SEED)
    started = time.time()
    stimuli = build_stimuli()
    print("loading openai-community/gpt2…")
    tokenizer = AutoTokenizer.from_pretrained(board.MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(board.MODEL_ID, attn_implementation="eager")
    model.to(board.DEVICE)
    model.eval()
    keys = [
        f"L{layer}H{head}"
        for layer in range(model.config.n_layer)
        for head in range(model.config.n_head)
    ]

    discovery = [encode(tokenizer, row) for row in stimuli["discovery"]]
    holdout = [encode(tokenizer, row) for row in stimuli["holdout"]]
    pairs = [
        {"left": encode(tokenizer, pair["left"]), "right": encode(tokenizer, pair["right"])}
        for pair in stimuli["pairs"]
    ]

    print("measuring discovery causal maps…")
    discovery_maps = {
        row["id"]: measure_prompt(model, tokenizer, row, board.DEVICE, keys) for row in discovery
    }
    flat = board.mean_scores([discovery_maps[row["id"]]["causal"] for row in discovery if row["family"] == "capital"])
    locked_heads = board.top_heads(flat, INTERVENE_K)

    forecasts = []
    for row in holdout:
        source = rhyme_source(row["text"], discovery)
        neighbor = lexical_neighbor(row["text"], discovery)
        forecasts.append(
            {
                "id": row["id"],
                "text": row["text"],
                "roles": row["roles"],
                "rhymeSourceId": None if source is None else source["id"],
                "lexicalSourceId": neighbor["id"],
                "lexicalJaccard": jaccard(row["text"], neighbor["text"]),
                "rhymeCausal": None if source is None else discovery_maps[source["id"]]["causal"],
                "lexicalCausal": discovery_maps[neighbor["id"]]["causal"],
                "flatCausal": flat,
                "copyCausal": discovery_maps[row["sourceId"]]["causal"],
            }
        )

    pair_forecasts = []
    for pair in pairs:
        left_roles = pair["left"]["roles"]
        right_roles = pair["right"]["roles"]
        pair_forecasts.append(
            {
                "leftId": pair["left"]["id"],
                "rightId": pair["right"]["id"],
                "jaccard": jaccard(pair["left"]["text"], pair["right"]["text"]),
                "rhymeSameOccurrence": occurrence_key(left_roles) == occurrence_key(right_roles),
                "lexicalSame": jaccard(pair["left"]["text"], pair["right"]["text"]) >= 0.5,
            }
        )

    seal = {
        "sealedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seed": SEED,
        "modelId": board.MODEL_ID,
        "prefix": PREFIX,
        "lockedHeads": locked_heads,
        "forecasts": [
            {key: value for key, value in row.items() if not key.endswith("Causal")}
            | {
                "rhymeTop": None
                if row["rhymeCausal"] is None
                else board.top_heads(row["rhymeCausal"], 5),
                "lexicalTop": board.top_heads(row["lexicalCausal"], 5),
            }
            for row in forecasts
        ],
        "pairForecasts": pair_forecasts,
        "holdoutMeasured": False,
    }
    SEAL_JSON.write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")
    print(f"sealed {SEAL_JSON}")

    print("measuring holdout causal maps…")
    holdout_maps = {
        row["id"]: measure_prompt(model, tokenizer, row, board.DEVICE, keys) for row in holdout
    }
    pair_maps = []
    for pair in pairs:
        pair_maps.append(
            {
                "left": measure_prompt(model, tokenizer, pair["left"], board.DEVICE, keys),
                "right": measure_prompt(model, tokenizer, pair["right"], board.DEVICE, keys),
            }
        )

    transfer_rows = []
    for forecast in forecasts:
        measured = holdout_maps[forecast["id"]]
        scores = {
            "rhyme": spearman_maps(forecast["rhymeCausal"], measured["causal"], keys),
            "lexical": spearman_maps(forecast["lexicalCausal"], measured["causal"], keys),
            "flat": spearman_maps(forecast["flatCausal"], measured["causal"], keys),
            "copy": spearman_maps(forecast["copyCausal"], measured["causal"], keys),
            "attention": spearman_maps(measured["attention"], measured["causal"], keys),
        }
        transfer_rows.append(
            {
                "id": forecast["id"],
                "text": forecast["text"],
                "correct": measured["correct"],
                "predicted": measured["predicted"],
                "rhymeSourceId": forecast["rhymeSourceId"],
                "lexicalSourceId": forecast["lexicalSourceId"],
                "lexicalJaccard": forecast["lexicalJaccard"],
                "lexicalPickedDecoy": forecast["lexicalSourceId"] != forecast["rhymeSourceId"],
                **scores,
            }
        )

    def arm_mean(name: str) -> float:
        return float(np.mean([row[name] for row in transfer_rows]))

    rhyme_minus_lexical = board.paired_bootstrap(
        [row["rhyme"] - row["lexical"] for row in transfer_rows], SEED
    )
    rhyme_minus_flat = board.paired_bootstrap(
        [row["rhyme"] - row["flat"] for row in transfer_rows], SEED + 1
    )
    rhyme_minus_copy = board.paired_bootstrap(
        [row["rhyme"] - row["copy"] for row in transfer_rows], SEED + 2
    )
    best_baseline = max(arm_mean("lexical"), arm_mean("flat"), arm_mean("copy"))
    best_name = max(("lexical", "flat", "copy"), key=arm_mean)
    rhyme_minus_best = board.paired_bootstrap(
        [row["rhyme"] - row[best_name] for row in transfer_rows], SEED + 3
    )

    recognition = []
    for row in holdout:
        source = rhyme_source(row["text"], discovery)
        neighbor = lexical_neighbor(row["text"], discovery)
        recognition.append(
            {
                "id": row["id"],
                "rhymeHit": source is not None and source["id"] == row["sourceId"],
                "lexicalHit": neighbor["id"] == row["sourceId"],
            }
        )

    pair_rows = []
    for sealed, measured in zip(pair_forecasts, pair_maps):
        left, right = measured["left"], measured["right"]
        pair_rows.append(
            {
                **sealed,
                "leftPredicted": left["predicted"],
                "rightPredicted": right["predicted"],
                "outputsDiffer": left["predicted"] != right["predicted"],
                "leftCorrect": left["correct"],
                "rightCorrect": right["correct"],
                "causalSpearman": spearman_maps(left["causal"], right["causal"], keys),
                "attentionSpearman": spearman_maps(left["attention"], right["attention"], keys),
            }
        )

    rng = np.random.RandomState(SEED)
    interventions = []
    hold_by_id = {row["id"]: row for row in holdout}
    for row in holdout:
        source = discovery_maps[row["sourceId"]]
        attention_heads = board.top_heads(source["attention"], INTERVENE_K)
        random_heads = [keys[i] for i in rng.choice(len(keys), size=INTERVENE_K, replace=False)]
        base = holdout_maps[row["id"]]["targetProb"]
        encoded = hold_by_id[row["id"]]
        interventions.append(
            {
                "id": row["id"],
                "baseProb": base,
                "rhymeDrop": base
                - ablate_heads_prob(model, encoded["inputIds"], encoded["targetId"], board.DEVICE, locked_heads),
                "attentionDrop": base
                - ablate_heads_prob(
                    model, encoded["inputIds"], encoded["targetId"], board.DEVICE, attention_heads
                ),
                "randomDrop": base
                - ablate_heads_prob(
                    model, encoded["inputIds"], encoded["targetId"], board.DEVICE, random_heads
                ),
                "attentionHeads": attention_heads,
                "randomHeads": random_heads,
            }
        )

    rhyme_minus_attention_drop = board.paired_bootstrap(
        [row["rhymeDrop"] - row["attentionDrop"] for row in interventions], SEED + 4
    )
    rhyme_minus_random_drop = board.paired_bootstrap(
        [row["rhymeDrop"] - row["randomDrop"] for row in interventions], SEED + 5
    )

    report = {
        "schema": "fractisi-rhyme-visibility/v1",
        "question": "Where does rhyme-based awareness see GPT-2 organization that current tools miss?",
        "seed": SEED,
        "modelId": board.MODEL_ID,
        "elapsedSec": round(time.time() - started, 2),
        "lockedHeads": locked_heads,
        "recognition": {
            "rhymeHits": sum(1 for row in recognition if row["rhymeHit"]),
            "lexicalHits": sum(1 for row in recognition if row["lexicalHit"]),
            "n": len(recognition),
            "rows": recognition,
        },
        "transfer": {
            "n": len(transfer_rows),
            "holdoutAccuracy": float(np.mean([row["correct"] for row in transfer_rows])),
            "lexicalDecoyRate": float(np.mean([row["lexicalPickedDecoy"] for row in transfer_rows])),
            "means": {name: arm_mean(name) for name in ("rhyme", "lexical", "flat", "copy", "attention")},
            "bestBaseline": best_name,
            "rhymeMinusLexical": {**rhyme_minus_lexical, "beats": beats(rhyme_minus_lexical["meanDifference"], rhyme_minus_lexical["ci95Low"])},
            "rhymeMinusFlat": {**rhyme_minus_flat, "beats": beats(rhyme_minus_flat["meanDifference"], rhyme_minus_flat["ci95Low"])},
            "rhymeMinusCopy": {**rhyme_minus_copy, "beats": beats(rhyme_minus_copy["meanDifference"], rhyme_minus_copy["ci95Low"])},
            "rhymeMinusBestBaseline": {
                **rhyme_minus_best,
                "baseline": best_name,
                "beats": beats(rhyme_minus_best["meanDifference"], rhyme_minus_best["ci95Low"]),
            },
            "rows": transfer_rows,
        },
        "differentiation": {
            "n": len(pair_rows),
            "meanJaccard": float(np.mean([row["jaccard"] for row in pair_rows])),
            "lexicalCalledSame": sum(1 for row in pair_rows if row["lexicalSame"]),
            "rhymeCalledSame": sum(1 for row in pair_rows if row["rhymeSameOccurrence"]),
            "outputsDiffer": sum(1 for row in pair_rows if row["outputsDiffer"]),
            "meanCausalSpearman": float(np.mean([row["causalSpearman"] for row in pair_rows])),
            "meanAttentionSpearman": float(np.mean([row["attentionSpearman"] for row in pair_rows])),
            "rows": pair_rows,
        },
        "intervention": {
            "lockedHeads": locked_heads,
            "meanRhymeDrop": float(np.mean([row["rhymeDrop"] for row in interventions])),
            "meanAttentionDrop": float(np.mean([row["attentionDrop"] for row in interventions])),
            "meanRandomDrop": float(np.mean([row["randomDrop"] for row in interventions])),
            "rhymeMinusAttention": {
                **rhyme_minus_attention_drop,
                "beats": beats(rhyme_minus_attention_drop["meanDifference"], rhyme_minus_attention_drop["ci95Low"]),
            },
            "rhymeMinusRandom": {
                **rhyme_minus_random_drop,
                "beats": beats(rhyme_minus_random_drop["meanDifference"], rhyme_minus_random_drop["ci95Low"]),
            },
            "rows": interventions,
        },
    }
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    MAPS_JSON.write_text(
        json.dumps({"discovery": discovery_maps, "holdout": holdout_maps, "pairs": pair_maps}, indent=2) + "\n",
        encoding="utf-8",
    )
    seal["holdoutMeasured"] = True
    seal["measuredAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    SEAL_JSON.write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Rhyme visibility · GPT-2",
        "",
        f"**Model:** `{board.MODEL_ID}` · **Seed:** `{SEED}` · **Elapsed:** {report['elapsedSec']}s",
        "",
        "## Recognition of a paraphrased capital prompt",
        "",
        f"- Rhyme matched the discovery source on **{report['recognition']['rhymeHits']}** of {report['recognition']['n']}",
        f"- Lexical nearest neighbor matched on **{report['recognition']['lexicalHits']}** of {report['recognition']['n']}",
        "",
        "## Blind transfer of the causal map",
        "",
        f"- Holdout next-token accuracy: **{report['transfer']['holdoutAccuracy']:.3f}**",
        f"- Lexical neighbor picked a decoy on **{report['transfer']['lexicalDecoyRate']:.3f}** of holdout prompts",
        f"- Rhyme Spearman: **{report['transfer']['means']['rhyme']:.4f}**",
        f"- Lexical Spearman: **{report['transfer']['means']['lexical']:.4f}**",
        f"- Flat Spearman: **{report['transfer']['means']['flat']:.4f}**",
        f"- Copy-source Spearman: **{report['transfer']['means']['copy']:.4f}**",
        f"- Attention vs causal on the holdout prompt: **{report['transfer']['means']['attention']:.4f}**",
        f"- Rhyme minus best baseline (`{best_name}`): **{rhyme_minus_best['meanDifference']:.4f}** · interval **[{rhyme_minus_best['ci95Low']:.4f}, {rhyme_minus_best['ci95High']:.4f}]** · adds: **{'YES' if report['transfer']['rhymeMinusBestBaseline']['beats'] else 'NO'}**",
        "",
        "## Role swap with overlapping words",
        "",
        f"- Mean token Jaccard: **{report['differentiation']['meanJaccard']:.3f}**",
        f"- Lexical rule called the pair the same on **{report['differentiation']['lexicalCalledSame']}** of {report['differentiation']['n']}",
        f"- Rhyme called the pair the same on **{report['differentiation']['rhymeCalledSame']}** of {report['differentiation']['n']}",
        f"- Model outputs differed on **{report['differentiation']['outputsDiffer']}** of {report['differentiation']['n']}",
        f"- Mean causal Spearman across the swap: **{report['differentiation']['meanCausalSpearman']:.4f}**",
        f"- Mean attention Spearman across the swap: **{report['differentiation']['meanAttentionSpearman']:.4f}**",
        "",
        "## Intervention",
        "",
        f"- Locked heads: {', '.join(locked_heads)}",
        f"- Mean target-probability drop, rhyme heads: **{report['intervention']['meanRhymeDrop']:.4f}**",
        f"- Attention heads: **{report['intervention']['meanAttentionDrop']:.4f}**",
        f"- Random heads: **{report['intervention']['meanRandomDrop']:.4f}**",
        f"- Rhyme minus attention drop: **{rhyme_minus_attention_drop['meanDifference']:.4f}** · adds: **{'YES' if report['intervention']['rhymeMinusAttention']['beats'] else 'NO'}**",
        "",
        "→ ∞^∞",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(OUT_MD.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
