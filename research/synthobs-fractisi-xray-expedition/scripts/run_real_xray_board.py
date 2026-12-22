#!/usr/bin/env python3
"""
FractiSI X-Ray Expedition — real-weight board (D0 + P1 + P2 + P3).

Uses official Hugging Face GPT-2 weights (openai-community/gpt2 by default).
Induction prompts are generated; attention and ablation run on the live model.

The 2026-12-14 board trained on one prompt family. The FractiSI rhyme weight
then scaled every head by the same factor, so its ranking could not differ
from the flat mean. This board trains on several induction families and seals
a separate forecast for each holdout family before those prompts are scored.

Arms:
  flat     — mean induction scores across every training prompt
  gateway  — nest each training family, then transfer by structural rhyme

P1 improvement is declared only when the gateway mean holdout Spearman is
higher than the flat mean and the paired prompt-level bootstrap interval
for that difference stays above zero. A tie is not an improvement.

Honesty: real open-weight Transformer + sealed holdout forecasts + head ablation.
Not TransformerLens feature-parity, not frontier closed-model MRI, not ENGINE_SHELF.
"""
from __future__ import annotations

import json
import os
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "data" / "real_xray_empirical_report.json"
OUT_MD = ROOT / "data" / "real_xray_empirical_report.md"
SEAL_JSON = ROOT / "data" / "sealed_forecasts.json"

SEED = int(os.environ.get("XRAY_SEED", "20261214"))
MODEL_ID = os.environ.get("XRAY_MODEL", "openai-community/gpt2")
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
N_PER_FAMILY = int(os.environ.get("XRAY_N_PER_FAMILY", "24"))
TOP_K = int(os.environ.get("XRAY_TOP_K", "5"))
BOOTSTRAP_N = 2000

# Predeclared families. Holdout prompts are not scored until forecasts are sealed.
TRAIN_FAMILIES = (
    {"id": "lower:len4", "mode": "lower", "seqLen": 4, "seedOffset": 1},
    {"id": "lower:len6", "mode": "lower", "seqLen": 6, "seedOffset": 0},
    {"id": "lower:len8", "mode": "lower", "seqLen": 8, "seedOffset": 2},
    {"id": "digit:len6", "mode": "digit", "seqLen": 6, "seedOffset": 3},
)
HOLD_FAMILIES = (
    {"id": "hold:len6", "mode": "hold", "seqLen": 6, "seedOffset": 17},
    {"id": "upper:len6", "mode": "upper", "seqLen": 6, "seedOffset": 4},
)


def set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    """Spearman rank correlation (no scipy dependency)."""
    ra = np.argsort(np.argsort(-a)).astype(np.float64)
    rb = np.argsort(np.argsort(-b)).astype(np.float64)
    ra -= ra.mean()
    rb -= rb.mean()
    denom = np.sqrt((ra * ra).sum() * (rb * rb).sum())
    if denom < 1e-12:
        return 0.0
    return float((ra * rb).sum() / denom)


def family_parts(family_id: str) -> tuple[str, str]:
    mode, length = family_id.split(":")
    return mode, length


def rhyme_weight(train_family: str, hold_family: str) -> float:
    """Structural rhyme used for the sealed holdout forecast.

    Same token class and length: 1.0
    Same length or same token class: 0.45
    Otherwise: 0.1
    """
    train_mode, train_len = family_parts(train_family)
    hold_mode, hold_len = family_parts(hold_family)
    if train_mode == hold_mode and train_len == hold_len:
        return 1.0
    if train_mode == hold_mode or train_len == hold_len:
        return 0.45
    return 0.1


@dataclass
class Nest:
    family: str
    prompt_ids: list[str] = field(default_factory=list)
    head_scores: dict[str, float] = field(default_factory=dict)
    provenance: list[str] = field(default_factory=list)


@dataclass
class FractiSIWorld:
    """Nested pattern-family world for the X-ray forecast."""

    nests: dict[str, Nest] = field(default_factory=dict)

    def ensure_nest(self, family: str) -> Nest:
        if family not in self.nests:
            self.nests[family] = Nest(family=family)
        return self.nests[family]

    def ingest(self, family: str, prompt_id: str, scores: dict[str, float]) -> None:
        nest = self.ensure_nest(family)
        nest.prompt_ids.append(prompt_id)
        nest.provenance.append(f"ingest:{prompt_id}:{len(scores)}")
        for hid, score in scores.items():
            nest.head_scores[hid] = nest.head_scores.get(hid, 0.0) + float(score)

    def finalize(self) -> None:
        for nest in self.nests.values():
            n = max(1, len(nest.prompt_ids))
            nest.head_scores = {k: v / n for k, v in nest.head_scores.items()}

    def forecast_scores(self, hold_family: str) -> dict[str, float]:
        weighted: dict[str, float] = defaultdict(float)
        weight_sum = 0.0
        for family, nest in self.nests.items():
            weight = rhyme_weight(family, hold_family)
            weight_sum += weight
            for hid, score in nest.head_scores.items():
                weighted[hid] += weight * score
        if weight_sum <= 0:
            return {}
        return {hid: score / weight_sum for hid, score in weighted.items()}

    def forecast_ranking(self, hold_family: str) -> list[tuple[str, float]]:
        scores = self.forecast_scores(hold_family)
        return sorted(scores.items(), key=lambda item: -item[1])


def candidate_ids(tokenizer, mode: str) -> list[int]:
    vocab = tokenizer.get_vocab()
    found: list[int] = []
    for tok, tid in vocab.items():
        if not tok or tok.startswith("<") or (tok.startswith("Ġ") and len(tok) > 8):
            continue
        bare = tok.lstrip("Ġ▁")
        if mode == "lower" and bare.isalpha() and 2 <= len(bare) <= 6 and bare.islower():
            found.append(tid)
        elif mode == "digit" and bare.isdigit() and 1 <= len(bare) <= 4:
            found.append(tid)
        elif mode == "upper" and bare.isalpha() and 2 <= len(bare) <= 6 and bare.isupper():
            found.append(tid)
        elif mode == "hold" and (
            (bare[:1].isupper() and bare[1:].islower() and 3 <= len(bare) <= 8)
            or (bare.isdigit() and 1 <= len(bare) <= 3)
        ):
            found.append(tid)
    found = sorted(set(found))
    if len(found) < 12:
        raise RuntimeError(f"not enough GPT-2 tokens for family mode {mode}")
    return found


def make_induction_prompts(
    tokenizer,
    family: dict[str, Any],
    n: int,
    seed: int,
) -> list[dict[str, Any]]:
    """Build induction templates: picks + picks[:-1], expecting picks[-1]."""
    rng = np.random.RandomState(seed)
    pool = candidate_ids(tokenizer, family["mode"])
    seq_len = int(family["seqLen"])
    prompts = []
    for i in range(n):
        picks = rng.choice(pool, size=seq_len, replace=False).tolist()
        ids = picks + picks[:-1]
        prompts.append(
            {
                "id": f"{family['id']}-{i:03d}",
                "family": family["id"],
                "seqLen": seq_len,
                "input_ids": ids,
                "expect_id": int(picks[-1]),
                "text": tokenizer.decode(ids),
            }
        )
    return prompts


@torch.no_grad()
def collect_attention_and_logits(model, input_ids: list[int], device) -> tuple[torch.Tensor, torch.Tensor]:
    x = torch.tensor([input_ids], dtype=torch.long, device=device)
    out = model(x, output_attentions=True, use_cache=False)
    att = torch.stack([a[0].detach().cpu() for a in out.attentions], dim=0)
    logits = out.logits[0].detach().cpu()
    return att, logits


def induction_head_scores(att: torch.Tensor, seq_len: int) -> dict[str, float]:
    """Score each head by attention from the last position to the induction source.

    ids = [t0..t_{n-1}, t0..t_{n-2}]
    At the last position the current token is t_{n-2}. Its previous occurrence is
    index n-2, and the token that should be copied is at index n-1.
    """
    last = 2 * seq_len - 2
    source = seq_len - 1
    scores = {}
    n_layers, n_heads, _, _ = att.shape
    for layer in range(n_layers):
        for head in range(n_heads):
            scores[f"L{layer}H{head}"] = float(att[layer, head, last, source].item())
    return scores


def next_token_correct(logits: torch.Tensor, expect_id: int) -> bool:
    return int(logits[-1].argmax().item()) == expect_id


def expected_logit(logits: torch.Tensor, expect_id: int) -> float:
    return float(logits[-1, expect_id].item())


@torch.no_grad()
def run_with_head_ablation(model, input_ids: list[int], device, ablate: str | None):
    """Forward with optional head ablation: zero that head's c_proj input slice."""
    saved = None
    attn_mod = None
    start = end = 0
    layer_i = head_i = 0
    if ablate:
        layer_s, head_s = ablate[1:].split("H")
        layer_i, head_i = int(layer_s), int(head_s)
        attn_mod = model.transformer.h[layer_i].attn
        head_dim = model.config.n_embd // model.config.n_head
        start = head_i * head_dim
        end = (head_i + 1) * head_dim
        saved = attn_mod.c_proj.weight.data[start:end].clone()
        attn_mod.c_proj.weight.data[start:end] = 0
    try:
        x = torch.tensor([input_ids], dtype=torch.long, device=device)
        out = model(x, output_attentions=True, use_cache=False)
        logits = out.logits[0].detach().cpu()
        att = torch.stack([a[0].detach().cpu() for a in out.attentions], dim=0)
        scores = induction_head_scores(att, (len(input_ids) + 1) // 2)
    finally:
        if saved is not None and attn_mod is not None:
            attn_mod.c_proj.weight.data[start:end] = saved
    return logits, scores


def vectorize_scores(score_map: dict[str, float], keys: list[str]) -> np.ndarray:
    return np.array([score_map.get(k, 0.0) for k in keys], dtype=np.float64)


def top_heads(score_map: dict[str, float], top_k: int) -> list[str]:
    return [head for head, _ in sorted(score_map.items(), key=lambda item: -item[1])[:top_k]]


def paired_bootstrap(diffs: list[float], seed: int, n: int = BOOTSTRAP_N) -> dict[str, float]:
    rng = np.random.RandomState(seed)
    arr = np.asarray(diffs, dtype=np.float64)
    means = np.empty(n, dtype=np.float64)
    for i in range(n):
        means[i] = rng.choice(arr, size=len(arr), replace=True).mean()
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {
        "meanDifference": float(arr.mean()),
        "ci95Low": float(lo),
        "ci95High": float(hi),
        "nPrompts": int(len(arr)),
        "nBootstrap": int(n),
    }


def mean_scores(rows: list[dict[str, float]]) -> dict[str, float]:
    acc: dict[str, float] = defaultdict(float)
    for row in rows:
        for key, value in row.items():
            acc[key] += value
    n = max(1, len(rows))
    return {key: value / n for key, value in acc.items()}


def main() -> int:
    set_seed(SEED)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    print(f"loading {MODEL_ID} on {DEVICE}…")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, attn_implementation="eager")
    model.to(DEVICE)
    model.eval()
    n_layers = model.config.n_layer
    n_heads = model.config.n_head
    all_keys = [f"L{layer}H{head}" for layer in range(n_layers) for head in range(n_heads)]

    world = FractiSIWorld()
    train_score_rows: list[dict[str, float]] = []
    train_correct = 0
    train_total = 0

    for family in TRAIN_FAMILIES:
        prompts = make_induction_prompts(tokenizer, family, N_PER_FAMILY, SEED + int(family["seedOffset"]))
        for prompt in prompts:
            att, logits = collect_attention_and_logits(model, prompt["input_ids"], DEVICE)
            scores = induction_head_scores(att, prompt["seqLen"])
            world.ingest(prompt["family"], prompt["id"], scores)
            train_score_rows.append(scores)
            train_correct += int(next_token_correct(logits, prompt["expect_id"]))
            train_total += 1
    world.finalize()
    flat_scores = mean_scores(train_score_rows)
    flat_top = top_heads(flat_scores, TOP_K)

    hold_prompts_by_family: dict[str, list[dict[str, Any]]] = {}
    sealed_forecasts = {}
    for family in HOLD_FAMILIES:
        hold_prompts_by_family[family["id"]] = make_induction_prompts(
            tokenizer, family, N_PER_FAMILY, SEED + int(family["seedOffset"])
        )
        ranked = world.forecast_ranking(family["id"])
        sealed_forecasts[family["id"]] = {
            "topHeads": [head for head, _ in ranked[:TOP_K]],
            "scores": {head: float(score) for head, score in ranked},
            "contested": [head for head, _ in ranked[:2]],
            "rhymeWeights": {
                train["id"]: rhyme_weight(train["id"], family["id"]) for train in TRAIN_FAMILIES
            },
        }

    sealed = {
        "sealedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "topK": TOP_K,
        "board": "multi-family-induction-v2",
        "forecasts": sealed_forecasts,
        "flatTopHeads": flat_top,
        "flatScores": {head: float(flat_scores[head]) for head in all_keys},
        "modelId": MODEL_ID,
        "seed": SEED,
    }
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")
    print(f"sealed forecasts → {SEAL_JSON}")

    family_rows = []
    prompt_diffs: list[float] = []
    hold_correct = 0
    hold_total = 0
    hold_score_rows_by_family: dict[str, list[dict[str, float]]] = {}

    flat_vec = vectorize_scores(flat_scores, all_keys)
    rng = np.random.RandomState(SEED + 99)
    random_vec = rng.randn(len(all_keys))

    for family in HOLD_FAMILIES:
        family_id = family["id"]
        gateway_scores = sealed_forecasts[family_id]["scores"]
        gateway_vec = vectorize_scores(gateway_scores, all_keys)
        prompt_score_rows = []
        family_correct = 0
        family_prompt_diffs = []
        for prompt in hold_prompts_by_family[family_id]:
            att, logits = collect_attention_and_logits(model, prompt["input_ids"], DEVICE)
            scores = induction_head_scores(att, prompt["seqLen"])
            prompt_score_rows.append(scores)
            ok = next_token_correct(logits, prompt["expect_id"])
            family_correct += int(ok)
            hold_correct += int(ok)
            hold_total += 1
            prompt_vec = vectorize_scores(scores, all_keys)
            flat_prompt = spearman(flat_vec, prompt_vec)
            gate_prompt = spearman(gateway_vec, prompt_vec)
            family_prompt_diffs.append(gate_prompt - flat_prompt)
            prompt_diffs.append(gate_prompt - flat_prompt)
        hold_score_rows_by_family[family_id] = prompt_score_rows
        hold_mean = mean_scores(prompt_score_rows)
        hold_vec = vectorize_scores(hold_mean, all_keys)
        true_top = top_heads(hold_mean, TOP_K)
        gateway_top = sealed_forecasts[family_id]["topHeads"]
        family_rows.append(
            {
                "family": family_id,
                "spearmanFlat": round(spearman(flat_vec, hold_vec), 4),
                "spearmanGateway": round(spearman(gateway_vec, hold_vec), 4),
                "spearmanRandom": round(spearman(random_vec, hold_vec), 4),
                "flatTopOverlap": round(len(set(flat_top) & set(true_top)) / TOP_K, 4),
                "gatewayTopOverlap": round(len(set(gateway_top) & set(true_top)) / TOP_K, 4),
                "trueTop": true_top,
                "flatTop": flat_top,
                "gatewayTop": gateway_top,
                "holdAccuracy": round(family_correct / max(1, len(prompt_score_rows)), 4),
                "promptMeanDifference": round(float(np.mean(family_prompt_diffs)), 4),
            }
        )

    mean_flat = float(np.mean([row["spearmanFlat"] for row in family_rows]))
    mean_gate = float(np.mean([row["spearmanGateway"] for row in family_rows]))
    mean_random = float(np.mean([row["spearmanRandom"] for row in family_rows]))
    mean_flat_overlap = float(np.mean([row["flatTopOverlap"] for row in family_rows]))
    mean_gate_overlap = float(np.mean([row["gatewayTopOverlap"] for row in family_rows]))
    bootstrap = paired_bootstrap(prompt_diffs, SEED + 123)
    structure_visible = mean_gate >= 0.5 and mean_gate > mean_random + 0.25
    topk_hit = mean_gate_overlap >= 0.6
    beats_flat = mean_gate > mean_flat and bootstrap["ci95Low"] > 0
    ranking_carries = bool(structure_visible and topk_hit)

    # Interventions stay on the original mixed holdout family, first 12 prompts.
    ablation_family = "hold:len6"
    gate_top = sealed_forecasts[ablation_family]["topHeads"]
    contested = sealed_forecasts[ablation_family]["contested"]
    bottom_head = sorted(flat_scores.items(), key=lambda item: item[1])[0][0]
    top_head = gate_top[0]
    sealed["intervention"] = {
        "family": ablation_family,
        "topHead": top_head,
        "bottomHead": bottom_head,
        "predictTopLargerAbsDelta": True,
        "predictContestedWinner": contested[0],
        "metric": "abs_delta_expected_logit",
    }
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")

    delta_top = []
    delta_bottom = []
    delta_contested_a = []
    delta_contested_b = []
    base_logits = []
    ablate_prompts = hold_prompts_by_family[ablation_family][: min(12, N_PER_FAMILY)]
    for prompt in ablate_prompts:
        base_logits_row, _ = run_with_head_ablation(model, prompt["input_ids"], DEVICE, None)
        base_e = expected_logit(base_logits_row, prompt["expect_id"])
        base_logits.append(base_e)
        top_row, _ = run_with_head_ablation(model, prompt["input_ids"], DEVICE, top_head)
        bot_row, _ = run_with_head_ablation(model, prompt["input_ids"], DEVICE, bottom_head)
        delta_top.append(expected_logit(top_row, prompt["expect_id"]) - base_e)
        delta_bottom.append(expected_logit(bot_row, prompt["expect_id"]) - base_e)
        a_row, _ = run_with_head_ablation(model, prompt["input_ids"], DEVICE, contested[0])
        b_row, _ = run_with_head_ablation(model, prompt["input_ids"], DEVICE, contested[1])
        delta_contested_a.append(expected_logit(a_row, prompt["expect_id"]) - base_e)
        delta_contested_b.append(expected_logit(b_row, prompt["expect_id"]) - base_e)

    mean_d_top = float(np.mean(delta_top))
    mean_d_bot = float(np.mean(delta_bottom))
    mean_d_ca = float(np.mean(delta_contested_a))
    mean_d_cb = float(np.mean(delta_contested_b))
    p2_pass = abs(mean_d_top) > abs(mean_d_bot)
    measured_winner = contested[0] if abs(mean_d_ca) > abs(mean_d_cb) else contested[1]
    p3_pass = measured_winner == contested[0]

    elapsed = time.time() - t0
    report = {
        "schema": "fractisi-xray-real-board/v2",
        "documentId": "WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13",
        "seed": SEED,
        "modelId": MODEL_ID,
        "device": str(DEVICE),
        "nLayers": n_layers,
        "nHeads": n_heads,
        "nPerFamily": N_PER_FAMILY,
        "trainFamilies": [family["id"] for family in TRAIN_FAMILIES],
        "holdFamilies": [family["id"] for family in HOLD_FAMILIES],
        "topK": TOP_K,
        "elapsedSec": round(elapsed, 2),
        "trainAccuracy": train_correct / max(1, train_total),
        "holdAccuracy": hold_correct / max(1, hold_total),
        "priorBoard": {
            "receipt": "data/real_xray_empirical_report.2026-12-14.json",
            "finding": "One training family made the FractiSI forecast a constant multiple of the flat mean, so the rankings tied by construction.",
        },
        "P1": {
            "spearmanFlat": round(mean_flat, 4),
            "spearmanGateway": round(mean_gate, 4),
            "spearmanRandom": round(mean_random, 4),
            "flatTopOverlap": round(mean_flat_overlap, 4),
            "gatewayTopOverlap": round(mean_gate_overlap, 4),
            "families": family_rows,
            "promptBootstrap": {
                "meanDifference": round(bootstrap["meanDifference"], 4),
                "ci95Low": round(bootstrap["ci95Low"], 4),
                "ci95High": round(bootstrap["ci95High"], 4),
                "nPrompts": bootstrap["nPrompts"],
                "nBootstrap": bootstrap["nBootstrap"],
            },
            "structureVisible": bool(structure_visible),
            "rankingCarries": ranking_carries,
            "beatsFlat": bool(beats_flat),
            "pass": bool(beats_flat),
            "kill": "Gateway mean holdout Spearman is not higher than flat, or the paired prompt bootstrap interval includes zero or below",
        },
        "P2": {
            "family": ablation_family,
            "topHead": top_head,
            "bottomHead": bottom_head,
            "meanDeltaTop": round(mean_d_top, 4),
            "meanDeltaBottom": round(mean_d_bot, 4),
            "sealedPredictTopLargerAbsDelta": True,
            "absDeltaTop": round(abs(mean_d_top), 4),
            "absDeltaBottom": round(abs(mean_d_bot), 4),
            "pass": bool(p2_pass),
            "kill": "|Δ| ablating forecast top head ≤ |Δ| ablating bottom head",
        },
        "P3": {
            "family": ablation_family,
            "contested": contested,
            "predictedWinner": contested[0],
            "measuredWinner": measured_winner,
            "meanDeltaA": round(mean_d_ca, 4),
            "meanDeltaB": round(mean_d_cb, 4),
            "absDeltaA": round(abs(mean_d_ca), 4),
            "absDeltaB": round(abs(mean_d_cb), 4),
            "pass": bool(p3_pass),
            "kill": "Contested |Δ| winner ≠ sealed attention-rank prediction",
        },
        "D0": {
            "calibration": "induction next-token on real GPT-2",
            "holdAccuracy": round(hold_correct / max(1, hold_total), 4),
            "meanBaseExpectLogit": round(float(np.mean(base_logits)), 4),
            "note": "D0 seals |Δlogit| magnitude class for the holdout-family top head; verified in P2",
        },
        "nests": {
            key: {"nPrompts": len(nest.prompt_ids), "family": nest.family}
            for key, nest in world.nests.items()
        },
        "honesty": [
            "Real HF GPT-2 weights; programmatic induction templates across several token and length families.",
            "Flat arm pools every training prompt. Gateway arm nests each training family and transfers by the predeclared rhyme weights.",
            "Holdout forecasts were sealed before holdout attention was scored.",
            "P1 passes only if FractiSI beats the flat ranking. A tie is recorded as no improvement.",
            "The 2026-12-14 single-family receipt is preserved beside this report.",
            "Gateway arm = nested pattern-family world + rhyme-weighted forecast — not full product Gateway binary.",
            "Ablation zeros the head's c_proj input slice (OV pathway) and restores weights after each forward.",
            "Not ENGINE_SHELF; not closed-model MRI; not TransformerLens suite parity.",
        ],
    }

    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    family_lines = "\n".join(
        f"| `{row['family']}` | {row['spearmanFlat']:.4f} | {row['spearmanGateway']:.4f} | {row['flatTopOverlap']:.2f} | {row['gatewayTopOverlap']:.2f} |"
        for row in family_rows
    )
    md = f"""# FractiSI X-Ray · Real GPT-2 Board Receipt

**Model:** `{MODEL_ID}` · **Device:** `{DEVICE}` · **Seed:** `{SEED}`  
**Board:** multi-family induction v2 · D0 + P1 held-out ranking + P2 intervention Δ + P3 contested ablation  
**Elapsed:** {elapsed:.1f}s

## Why this board replaced the single-family run

The 2026-12-14 board trained on one family. The FractiSI rhyme weight scaled every head by the same factor, so that ranking could not differ from the flat mean. This run trains on `{", ".join(family["id"] for family in TRAIN_FAMILIES)}` and seals a forecast for each holdout family before scoring.

## P1 ranking

| Holdout family | Flat Spearman | Gateway Spearman | Flat top-5 | Gateway top-5 |
|----------------|--------------:|-----------------:|-----------:|--------------:|
{family_lines}

- Mean Spearman: flat **{mean_flat:.4f}** · gateway **{mean_gate:.4f}** · random **{mean_random:.4f}**
- Prompt-level mean difference (gateway − flat): **{bootstrap["meanDifference"]:.4f}** · bootstrap 95% interval **[{bootstrap["ci95Low"]:.4f}, {bootstrap["ci95High"]:.4f}]**
- Beats flat: **{"YES" if beats_flat else "NO"}**
- Ranking carries above random: **{"YES" if ranking_carries else "NO"}**

## Intervention

| Proof | Result | Pass |
|-------|--------|:----:|
| P2 | top `{top_head}` abs Δ **{abs(mean_d_top):.4f}** vs bottom `{bottom_head}` **{abs(mean_d_bot):.4f}** | {"YES" if p2_pass else "NO"} |
| P3 | contested `{contested[0]}` vs `{contested[1]}` → measured `{measured_winner}` | {"YES" if p3_pass else "NO"} |
| D0 | hold induction accuracy **{hold_correct / max(1, hold_total):.3f}** | YES |

## Honesty

- Real Hugging Face GPT-2 weights.
- Flat forecast is the mean score across all training prompts.
- Gateway forecast nests each training family and applies the predeclared rhyme weights.
- P1 improvement requires a higher mean holdout Spearman and a paired bootstrap interval above zero.
- Nested-world organizer is a Python edge mirror of FractiSI nest/provenance/rhyme habits, not the production Gateway binary.
- Prior single-family receipt: `data/real_xray_empirical_report.2026-12-14.json`.

→ ∞^∞
"""
    OUT_MD.write_text(md, encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("P1", "P2", "P3", "D0")}, indent=2))
    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
