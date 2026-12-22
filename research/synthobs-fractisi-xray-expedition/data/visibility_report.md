# Visibility beyond today · GPT-2

**Question:** Where do we have visibility beyond today's views of GPT-2?  
**Model:** `openai-community/gpt2` · **Seed:** `20261221` · **Elapsed:** 298.8s

Training used 32 opening windows. Holdout used 32 windows from the second half of *Pride and Prejudice*. Forecasts and hidden-head masks were sealed first.

## Forecast of the later causal map

| View | Mean Spearman with the later causal map |
|---|---:|
| Today's attention on the later window | 0.1396 |
| Flat carry-forward of earlier ablations | 0.5505 |
| FractiSI carry-forward | 0.5531 |

- Flat minus attention: **0.4110** · interval **[0.3818, 0.4390]** · beyond attention: **YES**
- FractiSI minus attention: **0.4135** · interval **[0.3854, 0.4415]** · beyond attention: **YES**
- FractiSI minus flat: **0.0026** · interval **[-0.0046, 0.0097]** · FractiSI adds: **NO**

## Hidden-head reconstruction

Half of each later window's heads stayed hidden. Scores below use only those hidden heads.

| Fill | Mean Spearman on hidden heads |
|---|---:|
| Historical mean | 0.5498 |
| Later-window attention | 0.1662 |
| FractiSI forecast | 0.5510 |

- FractiSI minus historical mean: **0.0012** · interval **[-0.0078, 0.0097]** · adds: **NO**

## Where the views differ

| Family | Attention | Flat | FractiSI | Hidden mean | Hidden FractiSI |
|---|---:|---:|---:|---:|---:|
| `narration` | 0.1697 | 0.5574 | 0.5789 | 0.5620 | 0.5841 |
| `dialogue` | 0.1095 | 0.5437 | 0.5273 | 0.5376 | 0.5180 |

| Layers | Attention | Flat | FractiSI |
|---|---:|---:|---:|
| early | -0.1141 | 0.5051 | 0.5046 |
| middle | -0.0519 | 0.3630 | 0.3676 |
| late | 0.2638 | 0.5450 | 0.5441 |

Windows where attention Spearman was below 0.3: **29** of 32.

→ ∞^∞
