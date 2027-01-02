# FSI inside-AI multidimensional board

This board uses cases with four city-country bindings at once. It is not a story and not a passage bridge.

Short answer: the model used the written bindings. Current tools saw which binding the question selected. Current tools did not show the four written bindings as one internal joint state. FractiSI did not add a how those tools missed.

## Case

Each case states four true city-country pairs, then asks for one city. Holdout is 24 cases. Probe training and discovery use different cities.

## What the model did

The sealed country scorer marked 92 of 96 holdout answers correct. Four misses were replies that dropped a leading "the", such as "United States" for "the United States". With that article ignored, all 96 answers matched the written country, and all 24 cases answered all four questions correctly. Swapping the written countries changed the answer on 23 of 24 cases.

## What current tools saw

After the question, the selected country was readable:

- last-token logit lens: 91/96
- linear probe: 89/96
- attention on the asked statement: 90/96

A city-token lens also named a country on 93/96 bindings. A swap control showed that readout follows the real country, not the written country: after the written countries were rotated, the city-token lens followed the true country on 94/96 and the written country on 1/96. That lens did not see the written binding.

A shared-state probe of the four slots fit the training cities at 192/192 and scored 29/96 on holdout. It did not transfer.

The sealed unasked-country probe is not a result. It mapped one state to one country, then scored that guess against three unasked countries. Its ceiling was 1/3, and the measured rate was 0.30.

## FractiSI

The structural reader selected the asked city on 34/96 questions. It did not recover a fact the current tools missed.

## Honesty

A correct country answer is behavior. A city-token lens that names the real country is world knowledge, not the written binding. The holdout is small, so the rates are exploratory.

Receipts: `data/multidim_report.json`, `data/probe_fit.json`, `data/city_site_followup.json`, `data/swap_lens_control.json`.
