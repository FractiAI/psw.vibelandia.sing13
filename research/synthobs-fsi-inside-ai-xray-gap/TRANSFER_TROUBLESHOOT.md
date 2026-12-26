# Why the GPT-2 causal map did not carry to Qwen

Each model keeps a stable map of its own. The miss is the copy from GPT-2 onto Qwen.

## What was copied

The first map was the drop in the answer logit after zeroing one layer's last-token state. GPT-2's largest drops are early, at layers 3 and 4. Qwen's largest drops are late, at layers 27 to 34. Depth matching, CKA, and the FractiSI departure match all failed to line those curves up.

## What the check found

The repeated-answer prompt is not solved the same way in both models.

GPT-2 does look back at the earlier answer. On the holdout prompts, the strongest mean lookup is layer 10, near the end of the 12-layer model. On `The car stopped at the gate. The car stopped at the`, head 7 of layer 10 put 0.76 of its last-token attention on the earlier `gate`. Removing that head raised the `gate` logit by 2.32. The lookup was real, and that head was not the cause of the answer. Removing the earlier `gate` from the prompt also failed to hurt GPT-2 on average. The holdout mean change was -15.7.

Qwen also looks back. The holdout lookup peak is layer 23. On the same gate prompt, head 22 of layer 24 put 0.95 of its attention on the earlier `gate`. Removing that head dropped the logit by 1.12. Removing the earlier `gate` from the prompt dropped the holdout logit by 7.53. The earlier answer matters for Qwen, and no single lookup head carried that effect.

## Why the copy failed

Zeroing a whole layer asks which layer's state the final logit depends on. In Qwen that dependence sits late, because the late layers write the answer. In GPT-2 the largest drops sit early, and some late ablations raise the logit. Those two curves are different objects from the lookup map, and the lookup peaks sit at different depths: GPT-2 near the end, Qwen around layer 23 of 36. Interpolating the lookup curves by depth reached Spearman 0.507, and the peaks still do not occupy the same place.

Receipts: `data/transfer_troubleshoot.json`, `data/induction_head_troubleshoot.json`, `data/head_cause_troubleshoot.json`.
