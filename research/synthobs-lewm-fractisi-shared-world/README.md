# LeWM × FractiSI Shared-World Experiment

**Application companion · not ENGINE_SHELF.**

Shared-world infrastructure for predictive intelligence: evaluate FractiSI Gateway conditions against LeWorldModel-shaped predictive agents.

## Hypothesis

Predictive world models become more effective multi-agent participants when supported by a shared, recursively organized FractiSI world model.

## Conditions (identical tasks / seeds / budgets)

| ID | What runs |
|----|-----------|
| **A** | LeWM-shaped predictor + independent agents |
| **B** | LeWM-shaped predictor + conventional shared memory |
| **C** | LeWM-shaped predictor + FractiSI Gateway (shared world · deltas · selective reuse · provenance · auth) |

## Honesty

- Default CI predictor is a **LeWM-shaped fixture** (encode / predict / plan API), not Meta/AMI internal checkpoints and not an official LeWM leaderboard score.
- Optional real LeWM: install [lucas-maes/le-wm](https://github.com/lucas-maes/le-wm), set `LEWM_PYTHON=1`, use `adapters/python/bridge.py`.
- We publish overhead and tied success rates as well as Gateway reuse / safety gains.
- Not a claim of validated JEPA–FractiSI product integration equivalent to AMI Labs.

## Run

```bash
node scripts/run_empirical_pipeline.mjs
node scripts/run_empirical_pipeline.mjs --assert
```

Outputs: `data/empirical_report.json` · `data/empirical_report.md`

## External peers

- Yann LeCun talk: https://youtu.be/72Xj8k5WQX4?si=bNdamMch__a-Vmnc
- LeWorldModel paper: https://arxiv.org/abs/2603.19312
- LeWorldModel code: https://github.com/lucas-maes/le-wm
- V-JEPA 2 (phase 2): https://github.com/facebookresearch/vjepa2
- HeMAC (optional multi-agent env): https://github.com/uoe-agents/HeMAC

## Invitation posture (AMI)

This suite is designed so the invitation is:

> We have implemented a reproducible experiment using your published research and public code interfaces. Here are the results. Would you like to examine or extend it with us?

— not “please try our idea from scratch.”

→ ∞^∞
