#!/usr/bin/env python3
"""
Visibility-beyond-today board.

Question: on real GPT-2 text, where can we see the causal head map beyond
today's usual views?

Today's views, fixed before scoring:
  attention   — previous-token attention on the current window, no ablation
  ablation    — zero every head on the current window; this is ground truth
  flat        — mean causal map from earlier windows, carried forward

A sealed forecast sees beyond today's cheap view when it predicts the later
causal map better than that window's attention ranking, and the paired
bootstrap interval for the difference stays above zero.

FractiSI adds visibility only when it beats the flat carry-forward under the
same rule. A tie is not added visibility.

The holdout windows come from the second half of the novel, so the forecast
has to travel past the chapters used for training.

Partial observation: half the holdout heads stay hidden. Reconstruction is
scored only on those hidden heads.

Real data: openai-community/gpt2 and Pride and Prejudice, Project Gutenberg 1342.
"""
from __future__ import annotations

import importlib.util
import json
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

OUT_JSON = ROOT / "data" / "visibility_report.json"
OUT_MD = ROOT / "data" / "visibility_report.md"
SEAL_JSON = ROOT / "data" / "sealed_visibility_forecasts.json"
MAPS_JSON = ROOT / "data" / "visibility_maps.json"

SEED = board.SEED
N_PER_FAMILY = 16
HIDDEN_HEADS = 72
LAYER_BANDS = (("early", range(0, 4)), ("middle", range(4, 8)), ("late", range(8, 12)))


def split_shift(windows: list[dict[str, Any]], n_per_family: int) -> dict[str, list[dict[str, Any]]]:
    """Train on the opening windows. Hold out windows from the second half."""
    half = len(windows) // 2
    early = windows[:half]
    late = windows[half:]
    train = []
    hold = []
    for family in board.FAMILIES:
        early_family = [row for row in early if row["family"] == family]
        late_family = [row for row in late if row["family"] == family]
        if len(early_family) < n_per_family or len(late_family) < n_per_family:
            raise RuntimeError(f"not enough {family} windows for the chapter shift")
        for index, row in enumerate(early_family[:n_per_family]):
            train.append({**row, "id": f"train-{family}-{index:03d}", "split": "train"})
        for index, row in enumerate(late_family[:n_per_family]):
            hold.append({**row, "id": f"hold-{family}-{index:03d}", "split": "hold"})
    return {"train": train, "hold": hold}


def hidden_mask(keys: list[str], seed: int) -> list[str]:
    rng = np.random.RandomState(seed)
    chosen = rng.choice(len(keys), size=HIDDEN_HEADS, replace=False)
    return [keys[index] for index in sorted(chosen.tolist())]


def hidden_spearman(forecast: dict[str, float], truth: dict[str, float], hidden: list[str]) -> float:
    left = np.array([forecast[head] for head in hidden], dtype=np.float64)
    right = np.array([truth[head] for head in hidden], dtype=np.float64)
    return board.spearman(left, right)


def band_keys(keys: list[str], layers: range) -> list[str]:
    wanted = {f"L{layer}H{head}" for layer in layers for head in range(12)}
    return [key for key in keys if key in wanted]


def band_spearman(left: dict[str, float], right: dict[str, float], keys: list[str], layers: range) -> float:
    selected = band_keys(keys, layers)
    return board.spearman(board.vectorize(left, selected), board.vectorize(right, selected))


def beats(mean_diff: float, ci_low: float) -> bool:
    return mean_diff > 0 and ci_low > 0


def measure_window(model, row: dict[str, Any], keys: list[str]) -> dict[str, Any]:
    token_ids = row["tokenIds"]
    input_ids = token_ids[:-1]
    target_id = int(token_ids[-1])
    att = board.forward_attention(model, input_ids, board.DEVICE)
    attention = board.previous_token_attention(att)
    absolute, _signed, base_logit, predicted = board.causal_map(
        model, input_ids, target_id, board.DEVICE, keys
    )
    return {
        "attention": attention,
        "causal": absolute,
        "baseLogit": base_logit,
        "modelCorrect": predicted == target_id,
        "targetToken": row["targetToken"],
    }


def main() -> int:
    board.set_seed(SEED)
    if board.sha256_file(board.SOURCE) != board.SOURCE_SHA256:
        raise RuntimeError("source checksum mismatch")

    print(f"loading {board.MODEL_ID} on {board.DEVICE}…")
    tokenizer = AutoTokenizer.from_pretrained(board.MODEL_ID)
    tokenizer.model_max_length = 10**9
    model = AutoModelForCausalLM.from_pretrained(board.MODEL_ID, attn_implementation="eager")
    model.to(board.DEVICE)
    model.eval()
    keys = [f"L{layer}H{head}" for layer in range(model.config.n_layer) for head in range(model.config.n_head)]

    windows = board.extract_windows(board.SOURCE.read_text(encoding="utf-8"), tokenizer)
    split = split_shift(windows, N_PER_FAMILY)
    for row in split["train"] + split["hold"]:
        row["targetToken"] = tokenizer.decode([row["tokenIds"][-1]])

    t0 = time.time()
    world = board.FractiSIWorld()
    train_causal = []
    train_rows = []
    print(f"measuring {len(split['train'])} opening windows…")
    for index, row in enumerate(split["train"], start=1):
        measured = measure_window(model, row, keys)
        world.ingest(row["family"], row["id"], measured["causal"])
        train_causal.append(measured["causal"])
        train_rows.append({"id": row["id"], "family": row["family"], **measured})
        print(f"  train {index}/{len(split['train'])} {row['id']}")
    world.finalize()
    flat_scores = board.mean_scores(train_causal)

    sealed_forecasts = {}
    masks = {}
    for family in board.FAMILIES:
        ranked = world.forecast_ranking(family)
        sealed_forecasts[family] = {
            "topHeads": [head for head, _ in ranked[: board.TOP_K]],
            "scores": {head: float(score) for head, score in ranked},
        }
    for index, row in enumerate(split["hold"]):
        masks[row["id"]] = hidden_mask(keys, SEED + 1000 + index)

    sealed = {
        "sealedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "board": "visibility-beyond-today-v1",
        "question": "Where can we see the GPT-2 causal head map beyond today's attention view?",
        "modelId": board.MODEL_ID,
        "seed": SEED,
        "trainRule": "first 16 narration and first 16 dialogue windows from the opening half",
        "holdRule": "first 16 narration and first 16 dialogue windows from the second half",
        "flatScores": {head: float(flat_scores[head]) for head in keys},
        "forecasts": sealed_forecasts,
        "hiddenMasks": masks,
        "holdoutMeasured": False,
    }
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")
    print(f"sealed forecasts → {SEAL_JSON}")

    flat_vec = board.vectorize(flat_scores, keys)
    window_rows = []
    maps = []
    diffs_flat_attention = []
    diffs_gate_attention = []
    diffs_gate_flat = []
    recon_gate_mean = []
    recon_gate_attention = []
    recon_mean_attention = []

    print(f"measuring {len(split['hold'])} later windows…")
    for index, row in enumerate(split["hold"], start=1):
        measured = measure_window(model, row, keys)
        causal = measured["causal"]
        attention = measured["attention"]
        gateway = sealed_forecasts[row["family"]]["scores"]
        causal_vec = board.vectorize(causal, keys)
        attention_spear = board.spearman(board.vectorize(attention, keys), causal_vec)
        flat_spear = board.spearman(flat_vec, causal_vec)
        gate_spear = board.spearman(board.vectorize(gateway, keys), causal_vec)
        hidden = masks[row["id"]]
        mean_recon = hidden_spearman(flat_scores, causal, hidden)
        attention_recon = hidden_spearman(attention, causal, hidden)
        gate_recon = hidden_spearman(gateway, causal, hidden)
        diffs_flat_attention.append(flat_spear - attention_spear)
        diffs_gate_attention.append(gate_spear - attention_spear)
        diffs_gate_flat.append(gate_spear - flat_spear)
        recon_gate_mean.append(gate_recon - mean_recon)
        recon_gate_attention.append(gate_recon - attention_recon)
        recon_mean_attention.append(mean_recon - attention_recon)
        bands = {}
        for name, layers in LAYER_BANDS:
            bands[name] = {
                "attention": round(band_spearman(attention, causal, keys, layers), 4),
                "flat": round(band_spearman(flat_scores, causal, keys, layers), 4),
                "gateway": round(band_spearman(gateway, causal, keys, layers), 4),
            }
        window_rows.append(
            {
                "id": row["id"],
                "family": row["family"],
                "offset": row["offset"],
                "text": row["text"],
                "targetToken": row["targetToken"],
                "modelCorrect": measured["modelCorrect"],
                "spearmanAttention": round(attention_spear, 4),
                "spearmanFlat": round(flat_spear, 4),
                "spearmanGateway": round(gate_spear, 4),
                "hiddenMeanFill": round(mean_recon, 4),
                "hiddenAttentionFill": round(attention_recon, 4),
                "hiddenGatewayFill": round(gate_recon, 4),
                "topCausalHeads": board.top_heads(causal, board.TOP_K),
                "topAttentionHeads": board.top_heads(attention, board.TOP_K),
                "bands": bands,
            }
        )
        maps.append(
            {
                "id": row["id"],
                "attention": {head: round(attention[head], 6) for head in keys},
                "causal": {head: round(causal[head], 6) for head in keys},
            }
        )
        print(f"  hold {index}/{len(split['hold'])} {row['id']}")

    def summarize(values: list[float], seed: int) -> dict[str, float]:
        boot = board.paired_bootstrap(values, seed)
        return {
            "meanDifference": round(boot["meanDifference"], 4),
            "ci95Low": round(boot["ci95Low"], 4),
            "ci95High": round(boot["ci95High"], 4),
            "nWindows": boot["nWindows"],
            "beats": beats(boot["meanDifference"], boot["ci95Low"]),
        }

    mean_attention = float(np.mean([row["spearmanAttention"] for row in window_rows]))
    mean_flat = float(np.mean([row["spearmanFlat"] for row in window_rows]))
    mean_gate = float(np.mean([row["spearmanGateway"] for row in window_rows]))
    mean_hidden_mean = float(np.mean([row["hiddenMeanFill"] for row in window_rows]))
    mean_hidden_attention = float(np.mean([row["hiddenAttentionFill"] for row in window_rows]))
    mean_hidden_gate = float(np.mean([row["hiddenGatewayFill"] for row in window_rows]))
    weak_attention = [row for row in window_rows if row["spearmanAttention"] < 0.3]

    family_rows = []
    for family in board.FAMILIES:
        rows = [row for row in window_rows if row["family"] == family]
        family_rows.append(
            {
                "family": family,
                "spearmanAttention": round(float(np.mean([row["spearmanAttention"] for row in rows])), 4),
                "spearmanFlat": round(float(np.mean([row["spearmanFlat"] for row in rows])), 4),
                "spearmanGateway": round(float(np.mean([row["spearmanGateway"] for row in rows])), 4),
                "hiddenMeanFill": round(float(np.mean([row["hiddenMeanFill"] for row in rows])), 4),
                "hiddenGatewayFill": round(float(np.mean([row["hiddenGatewayFill"] for row in rows])), 4),
            }
        )

    band_rows = []
    for name, _layers in LAYER_BANDS:
        band_rows.append(
            {
                "band": name,
                "attention": round(float(np.mean([row["bands"][name]["attention"] for row in window_rows])), 4),
                "flat": round(float(np.mean([row["bands"][name]["flat"] for row in window_rows])), 4),
                "gateway": round(float(np.mean([row["bands"][name]["gateway"] for row in window_rows])), 4),
            }
        )

    flat_beyond_attention = summarize(diffs_flat_attention, SEED + 11)
    gate_beyond_attention = summarize(diffs_gate_attention, SEED + 12)
    gate_beyond_flat = summarize(diffs_gate_flat, SEED + 13)
    recon_beyond_mean = summarize(recon_gate_mean, SEED + 14)
    recon_beyond_attention = summarize(recon_gate_attention, SEED + 15)
    mean_beyond_attention = summarize(recon_mean_attention, SEED + 16)

    sealed["holdoutMeasured"] = True
    sealed["measuredAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")
    MAPS_JSON.write_text(json.dumps({"holdout": maps}, indent=2), encoding="utf-8")

    elapsed = time.time() - t0
    report = {
        "schema": "fractisi-visibility-board/v1",
        "documentId": "WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13",
        "question": "Where do we have visibility beyond today's views of GPT-2?",
        "seed": SEED,
        "modelId": board.MODEL_ID,
        "device": str(board.DEVICE),
        "nTrain": len(split["train"]),
        "nHold": len(split["hold"]),
        "nPerFamily": N_PER_FAMILY,
        "hiddenHeads": HIDDEN_HEADS,
        "elapsedSec": round(elapsed, 2),
        "holdNextTokenAccuracy": round(
            sum(row["modelCorrect"] for row in window_rows) / max(1, len(window_rows)), 4
        ),
        "today": {
            "attentionSpearman": round(mean_attention, 4),
            "note": "Attention is read on the later window itself. Ablation of that window is the ground truth, not a forecast.",
        },
        "forecast": {
            "flatSpearman": round(mean_flat, 4),
            "gatewaySpearman": round(mean_gate, 4),
            "flatBeyondAttention": flat_beyond_attention,
            "gatewayBeyondAttention": gate_beyond_attention,
            "gatewayBeyondFlat": gate_beyond_flat,
        },
        "reconstruction": {
            "meanFillSpearman": round(mean_hidden_mean, 4),
            "attentionFillSpearman": round(mean_hidden_attention, 4),
            "gatewayFillSpearman": round(mean_hidden_gate, 4),
            "gatewayBeyondMeanFill": recon_beyond_mean,
            "gatewayBeyondAttentionFill": recon_beyond_attention,
            "meanFillBeyondAttentionFill": mean_beyond_attention,
        },
        "where": {
            "families": family_rows,
            "layerBands": band_rows,
            "weakAttentionWindows": len(weak_attention),
            "weakAttentionMean": {
                "attention": round(float(np.mean([row["spearmanAttention"] for row in weak_attention])), 4)
                if weak_attention
                else None,
                "flat": round(float(np.mean([row["spearmanFlat"] for row in weak_attention])), 4)
                if weak_attention
                else None,
                "gateway": round(float(np.mean([row["spearmanGateway"] for row in weak_attention])), 4)
                if weak_attention
                else None,
            },
        },
        "windows": window_rows,
        "priorBoard": {
            "receipt": "data/see_inside_report.json",
            "finding": "On nearby windows, flat causal Spearman was 0.8088 and FractiSI was 0.8085. That board did not compare either forecast with the later window's own attention ranking, and it did not hide heads.",
        },
        "honesty": [
            "Training windows come from the opening half of the novel. Holdout windows come from the second half.",
            "Forecasts and hidden-head masks were sealed before later windows were measured.",
            "Attention on the later window is today's cheap view. It is not a causal measurement.",
            "Seeing beyond attention requires a higher Spearman than attention and a bootstrap interval above zero.",
            "FractiSI adds visibility only when it beats the flat carry-forward under the same rule.",
            "Reconstruction is scored only on the 72 heads hidden for that window.",
            "Not a closed-model result.",
        ],
    }
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    family_lines = "\n".join(
        f"| `{row['family']}` | {row['spearmanAttention']:.4f} | {row['spearmanFlat']:.4f} | {row['spearmanGateway']:.4f} | {row['hiddenMeanFill']:.4f} | {row['hiddenGatewayFill']:.4f} |"
        for row in family_rows
    )
    band_lines = "\n".join(
        f"| {row['band']} | {row['attention']:.4f} | {row['flat']:.4f} | {row['gateway']:.4f} |"
        for row in band_rows
    )
    md = f"""# Visibility beyond today · GPT-2

**Question:** Where do we have visibility beyond today's views of GPT-2?  
**Model:** `{board.MODEL_ID}` · **Seed:** `{SEED}` · **Elapsed:** {elapsed:.1f}s

Training used 32 opening windows. Holdout used 32 windows from the second half of *Pride and Prejudice*. Forecasts and hidden-head masks were sealed first.

## Forecast of the later causal map

| View | Mean Spearman with the later causal map |
|---|---:|
| Today's attention on the later window | {mean_attention:.4f} |
| Flat carry-forward of earlier ablations | {mean_flat:.4f} |
| FractiSI carry-forward | {mean_gate:.4f} |

- Flat minus attention: **{flat_beyond_attention["meanDifference"]:.4f}** · interval **[{flat_beyond_attention["ci95Low"]:.4f}, {flat_beyond_attention["ci95High"]:.4f}]** · beyond attention: **{"YES" if flat_beyond_attention["beats"] else "NO"}**
- FractiSI minus attention: **{gate_beyond_attention["meanDifference"]:.4f}** · interval **[{gate_beyond_attention["ci95Low"]:.4f}, {gate_beyond_attention["ci95High"]:.4f}]** · beyond attention: **{"YES" if gate_beyond_attention["beats"] else "NO"}**
- FractiSI minus flat: **{gate_beyond_flat["meanDifference"]:.4f}** · interval **[{gate_beyond_flat["ci95Low"]:.4f}, {gate_beyond_flat["ci95High"]:.4f}]** · FractiSI adds: **{"YES" if gate_beyond_flat["beats"] else "NO"}**

## Hidden-head reconstruction

Half of each later window's heads stayed hidden. Scores below use only those hidden heads.

| Fill | Mean Spearman on hidden heads |
|---|---:|
| Historical mean | {mean_hidden_mean:.4f} |
| Later-window attention | {mean_hidden_attention:.4f} |
| FractiSI forecast | {mean_hidden_gate:.4f} |

- FractiSI minus historical mean: **{recon_beyond_mean["meanDifference"]:.4f}** · interval **[{recon_beyond_mean["ci95Low"]:.4f}, {recon_beyond_mean["ci95High"]:.4f}]** · adds: **{"YES" if recon_beyond_mean["beats"] else "NO"}**

## Where the views differ

| Family | Attention | Flat | FractiSI | Hidden mean | Hidden FractiSI |
|---|---:|---:|---:|---:|---:|
{family_lines}

| Layers | Attention | Flat | FractiSI |
|---|---:|---:|---:|
{band_lines}

Windows where attention Spearman was below 0.3: **{len(weak_attention)}** of {len(window_rows)}.

→ ∞^∞
"""
    OUT_MD.write_text(md, encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("today", "forecast", "reconstruction", "where")}, indent=2))
    print(f"wrote {OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
