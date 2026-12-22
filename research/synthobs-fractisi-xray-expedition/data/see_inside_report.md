# FractiSI · See inside GPT-2

**Question:** Can we see better inside an AI model using FractiSI?  
**Model:** `openai-community/gpt2` · **Device:** `cpu` · **Seed:** `20261221`  
**Text:** Pride and Prejudice, Project Gutenberg 1342 · **Elapsed:** 221.1s

## What seeing inside measured

Each window is 32 tokens of real book text. The model reads the first 31 tokens, and the target is the book's next token. Zeroing one head's contribution to the attention output changes that token's logit. The size of the change is the head's causal score.

Holdout next-token accuracy: **0.417**  
Holdout targets that are punctuation: **0.167**  
Top causal heads on held-out windows: `L0H0` 54.247, `L5H1` 28.201, `L0H10` 26.745, `L11H8` 17.726, `L0H7` 12.830  
Share of total causal score in those five heads: **0.305**  
Spearman between previous-token attention and the causal map: **0.2874**  
Spearman between narration and dialogue causal maps: **0.6969**

## Did FractiSI see better than a flat forecast?

Forecasts were sealed from 24 earlier windows before 24 later windows were measured. Flat averages every training window. FractiSI keeps a nest for narration and a nest for dialogue.

| Holdout family | Flat Spearman | FractiSI Spearman | Flat top-5 | FractiSI top-5 | Attention vs causal |
|----------------|--------------:|------------------:|-----------:|---------------:|--------------------:|
| `narration` | 0.8618 | 0.8654 | 1.00 | 1.00 | 0.3303 |
| `dialogue` | 0.7558 | 0.7517 | 0.80 | 0.80 | 0.2493 |

- Mean Spearman: flat **0.8088** · FractiSI **0.8085** · random **-0.0206**
- Window-level mean difference (FractiSI − flat): **-0.0001** · bootstrap 95% interval **[-0.0036, 0.0036]**
- FractiSI saw better: **NO**
- A flat forecast of the causal map stayed above random: **YES**

## Honesty

- Real GPT-2 weights and public-domain running text.
- The primary score is causal effect, not attention rank.
- Improvement requires a higher mean holdout Spearman and a paired bootstrap interval above zero.
- Earlier induction receipts remain in this folder.

→ ∞^∞
