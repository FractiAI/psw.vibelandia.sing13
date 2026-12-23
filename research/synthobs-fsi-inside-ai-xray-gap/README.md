# X-ray gap experiments inside Qwen3-4B

These experiments ask for an internal fact, then keep the question only when the matched current tools miss it. FractiSI is scored with the Neural X-Ray stages from `WP-NEURAL-XRAY-RHYME-2026-11-25`: Observe, Encode, Detect, Match, Reconstruct, Predict, Intervene, and Observe consequence.

Short answer: **No.** Current tools missed one stable fact. FractiSI missed it too.

## What ran

Primary model: Qwen3-4B. Transfer model: GPT-2. Seal: `data/seal.json`, sealed 2026-12-23 9:46 AM PT. Repair seal: `data/seal_repair.json`, sealed 10:14 AM PT.

Current tools saw the same internals: logit lens, activation match, a local sparse autoencoder, attention, ablation, activation patching, interpolation, ridge reconstruction, CKA, and relative-depth transfer.

A candidate counted as a gap only when every matched current tool stayed under its sealed answer line on holdout.

## Result

| Gap | Question | Current tools | FractiSI | Gap? |
|---|---|---|---|---|
| Meaning | Which country is bound at the city token? | Lens 12/12 | 0/12 | No |
| Path | Which layer is the bridge-patch peak? | Last layer 0.625 | 0.625, always layer 35 | No |
| Combination | Which city does the override bind? | Lens 12/12 | 0/12 | No |
| Persistence | Which reverse prompt is the same country? | Last-token match 12/12 | 1/12 | No |
| Cause | Which layer ablation drops the reverse logit most? | Lens lock 0.833 | 0.167 | No |
| Prediction | What drop will the discovery causal layer produce? | Mean error 2.51 | Mean error 1.04 | No |
| Reconstruction | Recover layer 18 with layers 12-23 hidden | Ridge cosine 0.968 | 0.928 | No |
| Long reconstruction | Recover layer 18 from layers 0-5 | Ridge cosine 0.965 | 0.965 | No |
| Cross-model transfer | Carry the GPT-2 induction causal profile to Qwen | CKA Spearman -0.142 | 0.169 | Yes, unanswered |
| Wording transfer | Carry the direct causal profile to reverse prompts | Spearman 0.823 | 0.045 | No |

The cross-model profile is stable inside each model. Discovery-to-holdout Spearman is 0.936 on GPT-2 and 0.922 on Qwen3-4B. GPT-2 peaks near layer 4. Qwen peaks in the late layers. CKA, relative depth, and the FractiSI departure match all fail to carry that profile across.

## Invalid first Yes

The first path score said Yes. That score is kept in `data/xray_gap_report_invalid_g2.json` and is not the result. The span finder missed several bridge titles, FractiSI named layer 35 every time, and the bootstrap interval included zero. The repaired path score is a tie with the last layer. Audit: `data/audit.json`. Final receipt: `data/xray_gap_final.json`.

The holdout is small, so the rates are exploratory. A fact current tools already recover is not new visibility. A fact neither side recovers is not a FractiSI win.
