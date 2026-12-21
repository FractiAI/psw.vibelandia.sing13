# Can We See GPT-2 Head Effects Beyond Today's Attention View?

**Short answer: Beyond attention, yes. Beyond a flat causal carry-forward, no.** On later chapters of *Pride and Prejudice*, reading attention on the window itself matched the causal head map at Spearman 0.1396. A causal map measured on the opening chapters and carried forward matched at 0.5505. FractiSI scored 0.5531 and did not beat that flat carry-forward.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | `research/synthobs-fractisi-xray-expedition/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Visibility-beyond-today board · 2026-12-21 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Scope | GPT-2 on public-domain book text | Closed frontier models |
| Today | Attention on the later window; ablation of that window as ground truth | That attention is a causal measurement |
| Beyond attention | Flat carry-forward **0.5505** vs attention **0.1396**; difference **0.4110**, interval **0.3818 to 0.4390** | That this requires FractiSI |
| FractiSI | **0.5531** vs flat **0.5505**; interval crosses zero | That FractiSI added visibility |
| Known | Attention can disagree with causal effect; ablation measures that effect | That those methods were invented here |

## Abstract

The question is where we can see inside GPT-2 beyond the views already available today. Today's cheap view is the attention pattern on the text in front of the model. Today's full view is to zero each head and measure the change in the next-token score. A useful further view is a forecast, sealed before the later text is measured, that predicts which heads will move that score.

This board uses official GPT-2 weights and *Pride and Prejudice*. Training windows come from the opening half of the novel. Holdout windows come from the second half, starting near Darcy's later appearance. For each later window, the model reads 31 tokens and the target is the book's next token. Zeroing one of the 144 heads changes that token's logit.

Attention read on the later window matched that window's causal map at Spearman **0.1396**. In layers 0–3 the match was **−0.1141**. In 29 of 32 later windows, attention Spearman was below 0.3. A flat average of causal maps from the opening windows, sealed before the later windows were measured, matched at **0.5505**. The gain over attention was **0.4110**, with a bootstrap interval from **0.3818 to 0.4390**. The same carry-forward reconstructed 72 hidden heads on each later window at **0.5498**, against **0.1662** for filling those heads from attention.

FractiSI nested narration and dialogue and scored **0.5531**. The difference from the flat carry-forward was **0.0026**, and the interval ran from **−0.0046 to 0.0097**. On hidden heads FractiSI scored **0.5510**, and that difference from the historical mean also crossed zero. FractiSI did not add visibility beyond the flat causal carry-forward.

**Already known:** GPT-2 weights are public. Attention can be read without ablation. Ablating a head measures its causal effect. Attention strength and causal effect can disagree.

**What this board adds:** a sealed chapter-shift test that locates the gain. The visibility beyond today's attention view is the carried-forward causal map, especially in early and middle layers where attention ranks the wrong heads. FractiSI grouping did not improve that map.

## Why the earlier boards missed this

The induction boards ranked attention on generated prompts. The nearby-window board compared FractiSI with a flat causal average and found 0.8085 versus 0.8088. That comparison never asked whether either forecast saw more than the later window's own attention, and it never hid heads. Those receipts remain in the suite.

## Measured receipt

Forecasts and hidden-head masks were sealed at 11:36 AM PT on 2026-12-21. Later windows were measured after that seal. A live recompute of the first later window matched the saved causal scores and both Spearman values.

| View | Later causal map | Hidden heads |
|---|---:|---:|
| Attention on the later window | 0.1396 | 0.1662 |
| Flat carry-forward | 0.5505 | 0.5498 |
| FractiSI | 0.5531 | 0.5510 |

| Layers | Attention | Flat | FractiSI |
|---|---:|---:|---:|
| 0–3 | −0.1141 | 0.5051 | 0.5046 |
| 4–7 | −0.0519 | 0.3630 | 0.3676 |
| 8–11 | 0.2638 | 0.5450 | 0.5441 |

| Family | Attention | Flat | FractiSI |
|---|---:|---:|---:|
| Narration | 0.1697 | 0.5574 | 0.5789 |
| Dialogue | 0.1095 | 0.5437 | 0.5273 |

The narration split favored FractiSI and the dialogue split favored flat. The predeclared rule used all 32 windows. That overall interval crossed zero.

Holdout next-token accuracy was 0.313. The causal map still records the book's next-token score when the model missed that token.

## Methods

Data source: official Hugging Face weights `openai-community/gpt2`, snapshot `607a30d783dfa663caf39e06633721c8d4cfcd7e`, 124,439,808 parameters, eager attention, CPU. Text is Project Gutenberg ebook 1342, pinned at `research/synthobs-fractisi-xray-expedition/data/source/pg1342.txt`, SHA-256 `81300b79e8a8d65ac530a97578417d06137e3bbc90622a10a65e5036183d2500`.

- Windows: non-overlapping 32-token spans. A window is dialogue if it contains `"`, `“`, or `”`, otherwise narration
- Train: first 16 narration and first 16 dialogue windows from the opening half
- Hold: first 16 narration and first 16 dialogue windows from the second half
- Causal score: absolute change in the book’s next-token logit after zeroing that head’s input slice to `c_proj`; weights restored after each forward
- Attention score: previous-token attention from the last position
- Hidden heads: 72 of 144, mask sealed per window
- Improvement rule: higher Spearman and a paired bootstrap interval entirely above zero
- Seed `20261221`

Reproduce:

```bash
python research/synthobs-fractisi-xray-expedition/scripts/test_visibility_board.py
python research/synthobs-fractisi-xray-expedition/scripts/run_visibility_board.py
```

Receipts: `data/visibility_report.json` · `data/sealed_visibility_forecasts.json` · `data/visibility_maps.json`. The nearby-window board remains in `data/see_inside_report.json`.

## Limits

This is one open model and 64 windows from one novel. The later windows are still from the same book. Holdout next-token accuracy was 0.3125, so the causal map describes the model’s scores even when the model missed the book’s next token. Closed-model internals are outside this board. The nested organizer is a Python mirror of FractiSI nest and rhyme habits, not the production Gateway binary.

## References

1. Radford, A. et al. (2019). Language Models are Unsupervised Multitask Learners. https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf
2. Vig, J. and Belinkov, Y. (2019). Analyzing the Structure of Attention in a Transformer Language Model. https://doi.org/10.18653/v1/W19-4828
3. Michel, P., Levy, O., and Neubig, G. (2019). Are Sixteen Heads Really Better than One? https://doi.org/10.48550/arXiv.1905.10650
4. Austen, J. Pride and Prejudice. Project Gutenberg ebook 1342. https://www.gutenberg.org/ebooks/1342
5. Suite receipts. `research/synthobs-fractisi-xray-expedition/data/visibility_report.json`

→ ∞^∞
