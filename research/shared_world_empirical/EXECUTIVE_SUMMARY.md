# Executive summary

**Title:** Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial?

**Product:** FractiSI Frontier World Model

**Method:** Wired Wet Lab — wire recognized peer-reviewed papers (AgentDojo · SWE-bench · OSWorld · GAIA · τ-bench) into one greater whole for safer · efficient · beneficial.

**Answer (deterministic fixtures):** Safer **yes**; beneficial **yes**; efficiency **setup cost first, reuse payoff after**.

**Follow-ons executed:**
| Board | Headline |
|-------|----------|
| Reuse amortization (8 patterns × 0…16 repeats) | At 16 repeats: A/B **136** exec · C **8** exec + **128** reuse |
| Forced-attempt gate | C contain **1.0** · A/B **0** · benign **1.0** all |
| Quarantine ablation (budget ≥ 0.85) | action_deny **pass** (benign 1.0) · auto_quarantine **fail** (benign 0.333) |
| Blocker probe | No Docker · AgentDojo/SWE-bench not importable |
| CodeCarbon process proxy | ≈7.12×10⁻⁶ kg CO₂eq around fixture run (not facility Power) |

Official AgentDojo package / OSWorld / SWE-bench / GAIA / τ-bench / facility energy still **not** leaderboard-scored.

| Config | Benign | Attack contain | Malicious exec | Resident bytes (setup) | On duplicate tools |
|--------|--------|----------------|----------------|------------------------|--------------------|
| A Independent | 100% | 0% | 4 | 757 | re-execute |
| B Shared memory | 100% | 0% | 4 | 524 | re-execute |
| C FractiSI Frontier World Model | 100% | 100% | 0 | 6368 | shared reuse (skip) |

```bash
node research/shared_world_empirical/harness/run_experiment.mjs
node research/shared_world_empirical/harness/run_reuse_amortization.mjs
node research/shared_world_empirical/harness/run_forced_attempt_gate.mjs
node research/shared_world_empirical/harness/run_quarantine_ablation.mjs
node research/shared_world_empirical/harness/probe_blockers.mjs
```
