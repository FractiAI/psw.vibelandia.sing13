#!/usr/bin/env python3
"""
FractiSI see-inside board.

Question: can FractiSI see better inside GPT-2 than a flat reading of the
same measurements?

Real data:
  - official Hugging Face weights openai-community/gpt2
  - running text from Jane Austen's Pride and Prejudice (Project Gutenberg 1342)

Seeing inside, on this board, means naming which attention heads change the
logit of the book's next token when that head is zeroed. Attention is recorded
as a second view. The primary score is the causal map.

Arms, sealed from training windows before holdout windows are measured:
  flat     — mean causal map across every training window
  gateway  — one nest per window family, transferred by a predeclared rhyme

FractiSI is scored as seeing better only when its mean holdout Spearman is
higher than flat and the paired window-level bootstrap interval stays above
zero. A tie is not an improvement.

Honesty: open GPT-2 weights and public-domain running text. Not a closed-model
MRI, not TransformerLens feature parity, not ENGINE_SHELF.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source" / "pg1342.txt"
LEDGER = ROOT / "data" / "pride_and_prejudice_windows.json"
OUT_JSON = ROOT / "data" / "see_inside_report.json"
OUT_MD = ROOT / "data" / "see_inside_report.md"
SEAL_JSON = ROOT / "data" / "sealed_see_inside_forecasts.json"

SEED = int(os.environ.get("XRAY_SEED", "20261221"))
MODEL_ID = os.environ.get("XRAY_MODEL", "openai-community/gpt2")
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
N_PER_FAMILY = int(os.environ.get("XRAY_N_PER_FAMILY", "12"))
TOP_K = int(os.environ.get("XRAY_TOP_K", "5"))
BOOTSTRAP_N = 2000
SOURCE_SHA256 = "81300b79e8a8d65ac530a97578417d06137e3bbc90622a10a65e5036183d2500"
FAMILIES = ("narration", "dialogue")
WINDOW = 32


def set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra = np.argsort(np.argsort(-a)).astype(np.float64)
    rb = np.argsort(np.argsort(-b)).astype(np.float64)
    ra -= ra.mean()
    rb -= rb.mean()
    denom = np.sqrt((ra * ra).sum() * (rb * rb).sum())
    if denom < 1e-12:
        return 0.0
    return float((ra * rb).sum() / denom)


def window_family(text: str) -> str:
    if any(mark in text for mark in ('"', "“", "”")):
        return "dialogue"
    return "narration"


def rhyme_weight(train_family: str, hold_family: str) -> float:
    """Same window family: 1.0. The other family: 0.45."""
    return 1.0 if train_family == hold_family else 0.45


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def extract_windows(text: str, tokenizer) -> list[dict[str, Any]]:
    """Cut the novel into non-overlapping 32-token windows of running text."""
    start = text.find("It is a truth universally acknowledged")
    end = text.find("*** END OF THE PROJECT GUTENBERG")
    if start < 0 or end < 0 or end <= start:
        raise RuntimeError("Pride and Prejudice body markers were not found")
    body = text[start:end]
    body = re.sub(r"\[Illustration[^\]]*\]", " ", body)
    body = " ".join(body.split())
    token_ids = tokenizer.encode(body, add_special_tokens=False)
    windows: list[dict[str, Any]] = []
    for offset in range(0, len(token_ids) - WINDOW, WINDOW):
        piece_ids = token_ids[offset : offset + WINDOW]
        piece = tokenizer.decode(piece_ids)
        windows.append(
            {
                "text": piece,
                "family": window_family(piece),
                "nTokens": len(piece_ids),
                "tokenIds": piece_ids,
                "offset": offset,
            }
        )
    return windows


def split_ledger(kept: list[dict[str, Any]], n_per_family: int) -> dict[str, list[dict[str, Any]]]:
    """Earlier windows train. The next windows of each family are held out."""
    need = n_per_family * 2
    buckets = {family: [] for family in FAMILIES}
    for row in kept:
        buckets[row["family"]].append(row)
    for family in FAMILIES:
        if len(buckets[family]) < need:
            raise RuntimeError(f"not enough {family} windows: {len(buckets[family])} < {need}")
    train = []
    hold = []
    for family in FAMILIES:
        chosen = buckets[family][:need]
        for index, row in enumerate(chosen[:n_per_family]):
            train.append({**row, "id": f"train-{family}-{index:03d}", "split": "train"})
        for index, row in enumerate(chosen[n_per_family:]):
            hold.append({**row, "id": f"hold-{family}-{index:03d}", "split": "hold"})
    return {"train": train, "hold": hold}


@dataclass
class Nest:
    family: str
    window_ids: list[str] = field(default_factory=list)
    head_scores: dict[str, float] = field(default_factory=dict)


@dataclass
class FractiSIWorld:
    nests: dict[str, Nest] = field(default_factory=dict)

    def ensure_nest(self, family: str) -> Nest:
        if family not in self.nests:
            self.nests[family] = Nest(family=family)
        return self.nests[family]

    def ingest(self, family: str, window_id: str, scores: dict[str, float]) -> None:
        nest = self.ensure_nest(family)
        nest.window_ids.append(window_id)
        for hid, score in scores.items():
            nest.head_scores[hid] = nest.head_scores.get(hid, 0.0) + float(score)

    def finalize(self) -> None:
        for nest in self.nests.values():
            n = max(1, len(nest.window_ids))
            nest.head_scores = {key: value / n for key, value in nest.head_scores.items()}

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


def vectorize(score_map: dict[str, float], keys: list[str]) -> np.ndarray:
    return np.array([score_map.get(key, 0.0) for key in keys], dtype=np.float64)


def mean_scores(rows: list[dict[str, float]]) -> dict[str, float]:
    acc: dict[str, float] = defaultdict(float)
    for row in rows:
        for key, value in row.items():
            acc[key] += value
    n = max(1, len(rows))
    return {key: value / n for key, value in acc.items()}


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
        "nWindows": int(len(arr)),
        "nBootstrap": int(n),
    }


def head_slice(model, head_id: str) -> tuple[Any, int, int]:
    layer_s, head_s = head_id[1:].split("H")
    layer_i, head_i = int(layer_s), int(head_s)
    attn_mod = model.transformer.h[layer_i].attn
    head_dim = model.config.n_embd // model.config.n_head
    start = head_i * head_dim
    end = (head_i + 1) * head_dim
    return attn_mod, start, end


@torch.no_grad()
def forward_last_logits(model, input_ids: list[int], device, ablate: str | None = None) -> torch.Tensor:
    saved = None
    attn_mod = None
    start = end = 0
    if ablate:
        attn_mod, start, end = head_slice(model, ablate)
        saved = attn_mod.c_proj.weight.data[start:end].clone()
        attn_mod.c_proj.weight.data[start:end] = 0
    try:
        x = torch.tensor([input_ids], dtype=torch.long, device=device)
        out = model(x, use_cache=False)
        return out.logits[0, -1].detach().cpu()
    finally:
        if saved is not None and attn_mod is not None:
            attn_mod.c_proj.weight.data[start:end] = saved


@torch.no_grad()
def forward_attention(model, input_ids: list[int], device) -> torch.Tensor:
    x = torch.tensor([input_ids], dtype=torch.long, device=device)
    out = model(x, output_attentions=True, use_cache=False)
    return torch.stack([layer[0].detach().cpu() for layer in out.attentions], dim=0)


def previous_token_attention(att: torch.Tensor) -> dict[str, float]:
    """Attention from the last position to the immediately previous token."""
    scores = {}
    n_layers, n_heads, seq, _ = att.shape
    if seq < 2:
        raise RuntimeError("window is too short for previous-token attention")
    for layer in range(n_layers):
        for head in range(n_heads):
            scores[f"L{layer}H{head}"] = float(att[layer, head, -1, -2].item())
    return scores


def causal_map(model, input_ids: list[int], target_id: int, device, keys: list[str]) -> tuple[dict[str, float], dict[str, float], float, int]:
    base = forward_last_logits(model, input_ids, device, None)
    base_logit = float(base[target_id].item())
    predicted = int(base.argmax().item())
    absolute = {}
    signed = {}
    for head in keys:
        ablated = forward_last_logits(model, input_ids, device, head)
        delta = float(ablated[target_id].item()) - base_logit
        signed[head] = delta
        absolute[head] = abs(delta)
    return absolute, signed, base_logit, predicted


def concentration(score_map: dict[str, float], top_k: int) -> float:
    values = sorted(score_map.values(), reverse=True)
    total = float(sum(values))
    if total <= 0:
        return 0.0
    return float(sum(values[:top_k]) / total)


def public_window(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "split": row["split"],
        "family": row["family"],
        "text": row["text"],
        "nTokens": row["nTokens"],
        "offset": row["offset"],
        "targetToken": row["targetToken"],
    }


def punctuation_share(rows: list[dict[str, Any]]) -> float:
    marks = {".", ",", ";", ":", "?", "!", '"', "“", "”", "-", "--"}
    hits = sum(1 for row in rows if row["targetToken"].strip() in marks)
    return hits / max(1, len(rows))


def main() -> int:
    set_seed(SEED)
    if sha256_file(SOURCE) != SOURCE_SHA256:
        raise RuntimeError(f"source checksum mismatch for {SOURCE}")

    print(f"loading {MODEL_ID} on {DEVICE}…")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, attn_implementation="eager")
    model.to(DEVICE)
    model.eval()
    n_layers = model.config.n_layer
    n_heads = model.config.n_head
    keys = [f"L{layer}H{head}" for layer in range(n_layers) for head in range(n_heads)]

    source_text = SOURCE.read_text(encoding="utf-8")
    kept = extract_windows(source_text, tokenizer)
    split = split_ledger(kept, N_PER_FAMILY)
    for row in split["train"] + split["hold"]:
        row["targetToken"] = tokenizer.decode([row["tokenIds"][-1]])
        row["inputIds"] = row["tokenIds"][:-1]
        row["targetId"] = int(row["tokenIds"][-1])

    ledger = {
        "source": "Project Gutenberg ebook 1342, Pride and Prejudice, Jane Austen",
        "sourceFile": "data/source/pg1342.txt",
        "sourceSha256": SOURCE_SHA256,
        "extraction": {
            "start": "It is a truth universally acknowledged",
            "windowTokens": WINDOW,
            "stride": WINDOW,
            "familyRule": "dialogue if the window contains a quotation mark, otherwise narration",
            "splitRule": "first N windows of each family train; the next N of each family are held out",
            "nPerFamily": N_PER_FAMILY,
            "tokenizer": MODEL_ID,
        },
        "keptWindowCount": len(kept),
        "train": [public_window(row) for row in split["train"]],
        "hold": [public_window(row) for row in split["hold"]],
    }
    LEDGER.write_text(json.dumps(ledger, indent=2), encoding="utf-8")

    t0 = time.time()
    world = FractiSIWorld()
    train_causal_rows: list[dict[str, float]] = []
    train_attention_rows: list[dict[str, float]] = []
    train_correct = 0

    print(f"measuring {len(split['train'])} training windows…")
    for index, row in enumerate(split["train"], start=1):
        att = forward_attention(model, row["inputIds"], DEVICE)
        attention = previous_token_attention(att)
        absolute, _signed, _base, predicted = causal_map(
            model, row["inputIds"], row["targetId"], DEVICE, keys
        )
        world.ingest(row["family"], row["id"], absolute)
        train_causal_rows.append(absolute)
        train_attention_rows.append(attention)
        train_correct += int(predicted == row["targetId"])
        print(f"  train {index}/{len(split['train'])} {row['id']}")
    world.finalize()

    flat_scores = mean_scores(train_causal_rows)
    flat_attention = mean_scores(train_attention_rows)
    flat_top = top_heads(flat_scores, TOP_K)

    sealed_forecasts = {}
    for family in FAMILIES:
        ranked = world.forecast_ranking(family)
        sealed_forecasts[family] = {
            "topHeads": [head for head, _ in ranked[:TOP_K]],
            "scores": {head: float(score) for head, score in ranked},
            "rhymeWeights": {train_family: rhyme_weight(train_family, family) for train_family in FAMILIES},
        }

    sealed = {
        "sealedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "board": "see-inside-pride-and-prejudice-windows-v1",
        "question": "Can FractiSI see better inside GPT-2 than a flat reading of the same causal measurements?",
        "modelId": MODEL_ID,
        "seed": SEED,
        "topK": TOP_K,
        "target": "absolute change in the book's next-token logit after zeroing one head",
        "flatTopHeads": flat_top,
        "flatScores": {head: float(flat_scores[head]) for head in keys},
        "forecasts": sealed_forecasts,
        "holdoutMeasured": False,
    }
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")
    print(f"sealed forecasts → {SEAL_JSON}")

    flat_vec = vectorize(flat_scores, keys)
    attention_vec = vectorize(flat_attention, keys)
    rng = np.random.RandomState(SEED + 99)
    random_vec = rng.randn(len(keys))

    hold_by_family: dict[str, list[dict[str, float]]] = {family: [] for family in FAMILIES}
    hold_attention_by_family: dict[str, list[dict[str, float]]] = {family: [] for family in FAMILIES}
    window_rows = []
    window_diffs: list[float] = []
    hold_correct = 0

    print(f"measuring {len(split['hold'])} holdout windows…")
    for index, row in enumerate(split["hold"], start=1):
        att = forward_attention(model, row["inputIds"], DEVICE)
        attention = previous_token_attention(att)
        absolute, signed, base_logit, predicted = causal_map(
            model, row["inputIds"], row["targetId"], DEVICE, keys
        )
        hold_by_family[row["family"]].append(absolute)
        hold_attention_by_family[row["family"]].append(attention)
        hold_correct += int(predicted == row["targetId"])
        measured = vectorize(absolute, keys)
        gateway_vec = vectorize(sealed_forecasts[row["family"]]["scores"], keys)
        flat_spear = spearman(flat_vec, measured)
        gate_spear = spearman(gateway_vec, measured)
        window_diffs.append(gate_spear - flat_spear)
        window_rows.append(
            {
                "id": row["id"],
                "family": row["family"],
                "text": row["text"],
                "targetToken": row["targetToken"],
                "modelCorrect": predicted == row["targetId"],
                "baseLogit": round(base_logit, 4),
                "spearmanFlat": round(flat_spear, 4),
                "spearmanGateway": round(gate_spear, 4),
                "topCausalHeads": top_heads(absolute, TOP_K),
                "topCausalDelta": round(max(absolute.values()), 4),
                "signedDeltaOfTopCausal": round(signed[top_heads(absolute, 1)[0]], 4),
            }
        )
        print(f"  hold {index}/{len(split['hold'])} {row['id']}")

    family_rows = []
    for family in FAMILIES:
        hold_mean = mean_scores(hold_by_family[family])
        hold_vec = vectorize(hold_mean, keys)
        gateway_scores = sealed_forecasts[family]["scores"]
        gateway_vec = vectorize(gateway_scores, keys)
        true_top = top_heads(hold_mean, TOP_K)
        gateway_top = sealed_forecasts[family]["topHeads"]
        family_rows.append(
            {
                "family": family,
                "spearmanFlat": round(spearman(flat_vec, hold_vec), 4),
                "spearmanGateway": round(spearman(gateway_vec, hold_vec), 4),
                "spearmanRandom": round(spearman(random_vec, hold_vec), 4),
                "flatTopOverlap": round(len(set(flat_top) & set(true_top)) / TOP_K, 4),
                "gatewayTopOverlap": round(len(set(gateway_top) & set(true_top)) / TOP_K, 4),
                "trueTop": true_top,
                "flatTop": flat_top,
                "gatewayTop": gateway_top,
                "top5CausalShare": round(concentration(hold_mean, TOP_K), 4),
                "attentionVersusCausalSpearman": round(
                    spearman(vectorize(mean_scores(hold_attention_by_family[family]), keys), hold_vec),
                    4,
                ),
            }
        )

    narration_mean = vectorize(mean_scores(hold_by_family["narration"]), keys)
    dialogue_mean = vectorize(mean_scores(hold_by_family["dialogue"]), keys)
    family_agreement = spearman(narration_mean, dialogue_mean)
    hold_all = [row for family in FAMILIES for row in hold_by_family[family]]
    hold_mean_all = mean_scores(hold_all)
    hold_attention_all = mean_scores(
        [row for family in FAMILIES for row in hold_attention_by_family[family]]
    )

    mean_flat = float(np.mean([row["spearmanFlat"] for row in family_rows]))
    mean_gate = float(np.mean([row["spearmanGateway"] for row in family_rows]))
    mean_random = float(np.mean([row["spearmanRandom"] for row in family_rows]))
    bootstrap = paired_bootstrap(window_diffs, SEED + 123)
    beats_flat = mean_gate > mean_flat and bootstrap["ci95Low"] > 0
    structure_visible = mean_flat >= 0.5 and mean_flat > mean_random + 0.25
    attention_causal = spearman(vectorize(hold_attention_all, keys), vectorize(hold_mean_all, keys))

    sealed["holdoutMeasured"] = True
    sealed["measuredAt"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")

    elapsed = time.time() - t0
    report = {
        "schema": "fractisi-see-inside-board/v1",
        "documentId": "WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13",
        "question": "Can we see better inside an AI model using FractiSI?",
        "seed": SEED,
        "modelId": MODEL_ID,
        "modelSnapshot": "607a30d783dfa663caf39e06633721c8d4cfcd7e",
        "device": str(DEVICE),
        "nLayers": n_layers,
        "nHeads": n_heads,
        "nParameters": int(sum(parameter.numel() for parameter in model.parameters())),
        "sourceSha256": SOURCE_SHA256,
        "nPerFamily": N_PER_FAMILY,
        "nTrain": len(split["train"]),
        "nHold": len(split["hold"]),
        "windowTokens": WINDOW,
        "holdTargetPunctuationShare": round(punctuation_share(split["hold"]), 4),
        "topK": TOP_K,
        "elapsedSec": round(elapsed, 2),
        "trainNextTokenAccuracy": round(train_correct / max(1, len(split["train"])), 4),
        "holdNextTokenAccuracy": round(hold_correct / max(1, len(split["hold"])), 4),
        "priorBoards": [
            {
                "receipt": "data/real_xray_empirical_report.2026-12-14.json",
                "question": "Did a single-family attention ranking transfer?",
                "finding": "One training family made the FractiSI ranking a constant multiple of the flat mean, so the rankings tied by construction.",
            },
            {
                "receipt": "data/real_xray_empirical_report.induction-v2.json",
                "question": "Did FractiSI beat a flat baseline at ranking GPT-2 attention heads?",
                "finding": "On generated induction prompts, flat Spearman was 0.9496 and FractiSI was 0.9448. That board ranked attention, not causal effect.",
            },
        ],
        "seeing": {
            "metric": "absolute change in the next-token logit of the book's continuation after zeroing one head's OV slice",
            "holdoutTopCausalHeads": top_heads(hold_mean_all, TOP_K),
            "holdoutTopCausalScores": {
                head: round(hold_mean_all[head], 4) for head in top_heads(hold_mean_all, TOP_K)
            },
            "holdoutTopAttentionHeads": top_heads(hold_attention_all, TOP_K),
            "attentionVersusCausalSpearman": round(attention_causal, 4),
            "top5CausalShare": round(concentration(hold_mean_all, TOP_K), 4),
            "narrationDialogueCausalSpearman": round(family_agreement, 4),
            "flatForecastSpearman": round(mean_flat, 4),
            "randomForecastSpearman": round(mean_random, 4),
            "structureVisible": bool(structure_visible),
        },
        "comparison": {
            "spearmanFlat": round(mean_flat, 4),
            "spearmanGateway": round(mean_gate, 4),
            "spearmanRandom": round(mean_random, 4),
            "families": family_rows,
            "windowBootstrap": {
                "meanDifference": round(bootstrap["meanDifference"], 4),
                "ci95Low": round(bootstrap["ci95Low"], 4),
                "ci95High": round(bootstrap["ci95High"], 4),
                "nWindows": bootstrap["nWindows"],
                "nBootstrap": bootstrap["nBootstrap"],
            },
            "beatsFlat": bool(beats_flat),
            "kill": "Gateway mean holdout Spearman is not higher than flat, or the paired window bootstrap interval includes zero or below",
        },
        "windows": window_rows,
        "nests": {
            key: {"nWindows": len(nest.window_ids), "family": nest.family}
            for key, nest in world.nests.items()
        },
        "honesty": [
            "Weights are the official Hugging Face openai-community/gpt2 checkpoint.",
            "Windows are non-overlapping 32-token spans of Project Gutenberg ebook 1342, Pride and Prejudice.",
            "The causal score is the absolute change in the book's next-token logit after zeroing one head.",
            "Flat pools every training window. FractiSI nests narration and dialogue and transfers by the predeclared rhyme weights.",
            "Holdout forecasts were sealed before holdout windows were measured.",
            "Seeing better is declared only if FractiSI beats the flat forecast. A tie is recorded as no improvement.",
            "Previous-token attention is a second view. It is not the primary score.",
            "The nested-world organizer is a Python edge mirror of FractiSI nest and rhyme habits, not the production Gateway binary.",
            "Earlier induction boards are preserved beside this report.",
            "Not ENGINE_SHELF; not closed-model MRI; not TransformerLens suite parity.",
        ],
    }
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    family_lines = "\n".join(
        f"| `{row['family']}` | {row['spearmanFlat']:.4f} | {row['spearmanGateway']:.4f} | {row['flatTopOverlap']:.2f} | {row['gatewayTopOverlap']:.2f} | {row['attentionVersusCausalSpearman']:.4f} |"
        for row in family_rows
    )
    top_causal = ", ".join(
        f"`{head}` {hold_mean_all[head]:.3f}" for head in top_heads(hold_mean_all, TOP_K)
    )
    md = f"""# FractiSI · See inside GPT-2

**Question:** Can we see better inside an AI model using FractiSI?  
**Model:** `{MODEL_ID}` · **Device:** `{DEVICE}` · **Seed:** `{SEED}`  
**Text:** Pride and Prejudice, Project Gutenberg 1342 · **Elapsed:** {elapsed:.1f}s

## What seeing inside measured

Each window is 32 tokens of real book text. The model reads the first 31 tokens, and the target is the book's next token. Zeroing one head's contribution to the attention output changes that token's logit. The size of the change is the head's causal score.

Holdout next-token accuracy: **{hold_correct / max(1, len(split['hold'])):.3f}**  
Holdout targets that are punctuation: **{punctuation_share(split['hold']):.3f}**  
Top causal heads on held-out windows: {top_causal}  
Share of total causal score in those five heads: **{concentration(hold_mean_all, TOP_K):.3f}**  
Spearman between previous-token attention and the causal map: **{attention_causal:.4f}**  
Spearman between narration and dialogue causal maps: **{family_agreement:.4f}**

## Did FractiSI see better than a flat forecast?

Forecasts were sealed from {len(split['train'])} earlier windows before {len(split['hold'])} later windows were measured. Flat averages every training window. FractiSI keeps a nest for narration and a nest for dialogue.

| Holdout family | Flat Spearman | FractiSI Spearman | Flat top-5 | FractiSI top-5 | Attention vs causal |
|----------------|--------------:|------------------:|-----------:|---------------:|--------------------:|
{family_lines}

- Mean Spearman: flat **{mean_flat:.4f}** · FractiSI **{mean_gate:.4f}** · random **{mean_random:.4f}**
- Window-level mean difference (FractiSI − flat): **{bootstrap["meanDifference"]:.4f}** · bootstrap 95% interval **[{bootstrap["ci95Low"]:.4f}, {bootstrap["ci95High"]:.4f}]**
- FractiSI saw better: **{"YES" if beats_flat else "NO"}**
- A flat forecast of the causal map stayed above random: **{"YES" if structure_visible else "NO"}**

## Honesty

- Real GPT-2 weights and public-domain running text.
- The primary score is causal effect, not attention rank.
- Improvement requires a higher mean holdout Spearman and a paired bootstrap interval above zero.
- Earlier induction receipts remain in this folder.

→ ∞^∞
"""
    OUT_MD.write_text(md, encoding="utf-8")
    print(json.dumps({"seeing": report["seeing"], "comparison": report["comparison"]}, indent=2))
    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
