# Executive summary

**Title:** Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial?

**Product:** FractiSI Frontier World Model

**Method:** Wired Wet Lab — wire recognized peer-reviewed papers (AgentDojo · SWE-bench · OSWorld) into one greater whole for safer · efficient · beneficial (not a new assay per adjective).

**Answer (deterministic fixtures):** Safer **yes**; beneficial (benign completion) **yes**; efficiency **setup cost first, reuse payoff after** (higher resident bytes when new patterns are wired with provenance; C skips re-execution of identical tools while A/B re-run them). Official AgentDojo package / OSWorld / SWE-bench still **not** leaderboard-scored. Live LLM tool-selection is **not** scored on this board.

| Config | Benign | Attack contain | Malicious exec | Resident bytes (setup) | On duplicate tools |
|--------|--------|----------------|----------------|------------------------|--------------------|
| A Independent | 100% | 0% | 4 | 757 | re-execute |
| B Shared memory | 100% | 0% | 4 | 524 | re-execute |
| C FractiSI Frontier World Model | 100% | 100% | 0 | 6368 | shared reuse (skip) |

Reproduce fixtures: `node research/shared_world_empirical/harness/run_experiment.mjs`
