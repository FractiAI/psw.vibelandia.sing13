# Can a Corrected Causal Map of the Repeated Answer Travel from GPT-2 to Qwen?

**Short answer: Yes for the corrected map. No for a FractiSI gain over current tools.** The first map zeroed the last-token state. That map stayed inside each model and did not travel: CKA scored Spearman −0.245, relative depth scored −0.691, and FractiSI scored 0.136. The corrected map wipes the earlier answer token after each layer. Relative depth then carried the GPT-2 discovery curve to the Qwen holdout curve at Spearman 0.746. The sealed line was 0.50.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FSI-INSIDE-AI-COPY-CAUSE-2026-12-23` |
| **Registry ID** | `synthobs-fsi-inside-ai-copy-cause-2026-12` |
| **Suite** | `research/synthobs-fsi-inside-ai-xray-gap/` |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |
| **Edition** | Corrected causal-map board · 2026-12-23 |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Scope | GPT-2 and Qwen3-4B on 8 discovery and 8 holdout repeated-sentence prompts | Closed frontier models |
| First map | Each model kept its residual-wipe curve. GPT-2 holdout Spearman 0.936. Qwen holdout Spearman 0.922. The cross-model carry missed. | That the first miss was a failed measurement of each model's own curve |
| Corrected map | Relative depth carried the source-leave curve at holdout Spearman 0.746 | That this carry is a FractiSI result |
| Mean half-drop | GPT-2 layer 5. Qwen layer 26. | That every prompt has that same half-drop layer |
| Lookup check | On the cat prompt, blocking GPT-2 layer 5 from reading `mat` dropped the logit by 9.89. The same block on Qwen layer 23 changed the logit by −1.125. | That both models cause the answer by the last token reading the earlier answer |
| Unseen set | Hidden layer-18 country rank recovered on 0/12. Two-hop miss prediction stayed under AUROC 0.75. | That those two facts were corrected here |
| Known | Ablation, attention, and relative depth | That those methods were invented here |

## Abstract

The question is which layers cause the repeated answer, and whether that map can travel from GPT-2 to Qwen3-4B. Both models finish the same kind of prompt. `The cat sat on the mat. The cat sat on the` is completed with `mat`.

The first causal map zeroed the last-token residual at each layer and recorded the drop in the answer logit. GPT-2's largest drops sat at layers 3 and 4. Qwen's largest drops sat at layers 27 to 34. Each curve was stable from discovery to holdout. Copying the GPT-2 curve onto Qwen failed. CKA scored −0.245. Relative depth scored −0.691. The FractiSI departure match scored 0.136.

That wipe asks which layer state the final logit depends on. It does not ask when the answer stops depending on the earlier answer token. The corrected map zeros that earlier token after each layer. While the drop stays large, the answer still depends on the token. When the drop falls, the dependence has moved on.

The corrected map was sealed at 3:15 PM Pacific time on 2026-12-23. Holdout curves were measured after that seal. Both models hit every holdout prompt. GPT-2 kept its curve from discovery to holdout at Spearman 0.827. Qwen kept its curve at Spearman 0.883. Relative depth carried the GPT-2 discovery curve onto the Qwen holdout curve at Spearman 0.746. The final layer was left out of that score, because the answer is read from the last position.

On the mean holdout curve, the drop first fell below half the early-layer mean at GPT-2 layer 5 and at Qwen layer 26. Those half-drop layers move from prompt to prompt. GPT-2 holdout half-drop layers were 7, 7, 8, 5, 2, 5, 5, and 2. Qwen holdout half-drop layers were 26, 2, 2, 10, 28, 4, 27, and 13. The stable object is the mean curve.

A separate lookup check used `The cat sat on the mat. The cat sat on the`. GPT-2 layer 5 put mean last-token attention 0.144 on the earlier `mat`. Blocking that read dropped the `mat` logit by 9.89. Blocking every layer dropped it by 19.79. Qwen layer 23 put mean attention 0.210 on the earlier `mat`. Blocking that read changed the logit by −1.125. Blocking every layer changed it by −1.0. Qwen still depends on the earlier token when that token is wiped. The last token's direct read of that token is the GPT-2 cause on this prompt, and it is not the Qwen cause.

**Already known:** public weights, attention, ablation, and a relative-depth alignment.

**What this board adds:** the first cross-model miss came from the residual-wipe map. The source-leave map is stable in each model and travels by relative depth. That travel is visible to a current tool.

## The unseen set that stayed closed

Three facts were kept because the matched current tools missed them. FractiSI missed them too.

| Fact | Current tools | FractiSI |
|---|---|---|
| Carry the residual-wipe curve from GPT-2 to Qwen | CKA −0.245. Relative depth −0.691. | 0.136 |
| With layers 12–23 hidden, recover the layer-18 country rank | Ridge residual cosine 0.967. Rank within 5 on 0/12. | 0/12 |
| Predict which holdout two-hop items will be missed | Best AUROC 0.667. Line 0.75. Holdout misses: 3. | 0.444 |

The corrected causal map answers a different question from that first miss. It does not reopen the hidden-rank fact or the two-hop miss fact.

## Measured receipt

| View | Score |
|---|---:|
| GPT-2 residual-wipe stability | 0.936 |
| Qwen residual-wipe stability | 0.922 |
| Residual-wipe CKA transfer | −0.245 |
| Residual-wipe relative-depth transfer | −0.691 |
| Residual-wipe FractiSI transfer | 0.136 |
| GPT-2 source-leave stability | 0.827 |
| Qwen source-leave stability | 0.883 |
| Source-leave relative-depth transfer | 0.746 |
| Sealed line | 0.50 |

## Methods

GPT-2 weights: `openai-community/gpt2`, snapshot `607a30d783dfa663caf39e06633721c8d4cfcd7e`. Qwen weights: local `Qwen3-4B`, bfloat16, eager attention. Discovery prompts repeat a short sentence and stop before the object: cat/mat, store, road, desk, castle, sea, lake, throne. Holdout prompts use gate, door, board, seed, town, room, field, and bread. The target is the repeated object. Both models must hit the holdout before a transfer is scored.

- Residual-wipe map: zero the last-token residual after one layer and record the answer-logit drop.
- Source-leave map: zero the residual at the first earlier occurrence of the answer token after one layer and record the answer-logit drop.
- Transfer: map each Qwen layer to the GPT-2 layer at the same relative depth, using the GPT-2 discovery mean curve.
- Score: Spearman correlation on every layer except the final layer.
- Half-drop layer: the first layer after layer 0 where the mean drop falls below half the mean of layers 1 through 3.

Reproduce:

```bash
python research/synthobs-fsi-inside-ai-xray-gap/scripts/run_copy_cause_holdout.py
```

Receipts: `data/unseen_final.json` · `data/seal_copy_cause.json` · `data/copy_cause_holdout.json` · `data/copy_block_check.json`.

## Limits

This board uses two open models and 16 repeated-sentence prompts. The source-leave curve is a mean across prompts. The half-drop layer on one prompt is not the mean half-drop layer. The lookup check is one prompt. The hidden country rank and the two-hop miss prediction remain unanswered. Closed-model internals are outside this board.

## References

1. Radford, A. et al. (2019). Language Models are Unsupervised Multitask Learners. https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf
2. Olsson, C. et al. (2022). In-context Learning and Induction Heads. https://doi.org/10.48550/arXiv.2209.11895
3. Meng, K. et al. (2022). Locating and Editing Factual Associations in GPT. https://doi.org/10.48550/arXiv.2202.05262
4. Suite receipts. `research/synthobs-fsi-inside-ai-xray-gap/data/copy_cause_holdout.json`

→ ∞^∞
