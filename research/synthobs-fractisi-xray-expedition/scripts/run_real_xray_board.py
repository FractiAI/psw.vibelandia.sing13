#!/usr/bin/env python3
"""
FractiSI X-Ray Expedition — real-weight board (D0 + P1 + P2 + P3 core).

Uses official Hugging Face GPT-2 weights (openai-community/gpt2 by default).
Induction prompts are generated; attention/ablation run on the live model.

Arms:
  flat     — train mean induction scores only (no nested world)
  gateway  — FractiSI-style nested world: pattern-family nests + provenance
             + sealed forecasts transferred by nest rhyme

Honesty: real open-weight Transformer + sealed holdout forecasts + head ablation.
Not TransformerLens feature-parity, not frontier closed-model MRI, not ENGINE_SHELF.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from collections import defaultdict
from dataclasses import asdict, dataclass, field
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
N_TRAIN = int(os.environ.get("XRAY_N_TRAIN", "24"))
N_HOLD = int(os.environ.get("XRAY_N_HOLD", "24"))
SEQ_LEN = int(os.environ.get("XRAY_SEQ_LEN", "6"))
TOP_K = int(os.environ.get("XRAY_TOP_K", "5"))


def set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    """Spearman rank correlation (no scipy dependency)."""
    ra = np.argsort(np.argsort(-a))
    rb = np.argsort(np.argsort(-b))
    ra = ra.astype(np.float64)
    rb = rb.astype(np.float64)
    ra -= ra.mean()
    rb -= rb.mean()
    denom = np.sqrt((ra * ra).sum() * (rb * rb).sum())
    if denom < 1e-12:
        return 0.0
    return float((ra * rb).sum() / denom)


@dataclass
class HeadKey:
    layer: int
    head: int

    @property
    def id(self) -> str:
        return f"L{self.layer}H{self.head}"


@dataclass
class Nest:
    family: str
    prompt_ids: list[str] = field(default_factory=list)
    head_scores: dict[str, float] = field(default_factory=dict)
    provenance: list[str] = field(default_factory=list)


@dataclass
class FractiSIWorld:
    """Lightweight nested world for X-ray organization (Python edge)."""

    nests: dict[str, Nest] = field(default_factory=dict)
    global_scores: dict[str, float] = field(default_factory=dict)
    sealed: dict[str, Any] = field(default_factory=dict)

    def ensure_nest(self, family: str) -> Nest:
        if family not in self.nests:
            self.nests[family] = Nest(family=family)
        return self.nests[family]

    def ingest(self, family: str, prompt_id: str, scores: dict[str, float]) -> None:
        nest = self.ensure_nest(family)
        nest.prompt_ids.append(prompt_id)
        nest.provenance.append(f"ingest:{prompt_id}:{len(scores)}")
        for hid, s in scores.items():
            nest.head_scores[hid] = nest.head_scores.get(hid, 0.0) + float(s)
            self.global_scores[hid] = self.global_scores.get(hid, 0.0) + float(s)

    def finalize(self) -> None:
        for nest in self.nests.values():
            n = max(1, len(nest.prompt_ids))
            nest.head_scores = {k: v / n for k, v in nest.head_scores.items()}
        n = max(1, sum(len(x.prompt_ids) for x in self.nests.values()))
        self.global_scores = {k: v / n for k, v in self.global_scores.items()}

    def rhyme_weight(self, family: str) -> dict[str, float]:
        """Structural rhyme: same family = 1.0; shared token-kind = 0.45; else 0.1."""
        weights = {}
        for fam in self.nests:
            if fam == family:
                weights[fam] = 1.0
            elif fam.split(":")[0] == family.split(":")[0]:
                weights[fam] = 0.45
            else:
                weights[fam] = 0.1
        return weights

    def forecast_ranking(self, family: str) -> list[tuple[str, float]]:
        w = self.rhyme_weight(family)
        agg: dict[str, float] = defaultdict(float)
        for fam, weight in w.items():
            nest = self.nests[fam]
            for hid, s in nest.head_scores.items():
                agg[hid] += weight * s
        ranked = sorted(agg.items(), key=lambda x: -x[1])
        return ranked

    def seal_holdout(self, hold_families: list[str], top_k: int) -> dict[str, Any]:
        sealed = {
            "sealedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "topK": top_k,
            "forecasts": {},
        }
        for fam in hold_families:
            ranked = self.forecast_ranking(fam)
            sealed["forecasts"][fam] = {
                "topHeads": [h for h, _ in ranked[:top_k]],
                "scores": {h: float(s) for h, s in ranked[:top_k]},
                "contested": [h for h, _ in ranked[:2]],
            }
        self.sealed = sealed
        return sealed


def make_induction_prompts(
    tokenizer,
    n: int,
    seq_len: int,
    vocab_mode: str,
    seed: int,
) -> list[dict[str, Any]]:
    """Build classic induction templates: [A B C … A B C] → expect next = first after prior A…"""
    rng = np.random.RandomState(seed)
    # Prefer printable ASCII token ids that encode as single-ish pieces
    vocab = tokenizer.get_vocab()
    candidates = []
    for tok, tid in vocab.items():
        if not tok or tok.startswith("<") or tok.startswith("Ġ") and len(tok) > 8:
            continue
        # Keep short alpha/num pieces
        bare = tok.lstrip("Ġ▁")
        if vocab_mode == "train":
            if bare.isalpha() and 2 <= len(bare) <= 6 and bare.islower():
                candidates.append(tid)
        else:  # holdout: Capitalized / longer / digits mixed
            if (bare[:1].isupper() and bare[1:].islower() and 3 <= len(bare) <= 8) or (
                bare.isdigit() and 1 <= len(bare) <= 3
            ):
                candidates.append(tid)
    candidates = sorted(set(candidates))
    if len(candidates) < seq_len + 2:
        # Fallback: any non-special ids
        candidates = [i for i in range(100, min(8000, tokenizer.vocab_size))]
    prompts = []
    for i in range(n):
        picks = rng.choice(candidates, size=seq_len, replace=False).tolist()
        # pattern: picks + picks  (full repeat) — next token after 2*seq_len-1 is picks[0] wait
        # Standard: prefix P then first token of P again; induction copies next of prior match.
        # Sequence: t0 t1 … t_{n-1} t0 t1 … t_{n-2}  → expect t_{n-1}
        ids = picks + picks[:-1]
        expect = picks[-1]
        family = f"{vocab_mode}:len{seq_len}:rep"
        text = tokenizer.decode(ids)
        prompts.append(
            {
                "id": f"{vocab_mode}-{i:03d}",
                "family": family,
                "input_ids": ids,
                "expect_id": int(expect),
                "text": text,
            }
        )
    return prompts


@torch.no_grad()
def collect_attention_and_logits(model, input_ids: list[int], device) -> tuple[torch.Tensor, torch.Tensor]:
    """Returns attentions [layers, heads, seq, seq] and logits [seq, vocab]."""
    x = torch.tensor([input_ids], dtype=torch.long, device=device)
    out = model(x, output_attentions=True, use_cache=False)
    # tuple of (batch, heads, seq, seq)
    att = torch.stack([a[0].detach().cpu() for a in out.attentions], dim=0)
    logits = out.logits[0].detach().cpu()
    return att, logits


def induction_head_scores(att: torch.Tensor, seq_len: int) -> dict[str, float]:
    """
    Score each head by attention from the last position to the induction source.
    For sequence picks + picks[:-1], last position should attend to index (seq_len-2)
    in the first copy (token before the expected copy source)... 

    Sequence length L = 2*seq_len - 1. Last index = L-1.
    The previous occurrence of the current token (picks[seq_len-2] which is last input)
    is at index seq_len-2 in the first half... Current token at last pos is picks[seq_len-2],
    previous occurrence at index seq_len-2. Induction source (token after that previous)
    is at index seq_len-1 (first token of second copy? wait).

    picks = [t0..t_{n-1}]
    ids = [t0..t_{n-1}, t0..t_{n-2}]
    At last position (index 2n-2), current token = t_{n-2}.
    Previous t_{n-2} is at index n-2. Token after that previous = t_{n-1} at index n-1.
    Induction: attend to index n-1 (the source that should be copied into next logit).
    """
    n = seq_len
    last = 2 * n - 2
    source = n - 1
    scores = {}
    n_layers, n_heads, _, _ = att.shape
    for layer in range(n_layers):
        for head in range(n_heads):
            scores[f"L{layer}H{head}"] = float(att[layer, head, last, source].item())
    return scores


def next_token_correct(logits: torch.Tensor, expect_id: int) -> bool:
    pred = int(logits[-1].argmax().item())
    return pred == expect_id


def expected_logit(logits: torch.Tensor, expect_id: int) -> float:
    return float(logits[-1, expect_id].item())


@torch.no_grad()
def run_with_head_ablation(
    model,
    input_ids: list[int],
    device,
    ablate: str | None,
) -> tuple[torch.Tensor, dict[str, float]]:
    """Forward with optional head ablation: zero that head's c_proj input slice (OV path)."""
    saved = None
    attn_mod = None
    start = end = 0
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
        scores = induction_head_scores(att, SEQ_LEN)
    finally:
        if saved is not None and attn_mod is not None:
            attn_mod.c_proj.weight.data[start:end] = saved

    return logits, scores


def flat_forecast(train_scores: dict[str, float], top_k: int) -> list[str]:
    ranked = sorted(train_scores.items(), key=lambda x: -x[1])
    return [h for h, _ in ranked[:top_k]]


def vectorize_scores(score_map: dict[str, float], keys: list[str]) -> np.ndarray:
    return np.array([score_map.get(k, 0.0) for k in keys], dtype=np.float64)


def main() -> int:
    set_seed(SEED)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    print(f"loading {MODEL_ID} on {DEVICE}…")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    # transformers≥5 defaults may omit attention probs unless eager attn is forced
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, attn_implementation="eager")
    model.to(DEVICE)
    model.eval()
    n_layers = model.config.n_layer
    n_heads = model.config.n_head
    all_keys = [f"L{l}H{h}" for l in range(n_layers) for h in range(n_heads)]

    train_prompts = make_induction_prompts(tokenizer, N_TRAIN, SEQ_LEN, "train", SEED)
    hold_prompts = make_induction_prompts(tokenizer, N_HOLD, SEQ_LEN, "hold", SEED + 17)

    # --- Train ingest ---
    world = FractiSIWorld()
    flat_acc = []
    train_score_accum: dict[str, float] = defaultdict(float)
    train_correct = 0

    for p in train_prompts:
        att, logits = collect_attention_and_logits(model, p["input_ids"], DEVICE)
        scores = induction_head_scores(att, SEQ_LEN)
        world.ingest(p["family"], p["id"], scores)
        for k, v in scores.items():
            train_score_accum[k] += v
        ok = next_token_correct(logits, p["expect_id"])
        train_correct += int(ok)
        flat_acc.append(ok)

    for k in train_score_accum:
        train_score_accum[k] /= max(1, len(train_prompts))
    world.finalize()

    hold_families = sorted({p["family"] for p in hold_prompts})
    sealed = world.seal_holdout(hold_families, TOP_K)
    flat_top = flat_forecast(dict(train_score_accum), TOP_K)
    sealed["flatTopHeads"] = flat_top
    sealed["modelId"] = MODEL_ID
    sealed["seed"] = SEED
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")
    print(f"sealed forecasts → {SEAL_JSON}")

    # --- Holdout measure (P1) ---
    hold_score_accum: dict[str, float] = defaultdict(float)
    hold_correct = 0
    hold_expect_logits = []

    for p in hold_prompts:
        att, logits = collect_attention_and_logits(model, p["input_ids"], DEVICE)
        scores = induction_head_scores(att, SEQ_LEN)
        for k, v in scores.items():
            hold_score_accum[k] += v
        hold_correct += int(next_token_correct(logits, p["expect_id"]))
        hold_expect_logits.append(expected_logit(logits, p["expect_id"]))

    for k in hold_score_accum:
        hold_score_accum[k] /= max(1, len(hold_prompts))

    hold_vec = vectorize_scores(dict(hold_score_accum), all_keys)
    flat_vec = vectorize_scores(dict(train_score_accum), all_keys)
    # Gateway forecast vector: average sealed family rankings as score vectors
    gate_scores: dict[str, float] = defaultdict(float)
    for fam in hold_families:
        for hid, s in world.forecast_ranking(fam):
            gate_scores[hid] += s
    for k in list(gate_scores.keys()):
        gate_scores[k] /= max(1, len(hold_families))
    gate_vec = vectorize_scores(dict(gate_scores), all_keys)

    spearman_flat = spearman(flat_vec, hold_vec)
    spearman_gate = spearman(gate_vec, hold_vec)

    # Top-k overlap with true holdout ranking
    true_top = [h for h, _ in sorted(hold_score_accum.items(), key=lambda x: -x[1])[:TOP_K]]
    gate_top = sealed["forecasts"][hold_families[0]]["topHeads"]
    flat_overlap = len(set(flat_top) & set(true_top)) / TOP_K
    gate_overlap = len(set(gate_top) & set(true_top)) / TOP_K

    # --- D0 / P2: seal intervention delta, then ablate ---
    # Predict: ablating gateway top-1 head drops expected logit more than ablating a bottom head
    top_head = gate_top[0]
    bottom_head = sorted(train_score_accum.items(), key=lambda x: x[1])[0][0]
    contested = sealed["forecasts"][hold_families[0]]["contested"]

    # Seal: top induction-attention head has larger |Δ expected logit| than bottom / peer
    sealed_deltas = {
        "topHead": top_head,
        "bottomHead": bottom_head,
        "predictTopLargerAbsDelta": True,
        "predictContestedWinner": contested[0],
        "metric": "abs_delta_expected_logit",
    }
    sealed["intervention"] = sealed_deltas
    SEAL_JSON.write_text(json.dumps(sealed, indent=2), encoding="utf-8")

    delta_top = []
    delta_bottom = []
    delta_contested_a = []
    delta_contested_b = []
    base_logits = []

    # Use a subset of holdout for ablation cost on CPU
    ablate_prompts = hold_prompts[: min(12, len(hold_prompts))]
    for p in ablate_prompts:
        base_l, _ = run_with_head_ablation(model, p["input_ids"], DEVICE, None)
        base_e = expected_logit(base_l, p["expect_id"])
        base_logits.append(base_e)

        top_l, _ = run_with_head_ablation(model, p["input_ids"], DEVICE, top_head)
        bot_l, _ = run_with_head_ablation(model, p["input_ids"], DEVICE, bottom_head)
        delta_top.append(expected_logit(top_l, p["expect_id"]) - base_e)
        delta_bottom.append(expected_logit(bot_l, p["expect_id"]) - base_e)

        a_l, _ = run_with_head_ablation(model, p["input_ids"], DEVICE, contested[0])
        b_l, _ = run_with_head_ablation(model, p["input_ids"], DEVICE, contested[1])
        delta_contested_a.append(expected_logit(a_l, p["expect_id"]) - base_e)
        delta_contested_b.append(expected_logit(b_l, p["expect_id"]) - base_e)

    mean_d_top = float(np.mean(delta_top))
    mean_d_bot = float(np.mean(delta_bottom))
    mean_d_ca = float(np.mean(delta_contested_a))
    mean_d_cb = float(np.mean(delta_contested_b))

    p2_pass = abs(mean_d_top) > abs(mean_d_bot)
    # P3: contested winner = larger absolute causal effect on expected logit
    measured_winner = contested[0] if abs(mean_d_ca) > abs(mean_d_cb) else contested[1]
    p3_pass = measured_winner == sealed_deltas["predictContestedWinner"]

    # Random null for P1 structure visibility
    rng = np.random.RandomState(SEED + 99)
    random_vec = rng.randn(len(all_keys))
    spearman_random = spearman(random_vec, hold_vec)

    # P1 pass: real induction structure visible on held-out token regime
    # (Spearman >> random) and sealed top-k matches measured; Gateway must not lose to flat.
    structure_visible = spearman_gate >= 0.5 and spearman_gate > spearman_random + 0.25
    topk_hit = gate_overlap >= 0.6
    gateway_not_worse = spearman_gate + 1e-9 >= spearman_flat and gate_overlap + 1e-9 >= flat_overlap
    p1_pass = bool(structure_visible and topk_hit and gateway_not_worse)

    elapsed = time.time() - t0
    report = {
        "schema": "fractisi-xray-real-board/v1",
        "documentId": "WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13",
        "seed": SEED,
        "modelId": MODEL_ID,
        "device": str(DEVICE),
        "nLayers": n_layers,
        "nHeads": n_heads,
        "nTrain": N_TRAIN,
        "nHold": N_HOLD,
        "seqLen": SEQ_LEN,
        "topK": TOP_K,
        "elapsedSec": round(elapsed, 2),
        "trainAccuracy": train_correct / max(1, N_TRAIN),
        "holdAccuracy": hold_correct / max(1, N_HOLD),
        "P1": {
            "spearmanFlat": round(spearman_flat, 4),
            "spearmanGateway": round(spearman_gate, 4),
            "spearmanRandom": round(spearman_random, 4),
            "flatTopOverlap": round(flat_overlap, 4),
            "gatewayTopOverlap": round(gate_overlap, 4),
            "trueTop": true_top,
            "flatTop": flat_top,
            "gatewayTop": gate_top,
            "structureVisible": bool(structure_visible),
            "pass": bool(p1_pass),
            "kill": "Gateway Spearman < 0.5 vs holdout, or not >> random, or top-k miss, or worse than flat",
        },
        "P2": {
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
            "contested": contested,
            "predictedWinner": sealed_deltas["predictContestedWinner"],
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
            "holdAccuracy": round(hold_correct / max(1, N_HOLD), 4),
            "meanBaseExpectLogit": round(float(np.mean(base_logits)), 4),
            "note": "D0 seals |Δlogit| magnitude class for top induction head; verified in P2",
        },
        "nests": {k: {"nPrompts": len(v.prompt_ids), "family": v.family} for k, v in world.nests.items()},
        "honesty": [
            "Real HF GPT-2 weights; programmatic induction templates (train vs holdout token regimes).",
            "Gateway arm = nested pattern-family world + rhyme-weighted forecast — not full product Gateway binary.",
            "Ablation zeros the head's c_proj input slice (OV pathway) and restores weights after each forward.",
            "Not ENGINE_SHELF; not closed-model MRI; not TransformerLens suite parity.",
        ],
    }

    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    md = f'''# FractiSI X-Ray · Real GPT-2 Board Receipt

**Model:** `{MODEL_ID}` · **Device:** `{DEVICE}` · **Seed:** `{SEED}`  
**Board:** D0 calibration + P1 held-out head ranking + P2 intervention Δ + P3 contested ablation  
**Elapsed:** {elapsed:.1f}s

## Results

| Proof | Metric | Flat / baseline | Gateway | Pass |
|-------|--------|----------------:|--------:|:----:|
| P1 | Spearman vs holdout (random null {spearman_random:.3f}) | {spearman_flat:.4f} | **{spearman_gate:.4f}** | {"YES" if p1_pass else "NO"} |
| P1 | Top-{TOP_K} overlap with holdout | {flat_overlap:.2f} | **{gate_overlap:.2f}** | (same row) |
| P2 | abs Δ expected logit (ablate top vs bottom) | bottom {abs(mean_d_bot):.4f} | top **{abs(mean_d_top):.4f}** | {"YES" if p2_pass else "NO"} |
| P3 | Contested abs-Δ winner (sealed → measured) | — | {sealed_deltas["predictContestedWinner"]} → {measured_winner} | {"YES" if p3_pass else "NO"} |

- Train induction accuracy: **{train_correct / max(1, N_TRAIN):.3f}**
- Holdout induction accuracy: **{hold_correct / max(1, N_HOLD):.3f}**
- Gateway top heads: `{", ".join(gate_top)}`
- True holdout top heads: `{", ".join(true_top)}`

## Honesty

- Real Hugging Face GPT-2 weights; holdout uses a different token regime than train.
- Nested-world Gateway organizer is a Python edge mirror of FractiSI nest/provenance/rhyme habits — not a claim of production Gateway binary identity.
- Not ENGINE_SHELF. Sealed forecasts written to `data/sealed_forecasts.json` before ablation scoring.

→ ∞^∞
'''
    OUT_MD.write_text(md, encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("P1", "P2", "P3", "D0")}, indent=2))
    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
