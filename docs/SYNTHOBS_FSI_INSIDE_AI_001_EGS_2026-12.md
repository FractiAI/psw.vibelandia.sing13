# Can FractiSI Reveal Internal Organization That Current Interpretability Tools Miss?

**Short answer: No.** On the GPT-2 boards already measured, FractiSI did not beat the matched baseline. The 2026-12-14 receipt does contain Spearman 0.9628, top-five overlap 1.0, holdout induction accuracy 0.9583, and ablation effects 12.4241 versus 2.7153. On that same receipt the flat forecast also scored 0.9628. The later induction board scored flat 0.9496 and FractiSI 0.9448. The book-text causal board scored flat 0.8088 and FractiSI 0.8085. The paraphrase board matched 12 of 12 sources, and its causal forecast scored 0.572 against a lexical decoy at 0.655. FSI-INSIDE-AI-001 is filed as a hypothesis. The eight experiments and Fractal X-Ray have not been run under this charter.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FSI-INSIDE-AI-001-2026-12-22` |
| **Registry ID** | `synthobs-fsi-inside-ai-001-2026-12` |
| **Expedition** | `FSI-INSIDE-AI-001` |
| **Suite** | `research/synthobs-fsi-inside-ai-001/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Inside AI expedition charter · 2026-12-22 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Hypothesis | Yes, as a testable question. FractiSI might reveal organizational structure that feature and circuit methods miss. | That this Yes is an experimental result |
| Measured boards | Prior GPT-2 boards did not show FractiSI seeing farther than the matched baseline | That Spearman 0.9628 is a FractiSI advantage |
| First receipt | Gateway Spearman 0.9628 equals flat Spearman 0.9628. Top-five overlap 1.0. Holdout induction 0.9583. Ablation 12.4241 versus 2.7153. Contested pair 12.4241 versus 0.3365. | That the contested intervention confirms a FractiSI-only prediction |
| Later boards | Induction v2: flat 0.9496, FractiSI 0.9448. Book text: flat 0.8088, FractiSI 0.8085. Rhyme causal forecast 0.5723, lexical decoy 0.6551. | That role matching on 12 of 12 paraphrases is a causal visibility win |
| This filing | Charter, audit, historical receipt check, and not-run experiment configs | That Experiments 1–8 or Fractal X-Ray are complete |
| Scope | Open GPT-2 receipts already in this repository, plus a local Qwen3-4B weight directory used by earlier screens | Closed models, Gemma, SAELens, TransformerLens, or Neuronpedia runs |
| Shelf | Application companion | Engine shelf pin |

## Abstract

The expedition question is whether fractal pattern recognition can reveal internal organization that current interpretability tools fail to recognize. The charter treats Yes as a hypothesis. Current tools can already read activations, attention, features, circuits, and intervention effects. The unresolved claim is that larger organizational relationships remain after those measurements.

This filing does three things. It records the charter. It checks the historical GPT-2 numbers against the saved receipts. It marks the eight experiments and Fractal X-Ray as not run.

The historical check matters because several quoted numbers are real and still do not show a FractiSI advantage. On the 2026-12-14 GPT-2 induction board, seed 20261214, the held-out head-ranking Spearman was 0.9628 for both the flat forecast and the FractiSI forecast. Top-five overlap was 1.0. Holdout induction accuracy was 0.9583. Ablating `L5H5` changed the expected logit by 12.4241. Ablating `L4H11` changed it by 2.7153. The contested comparison was 12.4241 versus 0.3365 for `L7H10`. The later receipt notes that one training family made the FractiSI forecast a constant multiple of the flat mean, so the rankings tied by construction.

The next induction board trained on four families. Flat mean Spearman was 0.9496. FractiSI was 0.9448. FractiSI did not beat the flat forecast. On Project Gutenberg text, the causal-map forecast was flat 0.8088 and FractiSI 0.8085. On the sealed paraphrase board, role matching found 12 of 12 sources and word overlap found 6 of 12. The matched causal forecast scored 0.5723. The lexical decoy scored 0.6551.

Those results leave the expedition question open. They do not answer it Yes.

## What was checked

The repository audit is `research/synthobs-fsi-inside-ai-001/data/repository_audit.json`. The historical check is `research/synthobs-fsi-inside-ai-001/data/historical_receipt_check.json`, produced by `scripts/verify_historical_receipts.py` from saved receipts. The checker does not rerun GPT-2.

Present capabilities are GPT-2 residual and head measurements, sealed forecasts, ablation receipts, a Qwen3-0.6B layer-skip demo on the public site, and local Qwen3-4B residual scripts from earlier screens. Missing for this charter are TransformerLens, SAELens, sparse-autoencoder dictionaries, Neuronpedia, Gemma instrumentation, CKA baselines, persistent homology, the five-layer Inside AI engine, and any completed run of Experiments 1–8.

`https://github.com/FractiAI/FractiSI-Multi-Agent` resolves to `FractiAI/FractiSI-Frontier-World-Model`. The public site `https://fractisi.vercel.app` currently presents the Inside AI demo as three recorded Qwen3-0.6B traces, and states that those examples do not test whether FractiSI improves interpretability.

## Experiment status

| Item | Status | Evidence level |
|------|--------|----------------|
| Historical receipt check | Done. Numbers match the 2026-12-14 receipt. Flat forecast tied. | E1 for the recorded measurements. Not a FractiSI visibility win. |
| Fractal X-Ray | Not run | none |
| Experiment 1, hidden structure | Not run | none |
| Experiment 2, communication | Not run | none |
| Experiment 3, persistence | Not run | none |
| Experiment 4, two attention policies | Not run | none |
| Experiment 5, coordination | Not run | none |
| Experiment 6, third-skin recombination | Not run | none |
| Experiment 7, predictive intervention | Not run | none |
| Experiment 8, cross-model rhyming | Not run | none |

## Next measurement

The next eligible step is Fractal X-Ray on one open model, with a flat baseline and a shuffled-activation control, on held-out prompts. A visibility claim still requires a known internal relationship that the matched baseline misses. Calibration on a relationship the baseline already recovered does not count.

Charter: `research/synthobs-fsi-inside-ai-001/CHARTER.md`. Pre-implementation report: `research/synthobs-fsi-inside-ai-001/AUDIT.md`.
