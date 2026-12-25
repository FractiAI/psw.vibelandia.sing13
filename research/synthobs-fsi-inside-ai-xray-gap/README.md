# What current tools cannot see inside Qwen3-4B

This set keeps only facts the matched current tools missed. Questions those tools answered are not experiments here.

Short answer: **No.** Current tools missed three facts. FractiSI missed them too.

Seal: `data/seal_unseen.json`, sealed 2026-12-23 2:04 PM PT. FractiSI used the Neural X-Ray stages from `WP-NEURAL-XRAY-RHYME-2026-11-25`.

## Unseen facts

| Fact | What current tools saw | FractiSI |
|---|---|---|
| Carry the GPT-2 induction causal profile to Qwen3-4B | CKA Spearman -0.245. Relative depth -0.691. Each model keeps its own profile across holdout, Spearman 0.936 and 0.922. | Spearman 0.136 |
| With layers 12-23 hidden, recover the layer-18 country rank | Ridge rebuilds the residual, cosine 0.967, and recovers the rank within 5 on 0/12. Interpolation also recovers 0/12. | 0/12 |
| Predict which holdout two-hop items will be missed | Margin AUROC 0.667. Residual distance 0.556. Linear probe 0.222. The sealed line is 0.75. Holdout misses: 3. | AUROC 0.444 |

## Left out

These were screened and dropped because a current tool answered them: city-token meaning, path peak, override binding, paraphrase identity, causal layer, drop prediction, residual reconstruction, direct-to-reverse transfer, distractor identity, calibrated cross-model drop, CCA prompt match, and the Qwen causal peak read by ablation.

The first path Yes is kept only as an invalid receipt in `data/xray_gap_report_invalid_g2.json`. The unseen receipt is `data/unseen_final.json`.

Paper: `docs/SYNTHOBS_FSI_INSIDE_AI_COPY_CAUSE_2026-12.md`. Ship note: `/ship-blog/fsi-inside-ai-copy-cause`.

## Corrected causal map

The GPT-2 to Qwen miss above used the wrong map. That map zeroed the last-token state. The corrected map wipes the earlier answer token after each layer and records when the answer stops depending on it. Relative depth then carried the GPT-2 discovery curve to the Qwen holdout curve at Spearman 0.746. A current tool answered that corrected transfer. See `COPY_CAUSE.md`.

A fact current tools already see is not a gap. A fact neither side recovers is not a FractiSI win. The two-hop miss count is small, so that rate is exploratory.
