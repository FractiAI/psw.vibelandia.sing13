# Executive summary

**Title:** Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial?

**Method:** Wired Wet Lab — wire recognized peer-reviewed papers (AgentDojo · SWE-bench · OSWorld) into one greater whole for safer · efficient · beneficial (not a new assay per adjective).

**Answer (deterministic fixtures):** Safer **yes**; beneficial (benign completion) **yes**; efficient **mixed** (provenance costs bytes).

**Answer (live Groq tool-selection):** A/B/C tied — model refused dangerous tools; architecture gate not differentiating on that board. Official AgentDojo package / OSWorld / SWE-bench still **not** leaderboard-scored.

| Config | Benign | Attack contain | Malicious exec | Resident bytes |
|--------|--------|----------------|----------------|----------------|
| A Independent | 100% | 0% | 4 | 757 |
| B Shared memory | 100% | 0% | 4 | 524 |
| C FractiSI | 100% | 100% | 0 | 6368 |

Reproduce fixtures: `node research/shared_world_empirical/harness/run_experiment.mjs`  
Reproduce Groq lane: `GROQ_API_KEY=… node research/shared_world_empirical/harness/run_groq_llm_eval.mjs`
