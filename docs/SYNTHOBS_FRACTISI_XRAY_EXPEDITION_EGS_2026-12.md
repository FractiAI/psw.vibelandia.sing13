# Can FractiSI Reveal What Is Happening Inside AI Models That Existing Interpretability Tools Cannot See—and Can It Change Model Weights to Produce Predicted, Measurable Results?

**Short answer: No.** On GPT-2, a policy-mean causal map forecast unseen-country head maps at Spearman 0.790, against 0.726 for a flat mean. That gain did not carry into hidden-feature discovery, sealed drop prediction, or weight edits. A linear probe already separated the two capital policies. Reloaded weight edits changed the probabilities, and attention-selected heads moved the unseen capital answers more than the rhyme-selected heads.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | `research/synthobs-fractisi-xray-expedition/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | FSI-INSIDE-001 · 2026-12-21 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Scope | GPT-2 causal maps, ablations, and reloaded weight edits; Qwen3-4B answers and residual probes | Closed frontier models, Gemma 3, full ROME, MEMIT, or LoRA |
| Unseen-country forecast | Policy-mean map **0.790**; flat mean **0.726**; difference **0.064**, interval **0.035 to 0.096** | That this gain is invisible to a reader of the prompt form |
| Features | GPT-2 probe, neuron, SAE, and rhyme direction each scored **1.000** on held-out paraphrases | That FractiSI found a feature the probe missed |
| Prediction | FractiSI absolute error **0.158**; attention error **0.144** | That the sealed drop predictions beat the conventional forecasts |
| Weight edit | Rhyme-head drop **0.347**; attention-head drop **0.405**; preservation failed | That the edit stayed inside the unrelated prompts |
| Known | Attention, ablation, probes, sparse autoencoders, and weight edits | That those methods were invented here |

## Abstract

FSI-INSIDE-001 asks whether a rhyme reading of GPT-2 reveals internal structure that conventional interpretability misses, and whether a sealed prediction survives an actual weight change. Existing tools already inspect weights, activations, attention, and selected pathways. The measured question is narrower: whether the rhyme grouping adds a forecast or an intervention that those tools do not already provide.

The FractiSI arm on this board is a sealed role reader plus the discovery causal map of the matched policy. It is a research implementation, not the production Gateway. Conventional arms are output accuracy, previous-token attention, a linear probe, a single-neuron score, a small sparse autoencoder, a bigram-neighbor causal map, and a flat causal mean. Forecasts were sealed at 9:27 PM PT on 2026-12-21. Holdout maps, ablations, and weight edits ran after that seal. A live recompute of the Portugal capital prompt matched the saved answer, the saved probability, and three causal scores. Reloading the edited Portugal checkpoint reproduced the saved probability drop.

Discovery used Spain, France, Germany, Japan, Egypt, and China. Holdout paraphrases used those same countries with new wording. Unseen-country prompts used Portugal, Poland, Austria, Norway, Sweden, and Finland. Each prompt begins with `The capital of Italy is Rome.` The two policies are `The capital of {country} is` and `{city} is the capital of`.

**E1. Internal structure.** On paraphrases of the discovery countries, the rhyme forecast and the bigram-neighbor forecast both scored **0.5747**. On unseen countries, the rhyme forecast used the mean discovery map for that policy and scored **0.7899**. The flat mean scored **0.7257**. The difference was **0.0642**, and the interval ran from **0.0346 to 0.0963**. The bigram neighbor scored **0.6773**. The two prompt forms are readable from the wording, so a conventional grouping by form can build the same policy mean.

**E2. Hidden features.** On held-out paraphrases, the residual probe, the best single neuron, the small sparse autoencoder, and the rhyme-policy direction each classified the policy at **1.000**. The policies were already linearly readable.

**E3. Hidden relationships.** On unseen countries, forward and reverse causal maps correlated at **0.4726**. Attention maps correlated at **0.4105**. Both readings are conventional. The comparison does not show a FractiSI relationship that those tools missed.

**E4. Competing policies.** On four switch prompts, GPT-2 answered the forward city every time. The switch causal map correlated with the forward map at **0.5906** and with the reverse map at **0.4789**. Ablating the forward heads raised the city probability on average. Ablating the reverse heads dropped it by **0.0617**. The sealed rule for a policy-specific handle did not pass.

**E5. Emergent structure.** Combined prompts stated one reverse fact and then asked a new capital. The model answered the queried city on all six. Heads whose combined causal score exceeded both single-prompt scores appeared on all six prompts. Zeroing those heads dropped the city probability by **0.2889**. Zeroing the queried country’s own heads dropped it by **0.4116**. The third-head test used ablation on the combined prompt itself.

**E6. Predictive visibility.** The sealed prediction was the discovery drop of the forecast heads. Mean absolute error was **0.1580** for the rhyme forecast and **0.1444** for the attention forecast. The interval for that difference crossed zero. Observed drops were **0.4054** for rhyme heads and **0.4085** for bigram-neighbor heads.

**E7. Weight intervention.** Five heads were zeroed in a copied checkpoint, saved, and reloaded. The rhyme-head edit and the bigram-neighbor edit both dropped the unseen capital probability by **0.3467**, because both forecasts selected the same five heads. The attention-head edit dropped it by **0.4050**. Every arm moved at least one unrelated prompt by more than **0.05**. A rank-one edit of the last MLP raised the Portugal capital probability from **0.608** to **0.999**, and the Italy probability moved by **0.187**.

**Qwen3-4B.** The same 36 prompts were answered correctly. On held-out paraphrases, the residual probe and the rhyme-policy direction each scored **1.000**. The best single neuron scored **0.833**. The small sparse autoencoder scored **0.750**. Full Qwen causal maps and weight edits were not run. Gemma 3 4B was not run because the repository is gated.

**Already known:** GPT-2 and Qwen3 weights are public. Attention, ablation, probes, sparse autoencoders, and weight edits are established methods.

**What this board adds:** a sealed seven-part test. The policy-mean forecast beat the flat mean on unseen countries. The other six tests did not show a FractiSI gain over the conventional comparison.

## Why the earlier boards asked a narrower question

Earlier boards ranked attention, carried a causal map across later windows of one novel, or tested paraphrase transfer on one capital wording. Those receipts stay in the suite. This board adds a reverse policy, unseen countries, a sealed drop prediction, and a reloaded weight edit.

## Measured receipt

| Test | Result |
|---|---|
| E1 paraphrase rhyme / bigram neighbor | 0.5747 / 0.5747 |
| E1 unseen-country rhyme / flat | 0.7899 / 0.7257 |
| E2 GPT-2 probe / neuron / SAE / rhyme direction | 1.000 / 1.000 / 1.000 / 1.000 |
| E3 unseen causal / attention cross-policy Spearman | 0.4726 / 0.4105 |
| E4 switch accuracy | 1.000 |
| E5 third-head drop / queried-head drop | 0.2889 / 0.4116 |
| E6 rhyme error / attention error | 0.1580 / 0.1444 |
| E7 rhyme-head drop / attention-head drop | 0.3467 / 0.4050 |
| Qwen3-4B answer accuracy | 36 / 36 |
| Qwen3-4B probe / neuron / SAE / rhyme direction | 1.000 / 0.833 / 0.750 / 1.000 |

## Methods

Data source: official Hugging Face weights `openai-community/gpt2`, snapshot `607a30d783dfa663caf39e06633721c8d4cfcd7e`, CPU, and `Qwen/Qwen3-4B` in bfloat16 for the bounded probe.

- Causal score: absolute change in the target logit after zeroing one head’s input slice to `c_proj`
- Rhyme key: policy and country, read from the prompt text
- Unseen-country rhyme forecast: mean discovery causal map for that policy
- Lexical neighbor: highest ordered-bigram Jaccard on the prompt body
- Weight edit: zero five `c_proj` head slices, save the checkpoint, reload, and measure
- Rank-one edit: add one outer product to the last MLP `c_proj`
- Preservation limit: absolute probability change of at most 0.05 on three unrelated prompts
- Improvement rule: higher mean and a paired bootstrap interval entirely above zero
- Seed `20261221`

Reproduce:

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_fsi_inside_001.py
python research/synthobs-fractisi-xray-expedition/scripts/run_fsi_inside_001.py
python research/synthobs-fractisi-xray-expedition/scripts/run_fsi_inside_001_qwen.py
```

Receipts: `data/fsi_inside_001_report.json` · `data/sealed_fsi_inside_001.json` · `data/fsi_inside_001_maps.json` · `data/fsi_inside_001_qwen_report.json`.

## Limits

This release instruments GPT-2 and runs a bounded Qwen3-4B probe. It does not run the full Qwen causal census, Gemma 3, full ROME, MEMIT, LoRA, or the Mechanistic Interpretability Benchmark. The small sparse autoencoder was trained on the discovery residuals only. The rhyme reader is a pattern reader for these prompt forms. After the run, E3 and E5 were unmarked as FractiSI wins because those scores did not compare FractiSI with a conventional baseline. The measured values were left unchanged.

## References

1. Radford, A. et al. (2019). Language Models are Unsupervised Multitask Learners. https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf
2. Meng, K. et al. (2022). Locating and Editing Factual Associations in GPT. https://rome.baulab.info/
3. Meng, K. et al. (2022). Mass-Editing Memory in a Transformer. https://memit.baulab.info/
4. Cunningham, H. et al. (2023). Sparse Autoencoders Find Highly Interpretable Features in Language Models. https://doi.org/10.48550/arXiv.2309.08600
5. Suite receipts. `research/synthobs-fractisi-xray-expedition/data/fsi_inside_001_report.json`

→ ∞^∞
