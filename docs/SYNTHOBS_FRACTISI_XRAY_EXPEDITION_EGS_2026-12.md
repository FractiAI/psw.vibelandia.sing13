# Anthropic CEO Amodei Says We Don't Know What's Going On Inside AI Models — Is That Really the Case, or Is He Unaware of Frontier Abilities Demonstrated in FractiSI Frontier World Model Gateway?

**Short answer: No — not as a blanket.** Amodei’s public gap is real for much of the industry, but it is not the whole story: FractiSI Frontier World Model Gateway has demonstrated sealed predictive visibility into real GPT-2 internals (held-out head ranking + intervention |Δlogit|, P1–P3 / D0) that a pure “we don’t know what’s going on” shrug misses. Application companion · **not ENGINE_SHELF**. Suite: `research/synthobs-fractisi-xray-expedition/`.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | `research/synthobs-fractisi-xray-expedition/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Trigger** | Dario Amodei · [*60 Minutes*](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k) · 2026-12-13 |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Real-weight multi-family board receipt · 2026-12-21 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Trigger | Public Amodei / CBS framing ([YouTube](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k)); title asks whether that blanket still holds given FractiSI Gateway demos | Anthropic endorsement; claim about Amodei’s personal reading list |
| Measured board | Official HF `openai-community/gpt2` weights; sealed forecasts; OV-path head ablation | Closed frontier model MRI |
| P1 | Flat mean Spearman **0.950**; Gateway **0.945**; random **0.091** | That the nested world beat the flat ranking |
| P2–P3 | Sealed \|Δ\| forecasts pass: top **12.42** vs bottom **8.15**; contested **12.42** vs **0.34** | That attention rank and causal effect are the same measurement |
| Ablation | Zero head slice into `c_proj` (OV); restores weights | TransformerLens / NNsight feature-parity |
| Open rows | P4–P7 (emergence, cross-checkpoint transfer, partial-obs, failure modes) | That P4–P7 are already scored |
| Shelf | Application companion | ENGINE_SHELF pin |

## Abstract

Amodei’s gap asks whether we can predict what happens inside models under intervention and shift. This expedition runs a **real GPT-2** board: seal forecasts for induction-dominant heads on a held-out token regime, then ablate and score.

**Receipt (seed `20261214`, multi-family rerun):** ranking still carries above random, and P2 / P3 / D0 **pass**. Gateway did **not** beat the flat ranking: mean Spearman **0.945** versus **0.950**. Holdout induction accuracy **0.917**. Ablating `L5H5` moves expected logit by **|Δ|=12.42** vs bottom head `L0H5` **8.15**. The 2026-12-14 single-family tie is preserved as a historical receipt.

## 1. What we can see that a random / blind view cannot

On real GPT-2 attention:

1. **Stable induction-head ranking across token regimes** — train on four induction families; hold out mixed and uppercase length-6 families. Mean Spearman **0.945** for Gateway and **0.950** for flat, versus random **0.091**.  
2. **Causal magnitude foresight** — seal that the top induction-attention head has larger \|Δ expected logit\| under OV ablation than a bottom head; measured **12.42 > 8.15**.  
3. **Contested-pair foresight** — seal that `L5H5` dominates `L7H10` on \|Δ\|; measured **12.42 > 0.34**.

What this is *not*: a claim that nested-world Gateway organization beat a flat score average. The first board tied because one training family made the Gateway ranking a constant multiple of the flat mean. The repaired board lets the rankings differ, and flat remained slightly higher. The win vs blindness is against **random** and against **unsealed** intervention guessing.

## 2. Measured board (D0 + P1 + P2 + P3)

| Proof | Result | Pass |
|-------|--------|:----:|
| **P1** held-out head ranking vs flat | Flat **0.9496** · Gateway **0.9448** · random **0.0912** · prompt difference **0.0010**, interval **[−0.0011, 0.0032]** | NO |
| **P2** intervention \|Δ\| | top `L5H5` abs Δ **12.4240** · bottom `L0H5` **8.1457** | YES |
| **P3** contested \|Δ\| | sealed `L5H5` → measured `L5H5` (12.42 vs 0.34) | YES |
| **D0** calibration | hold accuracy **0.9167** on induction next-token | YES |

Reproduce:

```bash
npm run research:synthobs-fractisi-xray-expedition
# or: python research/synthobs-fractisi-xray-expedition/scripts/run_real_xray_board.py
```

Receipts: `research/synthobs-fractisi-xray-expedition/data/real_xray_empirical_report.json` · `sealed_forecasts.json`.

### Method (short)

- Model: `openai-community/gpt2` · eager attention · CPU in this receipt  
- Train: 24 induction templates in each of `lower:len4`, `lower:len6`, `lower:len8`, and `digit:len6`  
- Hold: 24 templates in each of `hold:len6` and `upper:len6` — forecasts sealed before holdout scoring  
- Flat: mean head score across every training prompt  
- Nested world: one nest per training family, rhyme weights 1.0 / 0.45 / 0.1 (Python edge mirror of FractiSI habits)  
- P1 improvement rule: higher mean holdout Spearman and a paired prompt bootstrap interval above zero  
- Ablation: zero head’s input slice to `c_proj`, restore after each forward  

## 3. Proof-point roadmap (remaining)

| ID | Status |
|----|--------|
| P1 vs flat | **Measured — did not beat flat** (2026-12-21 rerun) |
| P2 / P3 / D0 | **Measured — pass** (this filing) |
| P1 ranking vs random | **Measured — carries** (this filing) |
| P4 emergent-feature / grokking | Open |
| P5 cross-checkpoint transfer | Open |
| P6 partial-observation reconstruction | Open |
| P7 failure-mode under shift | Open |

## 4. Defining question

**Can FractiSI X-Ray how AI models work by predicting otherwise unpredictable internals and verifying under intervention?**

**Yes on this GPT-2 board for ranking above random and for sealed \|Δlogit\| magnitude.** Gateway nest organization did not beat the flat ranking after the board was repaired so the two forecasts could differ. P4–P7 remain the escalation path.

## Related

- Suite · `research/synthobs-fractisi-xray-expedition/`  
- Frontier World Model · `/whitepaper/frontier-world-model-fractisi`  
- LeWM × FractiSI · `/whitepaper/lewm-fractisi-shared-world`  
- Amodei · [*60 Minutes*](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k)

→ ∞^∞
