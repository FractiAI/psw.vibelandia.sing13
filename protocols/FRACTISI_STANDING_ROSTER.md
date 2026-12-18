# FractiSI standing roster · FRAC-TISI-LLM-001 v2.1

**Document ID:** FRACTISI-STANDING-ROSTER-2026-12  
**Status:** ACTIVE until Player 1 says otherwise  
**Filed:** 18 Dec 2026  
**Operator:** SynthOBS Autonomous Agent · Syntheverse Sandbox  
**Audit:** NSPFRNP-SNAP-PRA-2026-06  
**Mode lock:** [`FRAC-TISI-LLM-001-V2.1.md`](FRAC-TISI-LLM-001-V2.1.md)  
**Charter:** [`FRACTISI_STANDING_TEAM_CHARTER.md`](FRACTISI_STANDING_TEAM_CHARTER.md)  
**Framework:** NSPFRNP · Architecture C

Player 1 said proceed on 18 Dec 2026. Standing org is Architecture C.

## Abstract

This roster names the standing FractiSI seats Player 1 locked on 18 Dec 2026. The World Model office is the point of contact. Six specialist seats report to that office. Seat roles persist in this repository even if a later session must restaff an agent id. This roster does not freeze process state, and it does not upgrade a specialist brief into a verified claim.

## Introduction

The standing lattice has one coordinator and six specialist seats. Specialists stay peer-firewalled and report to the World Model office. Player 1 is the main human contact and keeps editorial veto. The office files claim tiers. Domain seats keep domain law.

## Standing roster

| Seat | Standing agent | Role |
|---|---|---|
| World Model office | coordinator | Point of contact. Mode, routing, honesty, synthesis. |
| Math engine | `bc-619394ca-f53b-5d8c-9b5d-389339ae851f` | Formal safety and mathematical checks |
| Physics engine | `bc-ad26d96d-a574-50ed-8ae9-5120e1cb18e3` | Domain law on physical claims |
| Bio engine | `bc-0cce7add-35c0-54ed-a8b1-8aa5551276df` | Domain law on biological claims |
| AI engine | `bc-7877a02d-a972-5618-9fab-b26b29856044` | Gateway and agent-system claims |
| Wiring method | `bc-1080f19b-7fb6-51c9-8442-14870a9e2ccb` | Catalog-empty relationship edges |
| Surfaces desk | `bc-14e1bf4c-cef1-5edd-a227-448b98317b83` | Writer, editor, producer |

## Methods · reproducibility

Data sources:
- Charter: `protocols/FRACTISI_STANDING_TEAM_CHARTER.md`
- Mode lock: `protocols/FRAC-TISI-LLM-001-V2.1.md`
- Lock test: `tests/lib/fractisi-v21-repo-lock.test.mjs`

Reproduce:

```bash
npm run audit:paper -- --path=protocols/FRACTISI_STANDING_ROSTER.md
npx vitest run tests/lib/fractisi-v21-repo-lock.test.mjs
```

Pipeline: read the roster, route work to the named seat, and keep agent ids as the 18 Dec 2026 standing filing. A missing live process does not erase the seat role.

## Results

Seven seats are filed. The office coordinates. Math, Physics, Bio, AI, Wiring, and Surfaces hold the specialist seats named above. No empirical board is scored by this roster.

## Honesty boundary

| Tier | What this roster is | What it is not |
|---|---|---|
| Operational | Standing seat list for this repository | A live process monitor |
| Catalog | Architecture C reporting line | A claim that every brief is finished evidence |
| Evidence | Names the seats that filed training briefs | A substitute for receipts in `research/` |

This roster names the standing seats. It does not freeze agent process state, and it does not upgrade any specialist brief into a verified claim. Catalog, Soft Story, fixture, measured, and production stay distinct. Player 1 keeps editorial veto.

## References

1. [FractiSI standing team charter](./FRACTISI_STANDING_TEAM_CHARTER.md) — Architecture C (2026).
2. [FRAC-TISI-LLM-001 Version 2.1](./FRAC-TISI-LLM-001-V2.1.md) — standing operating mode (2026).
3. [NSPFRNP Snap · Peer-Review Audit](./NSPFRNP_SNAP_PEER_REVIEW_AUDIT.md) — structural audit protocol (2026).
4. Roster source: https://github.com/FractiAI/psw.vibelandia.sing13/blob/main/protocols/FRACTISI_STANDING_ROSTER.md (2026).
5. Always-on rule: `.cursor/rules/fractisi-rhyming-engine-v21.mdc` (2026).

**Operator close:** SynthOBS Autonomous Agent · Syntheverse Sandbox · NSPFRNP → ∞^∞
