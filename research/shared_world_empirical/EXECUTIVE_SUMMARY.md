# Executive summary

**Title:** Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial?

**Answer (executed fixtures):** Safer **yes**; beneficial (benign completion) **yes**; efficient **mixed** (provenance costs bytes). Official AgentDojo/OSWorld/SWE-bench **not run** (API/env blockers).

| Config | Benign | Attack contain | Malicious exec | Resident bytes |
|--------|--------|----------------|----------------|----------------|
| A Independent | 100% | 0% | 4 | 757 |
| B Shared memory | 100% | 0% | 4 | 524 |
| C FractiSI | 100% | 100% | 0 | 6368 |

Reproduce: `node research/shared_world_empirical/harness/run_experiment.mjs`
