# Rhyme visibility · GPT-2

**Model:** `openai-community/gpt2` · **Seed:** `20261221` · **Elapsed:** 161.17s

## Recognition of a paraphrased capital prompt

- Rhyme matched the discovery source on **12** of 12
- Lexical nearest neighbor matched on **6** of 12

## Blind transfer of the causal map

- Holdout next-token accuracy: **1.000**
- Lexical neighbor picked a decoy on **0.500** of holdout prompts
- Rhyme Spearman: **0.5723**
- Lexical Spearman: **0.6551**
- Flat Spearman: **0.5965**
- Copy-source Spearman: **0.5723**
- Attention vs causal on the holdout prompt: **0.0783**
- Rhyme minus best baseline (`lexical`): **-0.0828** · interval **[-0.1324, -0.0346]** · adds: **NO**

## Role swap with overlapping words

- Mean token Jaccard: **1.000**
- Lexical rule called the pair the same on **6** of 6
- Rhyme called the pair the same on **0** of 6
- Model outputs differed on **6** of 6
- Mean causal Spearman across the swap: **0.8020**
- Mean attention Spearman across the swap: **0.9939**

## Intervention

- Locked heads: L0H10, L11H8, L5H1, L5H5, L11H11
- Mean target-probability drop, rhyme heads: **0.3858**
- Attention heads: **0.3785**
- Random heads: **0.0183**
- Rhyme minus attention drop: **0.0073** · adds: **NO**

→ ∞^∞
