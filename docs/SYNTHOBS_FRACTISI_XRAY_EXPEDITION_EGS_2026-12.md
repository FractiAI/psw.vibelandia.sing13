# Can We See Better Inside GPT-2 Using FractiSI?

**Short answer: No.** We can see which GPT-2 heads move the next-token score on real Pride and Prejudice text. A flat forecast of that causal map scored Spearman 0.809 on held-out windows. FractiSI scored 0.808. The window-level difference was −0.0001, and its 95% interval crossed zero.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | `research/synthobs-fractisi-xray-expedition/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Trigger** | Dario Amodei · [*60 Minutes*](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k) · 2026-12-13 |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Real-text causal board · 2026-12-21 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Scope | One open model, GPT-2, on public-domain book text | Closed frontier models, or an Anthropic partnership |
| Measured | Official HF `openai-community/gpt2`; 144-head ablation on 24 held-out windows | That attention rank is the causal map |
| Finding | Flat Spearman **0.809**; FractiSI **0.808**; random **−0.021** | That FractiSI saw the causal map better than the flat forecast |
| Known | Open weights, readable attention, and head ablation | That those methods were invented here |
| Shelf | Application companion | ENGINE_SHELF pin |

## Abstract

The question is whether FractiSI lets us see better inside an AI model. Earlier boards asked a narrower question: whether a nested forecast ranked GPT-2 attention heads better than a flat average on generated induction prompts. Attention rank and causal effect are different measurements, and those prompts were generated. This board uses official GPT-2 weights and running text from *Pride and Prejudice*. For each 32-token window, the model reads the first 31 tokens and the target is the book’s next token. Zeroing one head’s contribution to the attention output changes that token’s logit. The size of the change is the head’s causal score.

On 24 held-out windows, the largest mean causal scores were `L0H0` **54.25**, `L5H1` **28.20**, and `L0H10` **26.75**. Those five leading heads held **30.5%** of the total absolute change, so the map is spread across the 144 heads. Previous-token attention named a different leading set, headed by `L4H11`, and correlated with the causal map at Spearman **0.287**.

Forecasts were sealed from 24 earlier windows before the held-out windows were measured. The flat forecast, the mean causal map of the training windows, predicted the held-out map at Spearman **0.8088**. FractiSI, which nests narration and dialogue and transfers by a rhyme weight, scored **0.8085**. A random ranking scored **−0.0206**. Across 24 windows the mean FractiSI-minus-flat difference was **−0.0001**, with a bootstrap 95% interval of **−0.0036 to 0.0036**. Both forecasts named the same five leading heads. FractiSI did not see better.

**Already known:** GPT-2 weights are public, attention can be read, and ablating a head measures its causal effect. Attention strength and causal effect can disagree. Induction heads on generated prompts are a standard GPT-2 probe.

**What this board adds:** a sealed comparison, on real book text, of whether FractiSI grouping predicts a full-head causal map better than a flat average of the same measurements. The map was visible and predictable. The nested forecast did not improve it.

## Why the earlier boards were the wrong test

The 14 December board trained on one induction family, so the FractiSI ranking was a constant multiple of the flat mean and tied at Spearman 0.963 by construction. The repaired induction board let the rankings differ. Flat scored 0.950 and FractiSI scored 0.945. That board still ranked attention on generated prompts. It did not measure which heads move the next token on real text, which is the seeing-inside question.

Those receipts stay in the suite:
`data/real_xray_empirical_report.2026-12-14.json` and `data/real_xray_empirical_report.induction-v2.json`.

## What we can see

Each window is 32 tokens from the novel. The model reads 31 tokens. The target is the next token Austen wrote. Holdout next-token accuracy was **0.417**. Sixteen percent of holdout targets were punctuation; the rest were word pieces such as ` go` and ` employed`.

| Held-out measurement | Result |
|---|---|
| Leading causal heads | `L0H0` 54.25 · `L5H1` 28.20 · `L0H10` 26.75 · `L11H8` 17.73 · `L0H7` 12.83 |
| Share of causal score in those five heads | 0.305 |
| Leading previous-token attention heads | `L4H11` · `L2H2` · `L1H0` · `L3H2` · `L3H7` |
| Attention vs causal Spearman | 0.287 |
| Narration vs dialogue causal Spearman | 0.697 |
| Flat forecast of the held-out causal map | 0.809 |
| Random ranking | −0.021 |

A live recompute of the first held-out window matched the receipt: the same five causal heads, Spearman 0.5839 against the sealed flat forecast, and top absolute change 56.8542.

## Did FractiSI see better?

Flat averages every training window. FractiSI keeps one nest for windows with a quotation mark and one nest for windows without, then transfers with weight 1.0 for the same family and 0.45 for the other family. Forecasts were sealed at 11:21 AM PT on 2026-12-21, before holdout windows were measured.

| Holdout family | Flat Spearman | FractiSI Spearman | Flat top-5 overlap | FractiSI top-5 overlap |
|---|---:|---:|---:|---:|
| Narration | 0.862 | 0.865 | 1.00 | 1.00 |
| Dialogue | 0.756 | 0.752 | 0.80 | 0.80 |

Mean Spearman was **0.8088** flat and **0.8085** FractiSI. The predeclared improvement rule required a higher mean Spearman and a paired bootstrap interval entirely above zero. That rule did not pass.

## Method

- Model: `openai-community/gpt2`, snapshot `607a30d783dfa663caf39e06633721c8d4cfcd7e`, 124,439,808 parameters, eager attention, CPU
- Text: Project Gutenberg ebook 1342, SHA-256 `81300b79e8a8d65ac530a97578417d06137e3bbc90622a10a65e5036183d2500`
- Windows: non-overlapping 32-token spans; first 12 narration and first 12 dialogue windows train; the next 12 of each family are held out
- Causal score: absolute change in the book’s next-token logit after zeroing that head’s input slice to `c_proj`; weights restored after each forward
- Seed `20261221`

Reproduce:

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_see_inside_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_see_inside_board.py
```

Receipts: `data/see_inside_report.json` · `data/sealed_see_inside_forecasts.json` · `data/pride_and_prejudice_windows.json`.

## Limits

This is GPT-2 on 48 windows from one novel. The nested organizer is a Python mirror of FractiSI nest and rhyme habits, not the production Gateway binary. Next-token accuracy on the held-out windows was 0.417, so the causal map describes the model’s scores even when the model missed the book’s next token. Closed-model internals are outside this board.

## Related

- Suite · `research/synthobs-fractisi-xray-expedition/`
- Frontier World Model · `/whitepaper/frontier-world-model-fractisi`
- Amodei · [*60 Minutes*](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k)

→ ∞^∞
