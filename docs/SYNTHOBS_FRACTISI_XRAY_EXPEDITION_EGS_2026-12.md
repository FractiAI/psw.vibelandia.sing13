# Does Rhyme Awareness See Inside GPT-2 Where Current Tools Miss?

**Short answer: Yes, on one intervention.** On paraphrased capital prompts, heads locked from the rhyme-matched source dropped the city probability by 0.330. Heads locked from the word-overlap neighbor dropped it by 0.256. The difference was 0.074, and the interval ran from 0.002 to 0.154. The matched causal map scored Spearman 0.572, and the flat mean scored 0.667.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | `research/synthobs-fractisi-xray-expedition/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Inside-visibility board · 2026-12-21 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Scope | GPT-2 on sealed capital, largest-city, paraphrase, and distractor prompts | Closed frontier models |
| Recognition | Rhyme matched **12/12** paraphrases; bag of words and bigrams matched **6/12** | That matching a prompt is already a causal reading |
| Intervention | Rhyme heads dropped probability by **0.330**; neighbor heads by **0.256**; interval **0.002 to 0.154** | That the margin is large, or that every paraphrase moved the same way |
| Causal forecast | Rhyme **0.572**; flat mean **0.667**; difference **−0.095**, interval **−0.146 to −0.039** | That rhyme predicted the paraphrase head map better |
| Distractor | The model answered the queried capital on **6/6**; rhyme forecast **0.556**; flat **0.583** | That rhyme followed the queried country better than the flat mean |
| Known | Attention, ablation, word overlap, and bigrams | That those methods were invented here |

## Abstract

The question is where a rhyme reading sees organization inside GPT-2 that current tools miss. Current tools on this board are bag-of-words overlap, ordered bigrams, previous-token attention, a flat mean of discovery causal maps, and the causal map of the nearest discovery prompt. Rhyme reads the relation and the queried country from the prompt text. Two prompts rhyme when that relation and country match.

Six tests were sealed in the script before the run. Discovery maps were measured first. Paraphrase and distractor forecasts were sealed at 8:59 PM PT on 2026-12-21. Those holdout maps were measured after the seal. A live recompute of the Spain paraphrase matched the saved prediction and three causal scores. A live recompute of the Germany “capital city” intervention matched the saved base probability and both probability drops.

**E1. Same answer, different relation.** For each of six countries, the capital prompt and the largest-city prompt emitted the same city. Attention maps correlated at **0.6518**. Causal maps correlated at **0.4791**. The attention-minus-causal gap was **0.1727**, with interval **0.107 to 0.231**. Ablation separated the two prompts more than attention did. The words “capital” and “largest” already mark the prompts as different.

**E2. Paraphrase recognition.** Rhyme matched the capital source on **12/12**. Bag-of-words overlap and bigrams each matched **6/12**. Both overlap tools chose “Spain’s largest city is” for “Spain’s capital city is.”

**E3. Paraphrase causal transfer.** The model answered the sealed city on all 12 paraphrases. The rhyme forecast scored **0.5723**. The flat mean scored **0.6669**. The difference was **−0.0946**, and the interval ran from **−0.1463 to −0.0387**. Bag-of-words and bigram neighbors each scored **0.6551**. Copying the matched source equaled the rhyme forecast.

**E4. Distractor causal transfer.** Each prompt stated one country’s capital, then asked for another country’s capital. The model answered the queried capital on **6/6**. Rhyme named the queried source on **6/6**. Bag-of-words overlap and bigrams named it on **2/6**, and chose the distractor country on **4/6**. The rhyme forecast scored **0.5555**. The flat mean scored **0.5833**. The difference was **−0.0278**, and the interval ran from **−0.0577 to −0.0007**.

**E5. Paraphrase intervention.** Five heads were locked from the rhyme-matched capital map, from the word-overlap neighbor’s map, from attention on the paraphrase, and from a random draw. Zeroing the rhyme heads dropped the city probability by **0.3297**. Neighbor heads dropped it by **0.2562**. Attention heads dropped it by **0.1183**. Random heads dropped it by **0.0183**. Rhyme minus the neighbor was **0.0735**, with interval **0.0022 to 0.1540**. On the six “In {country}, the capital is” prompts, overlap chose the capital source, so the two locks matched. On the Japan “capital city” prompt, the capital map and the largest-city map shared the same five heads, and the drops matched. France’s decoy heads dropped the probability slightly more than the rhyme heads. Germany, Egypt, and Russia supplied most of the gain.

**E6. Distractor intervention.** Heads locked from the queried country’s capital map dropped the city probability by **0.2605**. Heads locked from the distractor country’s map dropped it by **0.2879**. Attention heads dropped it by **0.2023**. The rhyme-minus-distractor interval crossed zero. On Spain, Japan, Egypt, and Russia, the two capital maps shared the same five heads, so those drops matched. France’s distractor heads dropped the probability by 0.546, and the queried-country heads changed it by −0.003. Germany’s queried-country heads dropped it by 0.252, and the distractor heads changed it by −0.132.

**Already known:** GPT-2 weights are public. Attention can be read. Ablating a head measures its causal effect. Word overlap and bigrams compare prompts without a rhyme reader.

**What this board adds:** six sealed tests. Rhyme recognized paraphrases and distractor queries that overlap tools missed. On the paraphrase intervention, the rhyme-locked heads moved the answer more than the neighbor-locked heads. The rhyme forecasts of the causal maps scored below the flat mean.

## Why the earlier boards asked a narrower question

The previous rhyme board tested paraphrase recognition, causal transfer, name swaps, and an intervention against attention heads locked from the source prompt. That intervention did not beat attention. This board adds bigrams, a flat mean that includes largest-city maps, distractor prompts, and an intervention against the heads of the word-overlap neighbor. The earlier receipts remain in the suite.

## Measured receipt

| Test | Result |
|---|---|
| E1 causal Spearman, same city, different relation | 0.4791 |
| E1 attention Spearman | 0.6518 |
| E2 rhyme / bag of words / bigrams | 12 / 6 / 6 of 12 |
| E3 rhyme causal Spearman | 0.5723 |
| E3 flat causal Spearman | 0.6669 |
| E4 rhyme recognition / overlap recognition | 6 / 2 of 6 |
| E4 rhyme causal Spearman | 0.5555 |
| E4 flat causal Spearman | 0.5833 |
| E5 rhyme / neighbor / attention / random drop | 0.3297 / 0.2562 / 0.1183 / 0.0183 |
| E6 rhyme / distractor / attention / random drop | 0.2605 / 0.2879 / 0.2023 / −0.1223 |

## Methods

Data source: official Hugging Face weights `openai-community/gpt2`, snapshot `607a30d783dfa663caf39e06633721c8d4cfcd7e`, CPU. Each prompt begins with `The capital of Italy is Rome.` Countries are Spain, France, Germany, Japan, Egypt, and Russia. Discovery prompts are `The capital of {country} is` and `{country}'s largest city is`. Paraphrases are `{country}'s capital city is` and `In {country}, the capital is`. Distractor prompts state the previous country’s capital, then ask for the queried country’s capital.

- Causal score: absolute change in the target logit after zeroing one head’s input slice to `c_proj`
- Rhyme key: relation and queried country, read from the prompt text
- Overlap neighbors: highest bag-of-words Jaccard, and highest bigram Jaccard, among discovery prompts
- Intervention: zero five heads together and measure the drop in the target probability
- Improvement rule: higher mean and a paired bootstrap interval entirely above zero
- Seed `20261221`

Reproduce:

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_inside_visibility_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_inside_visibility_board.py
```

Receipts: `data/inside_visibility_report.json` · `data/sealed_inside_visibility.json` · `data/inside_visibility_maps.json`.

## Limits

This is one open model and a small sealed prompt set. The rhyme reader is a pattern reader for these prompt forms. It is a Python mirror of role matching, not the production Gateway binary. The intervention win is one comparison, with an interval that starts just above zero, and the six paraphrases did not move alike. On these six countries the capital and the largest city are the same city, so E1 compares two routes to one answer. Closed-model internals are outside this board.

## References

1. Radford, A. et al. (2019). Language Models are Unsupervised Multitask Learners. https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf
2. Wang, K. et al. (2022). Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small. https://doi.org/10.48550/arXiv.2211.00593
3. Michel, P., Levy, O., and Neubig, G. (2019). Are Sixteen Heads Really Better than One? https://doi.org/10.48550/arXiv.1905.10650
4. Vig, J. and Belinkov, Y. (2019). Analyzing the Structure of Attention in a Transformer Language Model. https://doi.org/10.18653/v1/W19-4828
5. Suite receipts. `research/synthobs-fractisi-xray-expedition/data/inside_visibility_report.json`

→ ∞^∞
