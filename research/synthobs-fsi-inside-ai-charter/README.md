# FSI Inside AI charter run

Sealed question: do Fractal X-Ray and Experiments 1 through 8 show an organizational visibility difference beyond the matched interpretability stack?

Short answer: **No.** On Qwen3-4B, which answered every holdout capital, FractiSI did not beat the matched baselines on the sealed visibility rule.

## What ran

Primary model: Qwen3-4B, eager attention, bfloat16. Discovery countries France through Portugal. Holdout countries Ireland through Thailand. Seal: `data/seal_corrected.json`, sealed 2026-12-23 9:10 AM PT.

The five-layer engine recorded instrumentation, fingerprints, recursive trees, honeycomb neighbors, frozen predictions, and intervention scores.

Baselines on Qwen3-4B: residual activations, a local sparse autoencoder, clustering, attention, ablation, CKA, and persistent homology. Neuronpedia has no public Qwen3-4B SAE.

GPT-2 stack receipt: TransformerLens, Neuronpedia sparse-autoencoder features, clustering, CKA, and persistent homology. Receipt: `data/gpt2_stack_report.json`. GPT-2 holdout capital hit rate was 0.0, so that receipt is the named stack run, not the primary visibility test.

The first GPT-2 charter report is kept as `data/charter_report_invalid_scoring.json`. It is not a result. GPT-2 missed the capital, the X-ray band was chosen by raw activation separation, and Experiments 2 and 7 used discovery ablation as the FractiSI predictor.

## Holdout result

| Test | FractiSI | Matched baseline | Difference |
|---|---|---|---|
| Fractal X-Ray band gap | 0.533 at layers 0-5 | Activation 0.533 at layers 0-5. Homology 0.160 at layers 30-35. Shuffle 0.016 | Tie with activation |
| Experiment 1, family | 0.875 | Activation 1.0, SAE 1.0, clustering 1.0 | No |
| Experiment 2, holdout ablation drop | 20.17 at layer 35 | Attention 13.52 at layer 0. Residual step 20.17 at layer 35. Discovery ablation 22.62 at layer 24 | No |
| Experiment 3, paraphrase identity gap | 0.001 | Activation 0.189. SAE 0.196 | No |
| Experiment 4, identity across attention policies | 1/12 | Activation 1/12 | Tie |
| Experiment 5, pathway prediction | 0.833 | Attention 0.917 | No |
| Experiment 6, non-additive third structure | 0/12 | Residual 0/12 | Tie |
| Experiment 7, absolute prediction error | 1.10 | Attention 1.96, interval includes zero. Residual step 1.10. Discovery ablation 3.07 | No |
| Experiment 8, cross-model | Fingerprint rhyme 0.910. Causal-profile rhyme -0.184 | CKA 0.573. GPT-2 capital hit rate 0.0 | No functional correspondence |

Capability: Qwen3-4B discovery and holdout direct hit rate 1.0.

## What the measurements showed

Fractal X-Ray found that direct and reverse capital prompts separate most in layers 0-5, and the holdout gap collapsed after the layer order was reversed. Activation separation selected the same band.

Experiment 2 and Experiment 7 selected the last layer. The residual-step baseline selected the same layer. Ablating the discovery causal layer, layer 24, reduced the holdout capital logit more than ablating layer 35.

The paraphrase fingerprint barely distinguished a country from the next country. Activation matching and the sparse autoencoder did distinguish them.

Masking attention to the country token changed the capital logit. Neither the fingerprint nor the activation recovered which country the masked state belonged to.

On the two-country prompts, masking the asked country reduced the capital logit more than masking the other country on 11 of 12 items. Attention predicted that pathway at least as well as the FractiSI trajectory score.

The combined prompt stayed close to the average of the two separate fingerprints and residuals. No third non-additive structure appeared.

Cross-model fingerprint rhyme was high. The causal ablation profiles did not rhyme, and GPT-2 did not produce the capital.

## Limits

The holdout has 12 countries, so the intervals are exploratory. A tie is not a visibility difference. Predicting or matching a fact that activation, attention, or ablation already recovered is calibration.

Experiment 1 country classification trained on discovery countries and tested on different holdout countries, so its 0.0 accuracy is not a valid readout. The valid identity check is Experiment 3.

Experiment 6 restoration used a tight logit tolerance and passed on 2 of 12 items. Restoration is not established.

This run does not show that FractiSI and current tools have the same visibility on every internal fact. It shows that these charter tests did not find a fact the matched baselines missed.

Receipts: `data/charter_report.json`, `data/gpt2_stack_report.json`, `data/world_state.json`.
