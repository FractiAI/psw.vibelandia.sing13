# Inside visibility · GPT-2

**Model:** `openai-community/gpt2` · **Seed:** `20261221` · **Elapsed:** 151.38s

## E1 · Same answer, different relation

- Same emitted city: **6** of 6
- Causal Spearman: **0.4791**
- Attention Spearman: **0.6518**
- Attention minus causal: **0.1727** · separated: **YES**

## E2 · Paraphrase recognition

- Rhyme: **12** of 12
- Bag of words: **6** of 12
- Bigrams: **6** of 12

## E3 · Paraphrase causal transfer

- Accuracy: **1.000**
- Rhyme: **0.5723**
- Best baseline `flat`: **0.6669**
- Rhyme minus best: **-0.0946** · adds: **NO**

## E4 · Distractor causal transfer

- Accuracy: **1.000**
- Rhyme recognition: **6** of 6
- Bag of words: **2** of 6
- Rhyme: **0.5555**
- Distractor map: **0.5339**
- Best baseline `flat`: **0.5833**
- Rhyme minus best: **-0.0278** · adds: **NO**

## E5 · Paraphrase intervention

- Rhyme drop: **0.3297**
- Lexical-neighbor drop: **0.2562**
- Attention drop: **0.1183**
- Random drop: **0.0183**
- Adds: **YES**

## E6 · Distractor intervention

- Rhyme drop: **0.2605**
- Distractor-head drop: **0.2879**
- Attention drop: **0.2023**
- Random drop: **-0.1223**
- Adds: **NO**

Inside-visibility wins: e5_paraphrase_intervention

→ ∞^∞
