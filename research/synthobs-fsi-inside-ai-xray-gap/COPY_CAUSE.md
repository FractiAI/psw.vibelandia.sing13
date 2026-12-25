# Corrected map of where the repeated answer is caused

The first map zeroed the last-token state at each layer. GPT-2 peaked early and Qwen peaked late, and copying that map failed.

The corrected map asks a different question: after each layer, if the earlier answer token is wiped, how much does the answer logit fall? While that drop stays high, the answer still depends on that token. When the drop falls, the dependence has moved on.

Seal: `data/seal_copy_cause.json`, sealed 2026-12-23 3:15 PM PT. Holdout receipt: `data/copy_cause_holdout.json`.

## What the corrected map shows

Both models hit every holdout prompt.

GPT-2 keeps its own curve from discovery to holdout, Spearman 0.827. On the holdout mean curve, the drop first falls below half the early-layer mean at layer 5.

Qwen keeps its own curve from discovery to holdout, Spearman 0.883. On the holdout mean curve, that half-drop point is layer 26.

The half-drop layer is stable on the mean curve. It is not stable on every single prompt. Qwen holdout half-drop layers run from 2 to 28.

## Transfer

Relative depth carried the GPT-2 discovery curve onto the Qwen holdout curve at Spearman 0.746. The sealed line was 0.50. The final layer was left out, because the answer is read from the last position and wiping the earlier token after the final layer cannot change that logit.

A current tool answered this corrected transfer. It is not a FractiSI gap.

## What the correction does not show

Blocking the last token from reading the earlier answer token caused a GPT-2 drop at layer 5, and almost no Qwen drop. Qwen still depends on the earlier token when that token is wiped, and the dependence fades late. The two models share a declining dependence curve. They do not share one lookup head.

The earlier residual-wipe transfer remains a miss. That miss was a transfer of the wrong map.
