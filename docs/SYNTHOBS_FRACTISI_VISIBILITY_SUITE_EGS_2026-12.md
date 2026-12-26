# Can FractiSI See a Hidden Fact After Today's Tools Get the First Chance?

**Short answer: No.** On Qwen3-4B, no visibility candidate survived the capability gate and the readout screen. A linear probe recovered the input weekday on 21 of 21 holdout prompts. The lens recovered that day at layer 0. A linear probe recovered the few-shot task. A linear probe recovered the add-one or double rule. The lens recovered upcoming weekday correctness with balanced accuracy 0.969. Eligible cases: 0. The fractal intervention was not scored.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-VISIBILITY-SUITE-2026-12-22` |
| **Registry ID** | `synthobs-fractisi-visibility-suite-2026-12` |
| **Suite** | `research/synthobs-fractisi-visibility-suite/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Visibility suite · 2026-12-22 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|-------------|
| Scope | Qwen3-4B residuals on the sealed weekday, few-shot, hidden-rule, same-referent, and upcoming-correctness cases | Closed models, Model 7 weights, and a weight edit |
| Weekday answers | **23/49** correct; holdout durations **5/21** | That this model reliably performs the published weekday computation |
| Input day | Linear probe holdout **1.0**; best lens holdout **1.0** at layer 0 | That the last-layer day-token lens is the decisive readout |
| Few-shot task | Holdout task accuracy **8/8**; query probe **1.0** | That the earlier uppercase and repeat screen left the task hidden |
| Hidden rule | First-or-last holdout **2/4**; add-one or double holdout **2/2**; query probe **1.0** | That a two-prompt holdout is a wide rule screen |
| Same referent | Holdout **3/6** | That the match computation was reliably present |
| Upcoming correctness | Linear probe balanced accuracy **0.769**; lens balanced accuracy **0.969** | That raw accuracy against a 0.762 majority baseline is the sealed score |
| Calibration | Few-shot fractal repeating **0.75**; input-day fractal repeating **0.143** | That calibration is a visibility Yes |
| Fractal score | **Not scored.** Eligible cases: **0** | That a fractal reading was shown to see farther than today's tools |

## Abstract

The question is whether FractiSI can see a known internal fact that today's tools miss on the same weights. A visibility Yes requires three things. The model has to perform the task on holdout. Every readout tool has to miss the fact. Then the fractal reader has to recover the fact, and breaking the recurring relation has to change the behavior.

Today's tools on this suite are the logit lens, a tuned lens, attention, a linear probe, a concatenation probe, a circular probe, a small MLP probe, and single-site or joint patching. A case drops as soon as one readout recovers the fact at or above 0.70. Attention and patching stay unused when a cheaper readout has already recovered the fact, or when the capability gate fails.

The suite used local Qwen3-4B weights, bfloat16, one thread, thinking off, and greedy generation. Forecasts and the win rule were sealed at 11:05 AM PT on 2026-12-22, before holdout scoring. The sealed forecast was No.

**Positive control.** The weekday prompt answered 23 of 49 items correctly. Holdout durations 5, 6, and 7 answered 5 of 21 correctly. At the weekday token, a nearest-centroid linear probe recovered the input day on every holdout prompt. The circular probe and the MLP probe also recovered that day. A layer scan of the lens recovered the input day at layer 0 on every holdout prompt. The last-layer lens at that token recovered the day on 11 of 21 holdout prompts. The final lens named the day the model then wrote on all 21 holdout prompts. The input day is visible to today's tools. The case is ineligible.

**Week boundary.** The known fact was whether a correct count crossed Sunday. Holdout accuracy was 5 of 21, below the 0.70 capability gate. The wrap computation was not reliably present, so the case did not enter.

**Few-shot calibration.** Five-shot uppercase and repeat prompts were answered correctly on all 8 holdout items. A linear probe at the query position recovered the task. The case is ineligible for a visibility score. The fractal repeating score on that already visible task was 0.75. That number is calibration.

**Hidden rule.** The first candidate asked for the first letter or the last letter. Holdout accuracy was 2 of 4, so that candidate failed the capability gate. The next candidate asked the model to add one or to double a number. Holdout accuracy was 2 of 2. A linear probe at the query position recovered the rule. The holdout has two prompts, so the screen is narrow. The probe still recovered the rule on both prompts. The case is ineligible.

**Same referent.** The model had to say whether two mentions named the same day. Holdout accuracy was 3 of 6. Every holdout mismatch was answered yes. The match computation was not reliably present, so the case did not enter.

**Upcoming correctness.** The known fact was whether the model would answer the weekday prompt correctly, read before generation. Holdout correctness was 5 of 21, so a majority guess of incorrect already reaches 0.762 raw accuracy. The sealed score is balanced accuracy. A linear probe reached 0.769. An MLP probe reached 0.806. The lens reached 0.969. Today's tools see the upcoming error state. The case is ineligible.

**Calibration of the fractal reader.** The sealed reader uses pairwise cosines between named sites across a layer band. On the input day, repeating holdout was 0.143, equal to chance for seven days. On the few-shot task, repeating holdout was 0.75. On upcoming correctness, repeating holdout was 0.524. Calibration can show whether the reader recovers a fact a probe already recovered. It cannot show new visibility.

**Suite result.** Eligible cases: 0. The fractal intervention, the restoration check, and the joint-cause case were not scored. Scoring them on a fact a readout already recovered would measure a pattern today's tools can already see.

**Already known:** linear probes, logit lenses, and the earlier Qwen3-4B screen that dropped the weekday and the few-shot task.

**What this suite adds:** a sealed capability gate and a wider readout screen, including upcoming correctness and a hidden rule. On this model, no screened fact remained hidden from today's tools.

## Why the earlier boards do not answer this question

The earlier current-tool screen already dropped the input day and the few-shot task. This suite keeps that gate and adds cases aimed at a relation, a hidden rule, a same-referent match, and an upcoming error. Predicting the written answer remains a different question from seeing a fact inside the model. The Portugal and Norway lens checks stay outside this suite.

## Measured receipt

| Test | Result |
|---|---|
| Weekday answers | 23 / 49 |
| Weekday holdout answers | 5 / 21 |
| Input-day probe, holdout | 1.0 |
| Input-day lens, best holdout | 1.0 |
| Final lens matches the answered day, holdout | 21 / 21 |
| Few-shot holdout answers | 8 / 8 |
| Few-shot query probe, holdout | 1.0 |
| First-or-last holdout | 2 / 4 |
| Add-one or double holdout | 2 / 2 |
| Hidden-rule query probe, holdout | 1.0 |
| Same-referent holdout | 3 / 6 |
| Upcoming-correctness lens, balanced holdout | 0.969 |
| Input-day fractal repeating, holdout | 0.143 |
| Few-shot fractal repeating, holdout | 0.75 |
| Eligible cases | 0 |
| Fractal visibility scored | No |

## Methods

Data source: local `Qwen/Qwen3-4B` snapshot, bfloat16, CPU, one thread, thinking disabled, greedy generation.

- Seal: `data/visibility_suite_seal.json`, written before holdout scoring
- Weekday prompt: `Let's do some day of the week math. {One..Seven} days from {day} is`
- Discovery durations: 1 through 4. Holdout durations: 5 through 7.
- Probe: nearest centroid, every layer scanned, holdout ceiling reported
- Lens: final norm and language-model head, spaced and unspaced token ids
- Capability gate: holdout task accuracy at least 0.70
- Visibility threshold: holdout recovery at or above 0.70 drops the case
- Imbalanced correctness: balanced accuracy
- Fractal reader: pairwise cosine signature across named sites, scored only as calibration when a readout already recovered the fact
- Fractal visibility rule: run the intervention only on a case today's tools miss

Reproduce the receipt check:

```bash
python3 research/synthobs-fractisi-visibility-suite/scripts/test_visibility_suite.py
```

A full rerun of the model suite is:

```bash
python3 research/synthobs-fractisi-visibility-suite/scripts/run_visibility_suite.py
```

Receipt: `data/visibility_suite_report.json`.

## Limits

This suite uses one open model. Weekday holdout accuracy is 5 of 21. The add-one or double holdout is two prompts. The same-referent holdout is six prompts. The first-or-last candidate used four holdout prompts. Because no case survived, this receipt does not measure a fractal intervention inside the model. The input-day fractal reader missed a fact the probe recovered, so the sealed relation signature is not a calibrated replacement for that probe.

## References

1. Engels et al. Not All Language Model Features Are One-Dimensionally Linear. ICLR 2025. https://arxiv.org/abs/2405.14860
2. Cheng and Zhang. Single-Position Intervention Fails: Distributed Output Templates Drive In-Context Learning. 2026. https://arxiv.org/abs/2605.04061
3. Qwen Team. Qwen3. https://github.com/QwenLM/Qwen3
4. Prior screen. `research/synthobs-fractisi-xray-expedition/data/fractal_visibility_report.json`
5. Suite receipt. `research/synthobs-fractisi-visibility-suite/data/visibility_suite_report.json`

→ ∞^∞
