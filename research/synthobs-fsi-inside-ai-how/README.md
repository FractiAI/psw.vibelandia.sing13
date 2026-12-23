# FSI inside-AI how board

Sealed question: can we show how Qwen3-4B reaches a two-step answer, and can current tools show the same how?

Short answer: **No.** On 12 held-out Hotpot bridge questions, current tools did not show the sealed two-step how. FractiSI did not show a how those tools missed.

## What was tested

Model: Qwen3-4B, greedy, thinking off. Discovery 6, holdout 12. Seal: `data/how_seal.json`.

A sealed how required all of:

1. The full-prompt answer is correct.
2. Removing the bridge passage breaks that answer.
3. Removing the other passage breaks that answer.
4. The last-token logit lens has a layer where the bridge title leads the answer, before a later layer where the answer leads.

Current tools: answer check, passage removal, logit lens, and last-token attention.

FractiSI reader: last-token residual trajectory. A handoff is the largest state change from layer 8 to 28. A two-phase how is a within-phase gap at least as large as the discovery margin.

## Holdout result

| Check | Rate |
|---|---|
| Correct full answer | 9/12 |
| Both passages needed | 1/12 |
| Logit lens bridge then answer | 8/12 |
| Sealed current-tool how | 0/12 |
| FractiSI two-phase | 9/12 |
| FractiSI how that current tools missed | 0/12 |

The discovery margin was 0.078. The FractiSI handoff landed on layer 25 for every holdout item.

Attention was not part of the sealed score. The first run used SDPA, which returned an empty attention tuple. A later eager pass measured all 12 holdout prompts. Bridge-passage mass beat the other passage on some layer in every item, so that flag does not separate the how. Mean bridge mass was higher on 5/12. Late-layer bridge mass was higher on 6/12.

## What current tools did show

On 4/12 holdout items, the answer was correct, removing the bridge passage broke it, and the logit lens showed the bridge title before the answer. That partial how is a current-tool result. It is below the sealed bar.

One item needed both passages: Charlie Spiller played college football at Alcorn State, and Alcorn State is near Lorman. The model answered Lorman. Removing either passage broke the answer. The logit lens did not show the bridge before the answer. Late attention mass was higher on the Alcorn State passage.

## Honesty

This board does not show new FractiSI visibility. A correct answer is not seeing inside. A lens order on an item whose answer did not need the bridge is not the two-step how. The holdout is small, so the rates are exploratory. The sealed score was not changed after the run.

Receipts: `data/how_report.json`, `data/attention_followup.json`.
