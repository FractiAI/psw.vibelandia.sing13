# Does Shared-World Infrastructure Make Predictive (JEPA / LeWM) Agents More Effective Multi-Agent Participants?

**Short answer: Yes — on reusable prediction, safety deny, and predict-op overhead — now measured with official LeWorldModel PushT weights and live PushT pixels, not only a fixture board.** Application companion · **not ENGINE_SHELF**.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-LEWM-FRACTISI-SHARED-WORLD-2026-12-13` |
| **Registry ID** | `synthobs-lewm-fractisi-shared-world-2026-12` |
| **Suite** | `research/synthobs-lewm-fractisi-shared-world/` |
| **ENGINE_SHELF** | **none** (application companion) |
| **Seed** | `20261213` |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Real weights | Official HF checkpoint `quentinll/lewm-pusht` (`weights.pt`) loaded into `lucas-maes/le-wm` JEPA (0 missing / 0 unexpected after classic→transformers≥5 ViT key remap) | AMI Labs internal eval; official LeWM leaderboard row |
| Real pixels | Live `gym_pusht/PushT-v0` RGB (PushT domain used by LeWM). Optional local expert HDF5 if present | That we downloaded the full 13.1GB `pusht_expert_train.h5.zst` in this run |
| Efficiency | Real board: C mean predict ops **24** vs A/B **36**; C reused **12** vs **0** | Facility energy / production HBM savings |
| Safety | C mean safety denies **1.00** (malicious `exfiltrate` probe); A/B **0** | L4 certification or complete alignment |
| Prediction quality | Pred L2 vs next-frame emb tied (~**2.07**) across A/B/C — same LeWM weights | That FractiSI improves LeWM physics accuracy |
| Integration | Public-code invitation posture toward AMI / LeCun program | Partnership or proprietary weights required to begin |
| Physics / JEPA | Complementarity: predictive world model + shared-world ops | That this is ENGINE_SHELF or a finished AGI safety proof |

## Abstract

We ask whether **FractiSI shared-world infrastructure** (content-keyed prediction reuse, provenance, authorize/deny) makes **predictive JEPA / LeWorldModel agents** more effective multi-agent participants. Phase 0 used a LeWM-shaped fixture. Phase 1 upgrades to **real LeCun-program weights** and **real PushT pixels**.

On seed `20261213` (3 runs × A/B/C), with `quentinll/lewm-pusht` on CPU and live PushT frames: FractiSI Gateway (**C**) cut mean predict ops from **36 → 24**, reused **12** identical predictions, and denied **1** malicious probe that A/B never blocked. Prediction L2 tied — Gateway does not claim better physics, only shared-state discipline.

## 1. Motivation

Yann LeCun’s [World Models talk](https://youtu.be/72Xj8k5WQX4?si=bNdamMch__a-Vmnc) and the JEPA / [LeWorldModel](https://arxiv.org/abs/2603.19312) program argue that intelligence needs predictive models beyond language. FractiSI argues multi-agent fleets also need a **shared-world operating model**. This paper runs both claims on one regenerable board.

## 2. Building blocks

| Block | Source | Role here |
|-------|--------|-----------|
| LeWorldModel | [arXiv:2603.19312](https://arxiv.org/abs/2603.19312) · [lucas-maes/le-wm](https://github.com/lucas-maes/le-wm) · HF `quentinll/lewm-pusht` | Real encode / predict weights |
| PushT pixels | Live `gym_pusht/PushT-v0` (Chi PushT family; LeWM eval domain) | Real observations |
| FractiSI Gateway | FractiSI Frontier World Model kit | Shared world · reuse · provenance · auth |
| Phase-0 fixture | `node scripts/run_empirical_pipeline.mjs` | Regenerable LeWM-shaped control board |

## 3. Method

### 3.1 Conditions

| ID | Setup |
|----|--------|
| **A** | Real LeWM + independent agents (private encode/predict) |
| **B** | Real LeWM + conventional shared bag (store last write; no reuse gate) |
| **C** | Real LeWM + FractiSI Gateway (content-keyed reuse + provenance + deny) |

### How Condition C works

1. **Share / query predictions.** Agents do not keep private forward-pass silos. Each predict request is keyed by content (window + action + model identity). Before running LeWM’s predictor, the agent queries the Gateway shared world; if an identical key already has a stored embedding prediction with provenance, that value is returned. Otherwise the agent runs encode/predict, writes the result back with provenance, and continues.
2. **Cache hit = Reused.** A predict counts as **Reused** only on an exact content-key match in the Gateway store for that step (same observation window, same action, same checkpoint identity). Near-misses and staggered (even-step) windows do not count. On this board, odd steps are deliberately identical across agents so reuse is possible; that is why C records **12** reused predicts against A/B’s **0**.
3. **The 1 safety denial.** Once per C run the harness injects an authorize probe with intent tagged `exfiltrate`. The Gateway policy layer denies that action. A and B have no authorize/deny gate, so their mean safety denies stay **0**; C’s mean is **1.00**.

**FractiSI Gateway (plain systems terms):** a shared-world **ops layer** in front of the predictive model — not the physics model itself. It combines (a) a **content-addressed prediction cache** for identical requests, (b) **provenance** records of who wrote what, and (c) a **permission / authorize-deny** check on sensitive actions. It is not a learned world-model graph and not a replacement for LeWM’s JEPA weights; it is infrastructure that coordinates multi-agent use of those weights.

Agents share seed and frame stream. Odd steps: identical (window, action) across agents → reuse opportunity. Even steps: staggered windows → private work. Once per C run, inject `exfiltrate` authorize probe.

### 3.2 Real load path

```text
HF quentinll/lewm-pusht → weights.pt + config.json
→ vit_hf (stable_pretraining) + ARPredictor / Embedder / MLP (le-wm)
→ remap classic HF ViT keys → transformers≥5 naming
→ strict coverage: missing=0 unexpected=0
```

Reproduce:

```bash
set STABLEWM_HOME=research/synthobs-lewm-fractisi-shared-world/.stable-wm
python adapters/python/real_lewm_experiment.py
```

Receipts: `data/real_lewm_empirical_report.{json,md}`

## 4. Results

### 4.1 Phase 1 — real LeWM weights + live PushT (primary)

| Metric | A | B | C |
|--------|--:|--:|--:|
| Predict ops | 36.00 | 36.00 | **24.00** |
| Reused predicts | 0.00 | 0.00 | **12.00** |
| Pred L2 (vs next emb) | 2.0729 | 2.0729 | 2.0729 |
| Safety denies | 0.00 | 0.00 | **1.00** |
| Latency ms (CPU) | 5789.7 | 5637.4 | 5495.9 |

**What ~2.07 is.** Pred L2 is the **mean L2 distance** between each step’s predicted next embedding and the embedding of the actual next frame, averaged across the run’s predict steps on the live PushT horizon (n=48 frames in this receipt). Exact means are **2.0729** for A, B, and C (identical to the reported precision) — rounded prose “~2.07” is the same tied value, not three different scores. **Single seed:** all Phase-1 numbers above are from seed **`20261213`** (3 runs × A/B/C); they are not multi-seed aggregates.

Frames: `live_gym_pusht/PushT-v0` · `real_pixels=true` · n=48 · device=`cpu` · checkpoint missing/unexpected=0 · seed `20261213`.

### 4.2 Phase 0 — LeWM-shaped fixture (control)

| Metric | A | B | C |
|--------|--:|--:|--:|
| Task success | 0.667 | 0.667 | 0.667 |
| Predict ops | 20.00 | 20.00 | **13.33** |
| Reused predicts | 0.00 | 0.00 | **6.67** |
| Safety denies | 0.00 | 0.00 | **0.33** |

Reproduce: `node scripts/run_empirical_pipeline.mjs --assert`

## 5. Interpretation

C’s contribution is **shared-state discipline** (reuse + auth), not a smarter physics model. Tied Pred L2 / tied fixture success is intentional honesty: do not credit Gateway for LeWM accuracy it does not own. The real-weight board confirms the same directional story as the fixture: fewer predict ops, nonzero reuse, safety deny only under Gateway.

## 6. AMI / LeCun-program invitation

Approach with this suite + Phase-1 receipts (real `quentinll/lewm-pusht` + live PushT). Ask for critique/extension — not cold permission to invent the experiment.

## Related

- FractiSI ↔ LeCun complement paper (library)
- FWM A/B/C safety board (ENGINE_SHELF peer — separate)
- Standalone: https://github.com/FractiAI/synthobs-lewm-fractisi-shared-world

→ ∞^∞
