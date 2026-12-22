# Does Rhyme Awareness See Inside GPT-2 Where Current Tools Miss?

**Short answer: No for the causal map. Yes for one matching task.** A sealed role reader matched 12 of 12 paraphrased capital prompts to the discovery source. Nearest word overlap matched 6 of 12. Transferring the matched source map predicted the paraphrase causal map at Spearman 0.572. Transferring the lexical decoy map scored 0.655. The rhyme forecast did not beat that baseline.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | `research/synthobs-fractisi-xray-expedition/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Rhyme-visibility board · 2026-12-21 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Scope | GPT-2 on sealed capital and name-swap prompts | Closed frontier models |
| Recognition | Rhyme matched **12/12** paraphrase sources; word overlap matched **6/12** | That matching a prompt is already a causal reading |
| Causal forecast | Rhyme **0.572**; lexical decoy **0.655**; difference **−0.083**, interval **−0.132 to −0.035** | That rhyme predicted the paraphrase head map better |
| Role swap | Answers changed on **6/6** pairs; attention Spearman **0.994**; causal Spearman **0.802** | That rhyme was required to notice the word-order change |
| Intervention | Locked heads dropped target probability by **0.386**; random heads by **0.018** | That those heads beat the attention-head intervention |
| Known | Attention, ablation, and word overlap | That those methods were invented here |

## Abstract

The question is where rhyme-based awareness sees organization inside GPT-2 that current tools miss. Current tools on this board are word overlap, previous-token attention, a flat mean of discovery causal maps, and the causal map of a paired source prompt. Rhyme is a sealed reader of the prompt’s relation and fillers. Two prompts rhyme when the relation and the country, or the giver and recipient, match. They do not rhyme when the wording overlaps and the fillers change.

Forecasts and the intervention heads were sealed at 8:40 PM PT on 2026-12-21. Holdout causal maps were measured after that seal. A live recompute of the Spain paraphrase matched the saved prediction and three causal scores.

On 12 paraphrases, the role reader recovered the discovery capital prompt every time. Nearest word overlap recovered it on the 6 prompts of the form “In Spain, the capital is,” and chose “Spain’s largest city is” for the 6 prompts of the form “Spain’s capital city is.” That is a matching gain over bag-of-words overlap.

The matching gain did not become a better causal forecast. The rhyme forecast, which copies the matched capital prompt, scored Spearman **0.5723**. The lexical neighbor scored **0.6551**. The difference was **−0.0828**, and the bootstrap interval ran from **−0.1324 to −0.0346**. The flat discovery mean scored **0.5965**. Copying the paired source scored **0.5723**, the same as rhyme, because rhyme always found that source. Holdout next-token accuracy was **1.000**. Attention on the paraphrase correlated with its own causal map at **0.0783**.

On 6 name-swap pairs, every word was shared, the model’s answer changed every time, and every answer was the other name. Previous-token attention maps correlated at **0.9939**. Causal maps correlated at **0.8020**. Ordered word pairs overlapped at **0.333**, so a reader of word order already sees that the prompts differ. Bag-of-words overlap and attention similarity do not.

The locked intervention heads were `L0H10`, `L11H8`, `L5H1`, `L5H5`, and `L11H11`. Zeroing them on the paraphrases dropped the capital city’s probability by **0.3858**. Zeroing five random heads dropped it by **0.0183**. Zeroing the source prompt’s top attention heads dropped it by **0.3785**. The rhyme-minus-attention interval crossed zero.

**Already known:** GPT-2 weights are public. Attention can be read. Ablating a head measures its causal effect. Word overlap and word order can be compared without a rhyme reader.

**What this board adds:** a sealed test of whether role matching sees a paraphrase that bag-of-words overlap misses, and whether that match forecasts the paraphrase’s causal head map. The match succeeded. The causal forecast did not beat the lexical decoy.

## Why the earlier boards asked a different question

The induction boards ranked attention on generated prompts. The nearby-window board and the chapter-shift board asked whether a narration-and-dialogue average predicted a GPT-2 causal map better than a flat average. Those boards did not change the wording of the same relation, and they did not place a lexical decoy beside the source. Their receipts remain in the suite. The chapter-shift board found that a flat carry-forward saw later head effects better than attention, and that the family average did not beat that carry-forward.

## Measured receipt

| View | Holdout causal Spearman |
|---|---:|
| Rhyme match, then copy the source map | 0.5723 |
| Copy the paired source map | 0.5723 |
| Flat discovery mean | 0.5965 |
| Lexical nearest neighbor | 0.6551 |
| Attention on the paraphrase itself | 0.0783 |

| Recognition | Hits |
|---|---:|
| Rhyme | 12 / 12 |
| Lexical nearest neighbor | 6 / 12 |

| Role-swap reading | Result |
|---|---:|
| Bag-of-words Jaccard | 1.000 |
| Ordered-pair overlap | 0.333 |
| Answers changed | 6 / 6 |
| Attention Spearman | 0.9939 |
| Causal Spearman | 0.8020 |

| Intervention | Mean probability drop |
|---|---:|
| Locked causal heads | 0.3858 |
| Source attention heads | 0.3785 |
| Random heads | 0.0183 |

## Methods

Data source: official Hugging Face weights `openai-community/gpt2`, snapshot `607a30d783dfa663caf39e06633721c8d4cfcd7e`, CPU. Each capital prompt begins with the sealed prefix `The capital of Italy is Rome.` Discovery prompts are `The capital of {country} is` and `{country}'s largest city is` for Spain, France, Germany, Japan, Egypt, and Russia. Holdout prompts are `{country}'s capital city is` and `In {country}, the capital is`. The causal target is the sealed capital city. Name-swap prompts use the form `When A and B went to the store, B gave a drink to`.

- Causal score: absolute change in the target logit after zeroing one head’s input slice to `c_proj`
- Rhyme key: relation and filler, read from the prompt text by a sealed pattern
- Lexical neighbor: highest bag-of-words Jaccard among discovery prompts
- Improvement rule: higher mean and a paired bootstrap interval entirely above zero
- Seed `20261221`

Reproduce:

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_rhyme_visibility_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_rhyme_visibility_board.py
```

Receipts: `data/rhyme_visibility_report.json` · `data/sealed_rhyme_visibility.json` · `data/rhyme_visibility_maps.json`.

## Limits

This is one open model and a small sealed prompt set. The rhyme reader is a pattern reader for these prompt forms. It is a Python mirror of role matching, not the production Gateway binary. Bag-of-words overlap ignores word order. The earlier chapter-shift result remains a separate receipt. Closed-model internals are outside this board.

## References

1. Radford, A. et al. (2019). Language Models are Unsupervised Multitask Learners. https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf
2. Wang, K. et al. (2022). Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small. https://doi.org/10.48550/arXiv.2211.00593
3. Michel, P., Levy, O., and Neubig, G. (2019). Are Sixteen Heads Really Better than One? https://doi.org/10.48550/arXiv.1905.10650
4. Vig, J. and Belinkov, Y. (2019). Analyzing the Structure of Attention in a Transformer Language Model. https://doi.org/10.18653/v1/W19-4828
5. Suite receipts. `research/synthobs-fractisi-xray-expedition/data/rhyme_visibility_report.json`

→ ∞^∞
