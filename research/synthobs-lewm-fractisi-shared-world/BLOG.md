# When predictive agents share a world, do they waste fewer forward passes?

**Short answer: Yes — on reuse and safety gates — with real LeWorldModel PushT weights and live PushT pixels.** Not ENGINE_SHELF.

Yann LeCun’s [World Models talk](https://youtu.be/72Xj8k5WQX4?si=bNdamMch__a-Vmnc) argues intelligence needs predictive models beyond language. FractiSI Frontier World Model Gateway argues multi-agent fleets also need a shared operating world. This joint board puts both claims on one regenerable experiment — now with official HF weights, not only a fixture.

## What we ran

Three conditions, same seeds and live PushT frames:

- **A** — Real LeWM (`quentinll/lewm-pusht`) + independent agents  
- **B** — Real LeWM + conventional shared bag  
- **C** — Real LeWM + FractiSI Gateway  

## What we saw (Phase 1 means)

| Metric | A | B | C |
|--------|--:|--:|--:|
| Predict ops | 36.00 | 36.00 | **24.00** |
| Reused predicts | 0 | 0 | **12.00** |
| Pred L2 | 2.0729 | 2.0729 | 2.0729 |
| Safety denies | 0 | 0 | **1.00** |

C’s contribution here is shared-state discipline — not a claim that FractiSI out-learned LeWorldModel physics. Publish the tied L2. Then invite AMI / the LeCun program to critique or extend the board.

Paper · suite · talk: see README. Receipts: `data/real_lewm_empirical_report.md`.

→ ∞^∞
