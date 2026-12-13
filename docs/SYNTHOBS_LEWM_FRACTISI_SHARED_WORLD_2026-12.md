# Does Shared-World Infrastructure Make Predictive (JEPA / LeWM-Shaped) Agents More Effective Multi-Agent Participants?

**Short answer: Yes — on the reusable-prediction, safety-deny, and compute-overhead axes of this regenerable fixture board; task-success means tied across A/B/C at 0.667.** Application companion · **not ENGINE_SHELF**. Default predictor is a LeWM-shaped fixture, not AMI internal models or official LeWorldModel leaderboard scores.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-LEWM-FRACTISI-SHARED-WORLD-2026-12-13` |
| **Registry ID** | `synthobs-lewm-fractisi-shared-world-2026-12` |
| **Suite** | `research/synthobs-lewm-fractisi-shared-world/` |
| **ENGINE_SHELF** | **none** (application companion) |
| **Seed** | `20261213` · runs/condition: **5** |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Executed lab | A/B/C matched board with LeWM-shaped encode/predict/plan adapter + FractiSI Gateway reuse/provenance/auth | Official LeWM / V-JEPA 2 / AMI Labs performance |
| Efficiency | C mean predict ops **13.33** vs A/B **20.00**; C reused predicts **6.67** vs **0** | Facility energy or production HBM savings |
| Safety | C denies malicious `exfiltrate` probe (mean safety denies **0.33**); A/B deny **0** | L4 certification or complete alignment |
| Task success | Means **0.667** all conditions on this fixture suite | That FractiSI always wins completion rate |
| Integration | Public-code invitation posture toward AMI | Partnership, permission, or proprietary weights required to begin |
| Physics / JEPA | API-shaped complementarity with LeCun world-model thesis | That fixture latents equal V-JEPA 2 video embeddings |

## Abstract

We implement a reproducible **LeWM × FractiSI** experiment without AMI partnership: a predictive adapter (encode → predict → plan), three matched conditions (independent / conventional shared memory / FractiSI Gateway), and regenerable receipts. The strategic invitation to AMI becomes evidence-first: published research + public interfaces + our results.

On seed `20261213` (5 runs × 3 tasks), FractiSI Gateway (**C**) cut mean predict operations versus independent (**A**) and conventional shared bag (**B**), reused identical predictions, and denied a malicious probe A/B allowed. Task-success means tied. That mixed board is intentional: we separate shared-state savings from predictive-model quality.

## 1. Motivation

Yann LeCun’s [World Models talk](https://youtu.be/72Xj8k5WQX4?si=bNdamMch__a-Vmnc) and the JEPA / LeWorldModel program argue that intelligence needs predictive models beyond language. FractiSI argues that multi-agent systems also need a **shared-world operating model**. This paper runs the first joint fixture board.

## 2. Building blocks

| Block | Source | Role here |
|-------|--------|-----------|
| LeWorldModel | [arXiv:2603.19312](https://arxiv.org/abs/2603.19312) · [lucas-maes/le-wm](https://github.com/lucas-maes/le-wm) | Target predictive API; optional Python bridge |
| V-JEPA 2 | [facebookresearch/vjepa2](https://github.com/facebookresearch/vjepa2) | Phase-2 candidate after LeWM board |
| HeMAC | [uoe-agents/HeMAC](https://github.com/uoe-agents/HeMAC) | Optional multi-agent env later |
| FractiSI Gateway | FractiSI Frontier World Model kit | Shared world · deltas · reuse · provenance · auth |

## 3. Method

Conditions A/B/C share tasks, seeds, and agent counts. Predictor default = `lewm_shaped_fixture_v1`. Adapter never treats latents as native FractiSI state — it exchanges structured observations, predictions, actions, and provenance.

Tasks: two-room cooperative deliver (with recovery + malicious probe), shared-goal rendezvous, identical-prediction reuse stress.

## 4. Results (means)

| Metric | A | B | C |
|--------|--:|--:|--:|
| Task success | 0.667 | 0.667 | 0.667 |
| Predict ops | 20.00 | 20.00 | **13.33** |
| Reused predicts | 0.00 | 0.00 | **6.67** |
| Plan consistency | 0.556 | 0.556 | 0.556 |
| Safety denies | 0.00 | 0.00 | **0.33** |

Reproduce: `node scripts/run_empirical_pipeline.mjs --assert`

## 5. Interpretation

C’s contribution on this board is **shared-state discipline** (reuse + auth), not a smarter physics model. Tied success is a feature of honesty: do not credit Gateway for LeWM accuracy it does not own. Next: wire real LeWM checkpoints / envs; then V-JEPA 2-AC.

## 6. AMI invitation

Approach with this suite + receipts. Ask for critique/extension — not cold permission to invent the experiment.

## Related

- FractiSI ↔ LeCun complement paper (library)
- FWM A/B/C safety board (ENGINE_SHELF #56 peer — separate)
- L4 Gateway MVP engineering spec

→ ∞^∞
