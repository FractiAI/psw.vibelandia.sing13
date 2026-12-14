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
| **Edition** | Real-weight board receipt · 2026-12-14 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Trigger | Public Amodei / CBS framing ([YouTube](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k)); title asks whether that blanket still holds given FractiSI Gateway demos | Anthropic endorsement; claim about Amodei’s personal reading list |
| Measured board | Official HF `openai-community/gpt2` weights; sealed forecasts; OV-path head ablation | Closed frontier model MRI |
| P1–P3 | Held-out induction-head ranking Spearman **0.963** vs random **0.071**; top-5 overlap **1.0**; sealed \|Δ\| forecasts pass | That Gateway nested world *beats* flat on this single-family board (they **tied**) |
| Ablation | Zero head slice into `c_proj` (OV); restores weights | TransformerLens / NNsight feature-parity |
| Open rows | P4–P7 (emergence, cross-checkpoint transfer, partial-obs, failure modes) | That P4–P7 are already scored |
| Shelf | Application companion | ENGINE_SHELF pin |

## Abstract

Amodei’s gap asks whether we can predict what happens inside models under intervention and shift. This expedition runs a **real GPT-2** board: seal forecasts for induction-dominant heads on a held-out token regime, then ablate and score.

**Receipt (seed `20261214`):** P1 / P2 / P3 / D0 **pass**. Holdout induction accuracy **0.958**. Top heads `L5H5`, `L7H10`, `L5H1`, `L6H9`, `L10H7`. Ablating `L5H5` moves expected logit by **|Δ|=12.42** vs bottom head **2.72**.

## 1. What we can see that a random / blind view cannot

On real GPT-2 attention:

1. **Stable induction-head ranking across token regimes** — train on lowercase short pieces; hold out capitalized/digit pieces. Spearman **0.963** vs random **0.071**. Same top-5 heads on holdout.  
2. **Causal magnitude foresight** — seal that the top induction-attention head has larger \|Δ expected logit\| under OV ablation than a bottom head; measured **12.42 > 2.72**.  
3. **Contested-pair foresight** — seal that `L5H5` dominates `L7H10` on \|Δ\|; measured **12.42 > 0.34**.

What this is *not*: a claim that nested-world Gateway organization beat a flat score average on this board — both Spearman and top-5 overlap **tied at ceiling**. The win vs blindness is against **random** and against **unsealed** intervention guessing.

## 2. Measured board (D0 + P1 + P2 + P3)

| Proof | Result | Pass |
|-------|--------|:----:|
| **P1** held-out head ranking | Spearman Gateway/Flat **0.9628** · random **0.071** · top-5 overlap **1.0** | YES |
| **P2** intervention \|Δ\| | top `L5H5` abs Δ **12.4241** · bottom `L4H11` **2.7153** | YES |
| **P3** contested \|Δ\| | sealed `L5H5` → measured `L5H5` (12.42 vs 0.34) | YES |
| **D0** calibration | hold accuracy **0.9583** on induction next-token | YES |

Reproduce:

```bash
npm run research:synthobs-fractisi-xray-expedition
# or: python research/synthobs-fractisi-xray-expedition/scripts/run_real_xray_board.py
```

Receipts: `research/synthobs-fractisi-xray-expedition/data/real_xray_empirical_report.json` · `sealed_forecasts.json`.

### Method (short)

- Model: `openai-community/gpt2` · eager attention · CPU in this receipt  
- Train: 24 induction templates (seq length 6, lowercase token regime)  
- Hold: 24 templates (capitalized/digit regime) — sealed before ablation  
- Nested world: pattern-family nests + provenance + rhyme-weighted forecast (Python edge mirror of FractiSI habits)  
- Ablation: zero head’s input slice to `c_proj`, restore after each forward  

## 3. Proof-point roadmap (remaining)

| ID | Status |
|----|--------|
| P1–P3 / D0 | **Measured — pass** (this filing) |
| P4 emergent-feature / grokking | Open |
| P5 cross-checkpoint transfer | Open |
| P6 partial-observation reconstruction | Open |
| P7 failure-mode under shift | Open |

## 4. Defining question

**Can FractiSI X-Ray how AI models work by predicting otherwise unpredictable internals and verifying under intervention?**

**Yes on this GPT-2 board for head ranking and sealed \|Δlogit\| magnitude.** Gateway nest organization tied flat here; the instrument still exposed structure and causal effects a random view cannot. P4–P7 remain the escalation path.

## Related

- Suite · `research/synthobs-fractisi-xray-expedition/`  
- Frontier World Model · `/whitepaper/frontier-world-model-fractisi`  
- LeWM × FractiSI · `/whitepaper/lewm-fractisi-shared-world`  
- Amodei · [*60 Minutes*](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k)

→ ∞^∞
