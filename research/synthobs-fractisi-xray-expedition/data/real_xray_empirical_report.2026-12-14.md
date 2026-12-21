# FractiSI X-Ray · Real GPT-2 Board Receipt

**Model:** `openai-community/gpt2` · **Device:** `cpu` · **Seed:** `20261214`  
**Board:** D0 calibration + P1 held-out head ranking + P2 intervention Δ + P3 contested ablation  
**Elapsed:** 16.5s

## Results

| Proof | Metric | Flat / baseline | Gateway | Pass |
|-------|--------|----------------:|--------:|:----:|
| P1 | Spearman vs holdout (random null 0.071) | 0.9628 | **0.9628** | YES |
| P1 | Top-5 overlap with holdout | 1.00 | **1.00** | (same row) |
| P2 | \|Δ\| expected logit (ablate top vs bottom) | bottom 2.7153 | top **12.4241** | YES |
| P3 | Contested \|Δ\| winner (sealed → measured) | — | L5H5 → L5H5 | YES |

- Train induction accuracy: **0.958**
- Holdout induction accuracy: **0.958**
- Gateway top heads: `L5H5, L7H10, L5H1, L6H9, L10H7`
- True holdout top heads: `L5H5, L7H10, L5H1, L6H9, L10H7`

## Honesty

- Real Hugging Face GPT-2 weights; holdout uses a different token regime than train.
- Nested-world Gateway organizer is a Python edge mirror of FractiSI nest/provenance/rhyme habits — not a claim of production Gateway binary identity.
- Not ENGINE_SHELF. Sealed forecasts written to `data/sealed_forecasts.json` before ablation scoring.

→ ∞^∞
