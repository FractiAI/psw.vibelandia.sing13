# FractiSI X-Ray · Real GPT-2 Board Receipt

**Model:** `openai-community/gpt2` · **Device:** `cpu` · **Seed:** `20261214`  
**Board:** multi-family induction v2 · D0 + P1 held-out ranking + P2 intervention Δ + P3 contested ablation  
**Elapsed:** 8.9s

## Why this board replaced the single-family run

The 2026-12-14 board trained on one family. The FractiSI rhyme weight scaled every head by the same factor, so that ranking could not differ from the flat mean. This run trains on `lower:len4, lower:len6, lower:len8, digit:len6` and seals a forecast for each holdout family before scoring.

## P1 ranking

| Holdout family | Flat Spearman | Gateway Spearman | Flat top-5 | Gateway top-5 |
|----------------|--------------:|-----------------:|-----------:|--------------:|
| `hold:len6` | 0.9626 | 0.9614 | 1.00 | 0.80 |
| `upper:len6` | 0.9367 | 0.9283 | 0.80 | 1.00 |

- Mean Spearman: flat **0.9496** · gateway **0.9448** · random **0.0912**
- Prompt-level mean difference (gateway − flat): **0.0010** · bootstrap 95% interval **[-0.0011, 0.0032]**
- Beats flat: **NO**
- Ranking carries above random: **YES**

## Intervention

| Proof | Result | Pass |
|-------|--------|:----:|
| P2 | top `L5H5` abs Δ **12.4240** vs bottom `L0H5` **8.1457** | YES |
| P3 | contested `L5H5` vs `L7H10` → measured `L5H5` | YES |
| D0 | hold induction accuracy **0.917** | YES |

## Honesty

- Real Hugging Face GPT-2 weights.
- Flat forecast is the mean score across all training prompts.
- Gateway forecast nests each training family and applies the predeclared rhyme weights.
- P1 improvement requires a higher mean holdout Spearman and a paired bootstrap interval above zero.
- Nested-world organizer is a Python edge mirror of FractiSI nest/provenance/rhyme habits, not the production Gateway binary.
- Prior single-family receipt: `data/real_xray_empirical_report.2026-12-14.json`.

→ ∞^∞
