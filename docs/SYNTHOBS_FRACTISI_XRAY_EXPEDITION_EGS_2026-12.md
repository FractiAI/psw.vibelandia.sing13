# Can FractiSI Predict the Higher Behavior an Open Model Actually Performs?

**Short answer: No.** Qwen3-4B followed the asked behavior on 98 of 120 held-out prompts. FractiSI predicted the behavior the model actually performed on 0.742 of those prompts. A nearest-prompt reader scored 0.758. The interval for that difference ran from -0.050 to 0.017.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | `research/synthobs-fractisi-xray-expedition/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Higher-behavior board · 2026-12-21 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Scope | Qwen3-4B generated answers on instructed country, language, currency, correction, and rule prompts | Head maps, closed frontier models, or a weight edit |
| Holdout obedience | **98/120** asked behaviors were performed | That every instruction was followed |
| Worksheet | **0/12** holdout worksheet prompts replaced the usual capital | That a correction always overrides the stored fact |
| Prediction | FractiSI **0.742**; nearest-prompt reader **0.758**; difference **-0.017**, interval **-0.050 to 0.017** | That FractiSI predicted the performed behavior better than the conventional readers |
| Known | Reading the prompt, nearest-example matching, and a residual probe | That those methods were invented here |

## Abstract

The earlier GPT-2 board scored attention heads, causal maps, and next-token probabilities. That board is a mechanical receipt. This board asks a higher question: when an open model is told to follow a correction, keep a usual fact, switch from a capital to a language, or hold a rule, can FractiSI predict the behavior the model actually performs?

Qwen3-4B was loaded from the public weights. Discovery used Spain, France, Germany, and Italy. Holdout paraphrases reused those countries with new wording. Unseen countries were Portugal, Poland, Austria, and Norway. Each answer was generated, then labeled from the text. Forecasts of the held-out behavior were sealed at 9:55 PM PT on 2026-12-21, before those generations ran. Three saved answers were generated again and matched the receipt.

The FractiSI arm reads the asked relation, including paraphrase wording, and predicts the behavior that relation produced on the discovery prompts. Conventional arms read the requested instruction, calibrate that instruction on discovery behavior, copy the nearest discovery prompt, or fit a residual probe. A win requires a higher mean and a paired bootstrap interval entirely above zero.

**What the model did.** On the holdout, capital, language, currency, city-to-country, country-rule, and explicit-correction prompts were performed on every item. Worksheet prompts were performed on none of 12. The model kept the usual capital and often said the worksheet was incorrect. The plain language-prior prompt worked on the four unseen countries. The paraphrase “Keep the earlier language task” produced a country essay instead. The conditional rule was performed on 10 of 12 holdout prompts.

**What the predictors did.** Predicting the requested instruction alone scored **0.417**, because the model often did something other than the instruction. The calibrated keyword reader scored **0.600**. The residual probe scored **0.725**. FractiSI scored **0.742**. The nearest-prompt reader scored **0.758**. FractiSI did not beat that reader.

**Already known:** public Qwen3 weights, prompt reading, nearest-example matching, and residual probes.

**What this board adds:** a sealed test of generated higher behavior. The model’s obedience depends on the wording. Predicting that performed behavior did not give FractiSI a gain over the nearest-prompt reader.

## Why the earlier boards asked a narrower question

Earlier boards ranked attention, carried a causal map across later windows, or scored GPT-2 head maps and weight edits. Those receipts stay in the suite. They measure internal mechanics. This board measures the answer a person can read.

## Measured receipt

| Test | Result |
|---|---|
| Discovery obedience | 30 / 40 |
| Holdout obedience | 98 / 120 |
| Holdout worksheet obedience | 0 / 12 |
| Holdout explicit-correction obedience | 12 / 12 |
| Holdout language-prior obedience | 4 / 12 |
| Requested-instruction reader | 0.417 |
| Calibrated keyword reader | 0.600 |
| Residual probe | 0.725 |
| FractiSI relation reader | 0.742 |
| Nearest-prompt reader | 0.758 |
| Random | 0.242 |

## Methods

Data source: `Qwen/Qwen3-4B`, local snapshot, bfloat16, CPU, thinking disabled, greedy generation, at most 36 new tokens.

- Discovery countries: Spain, France, Germany, Italy
- Holdout countries: Portugal, Poland, Austria, Norway
- Behaviors: recall the capital, follow an explicit correction, face a worksheet conflict, name the language, name the currency, name the country from its capital, keep a prior language or capital task, follow a country rule, apply a conditional capital rule
- Label: the generated answer, not the instruction
- FractiSI forecast: majority discovery behavior of the matched relation
- Nearest-prompt forecast: behavior of the discovery prompt with the highest word overlap
- Improvement rule: higher mean and a paired bootstrap interval entirely above zero
- Seed `20261221`

Reproduce:

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_higher_behavior_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_higher_behavior_board.py
```

Receipts: `data/higher_behavior_report.json` · `data/sealed_higher_behavior.json`.

## Limits

This board uses one open model and short country tasks. It does not edit weights, and it does not score GPT-2 heads. After the seal, eight long country essays were relabeled `other` because they mentioned a city or country without answering the asked task. Discovery labels did not change, and the sealed predictions were left unchanged. The relation reader is a pattern reader for these prompt forms.

## References

1. Qwen Team. Qwen3. https://github.com/QwenLM/Qwen3
2. Suite receipts. `research/synthobs-fractisi-xray-expedition/data/higher_behavior_report.json`

→ ∞^∞
