# FSI-INSIDE-001 · GPT-2

**Model:** `openai-community/gpt2` · **Seed:** `20261221` · **Elapsed:** 274.57s

## E1 · Internal structure

- Summary: Paraphrase FractiSI 0.5747 vs lexical 0.5747; unseen-country FractiSI 0.7899 vs flat 0.7257.
- Adds: **YES**

## E2 · Hidden features

- Summary: Holdout policy accuracy: probe 1.000, neuron 1.000, SAE 1.000, rhyme direction 1.000.
- Adds: **NO**

## E3 · Hidden relationships

- Summary: Holdout cross-policy causal Spearman 0.4726; attention 0.4105. Causal and attention are both conventional views.
- Adds: **NO**

## E4 · Competing policies

- Summary: Switch accuracy 1.000; causal similarity to forward 0.5906 and reverse 0.4789.
- Adds: **NO**

## E5 · Emergent structure

- Summary: Third-structure heads found on 6 of 6 prompts; third-head drop 0.2889. The test used conventional ablation on the combined prompt.
- Adds: **NO**

## E6 · Predictive visibility

- Summary: Mean absolute prediction error: FractiSI 0.1580, best conventional attention 0.1444.
- Adds: **NO**

## E7 · Weight intervention

- Summary: Reloaded FractiSI head edit drop 0.3467; lexical edit drop 0.3467; preserved False.
- Adds: **NO**

Wins: e1_internal_structure

E3 and E5 labels were corrected after the run. The measured values were left unchanged.

→ ∞^∞
