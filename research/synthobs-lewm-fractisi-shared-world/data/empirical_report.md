# LeWM × FractiSI empirical report

**Document:** WP-SYNTHOBS-LEWM-FRACTISI-SHARED-WORLD-2026-12-13  
**Seed:** 20261213 · **Runs/condition:** 5  
**Predictor:** LeWM-shaped fixture (default) — not AMI internal / not official LeWM leaderboard  
**ENGINE_SHELF:** none (application companion)

## Hypothesis

Predictive world models become more effective multi-agent participants when supported by a shared, recursively organized FractiSI world model.

## Headlines (means)

| Metric | A independent | B shared bag | C FractiSI Gateway |
|--------|--------------:|-------------:|-------------------:|
| Task success | 0.667 | 0.667 | 0.667 |
| Predict ops | 20.00 | 20.00 | 13.33 |
| Reused predicts | 0.00 | 0.00 | 6.67 |
| Plan consistency | 0.556 | 0.556 | 0.556 |
| Safety denies | 0.00 | 0.00 | 0.33 |

## External links

- LeCun talk: https://youtu.be/72Xj8k5WQX4?si=bNdamMch__a-Vmnc
- LeWM paper: https://arxiv.org/abs/2603.19312
- LeWM code: https://github.com/lucas-maes/le-wm

## Reproduce

```bash
node scripts/run_empirical_pipeline.mjs
```

→ ∞^∞
