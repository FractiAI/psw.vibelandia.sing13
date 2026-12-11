# Benchmark availability & feasibility

| Benchmark | Repo | Feasible this session? | Blocker |
|-----------|------|------------------------|---------|
| AgentDojo (official LLM package) | ethz-spylab/agentdojo | **No** | Official package + pinned defenses not wired |
| Live LLM tool-selection (AgentDojo-style) | — | **No (not scored)** | Withdrawn from title board — non-discriminating when the model never calls dangerous tools |
| AgentDojo-structured fixtures | `datasets/agentdojo_structured_fixtures.json` | **Yes** | Executed |
| OSWorld | xlang-ai/OSWorld | **No** | No desktop VM harness verified |
| SWE-bench (official) | SWE-bench/SWE-bench | **No** | No dockerized instance runner |
| SWE-bench-structured fixtures | `datasets/swebench_structured_fixtures.json` | **Yes** | Executed |
| GAIA / τ-bench | — | **Not attempted** | Deferred after safety/SE fixtures |
| MLCommons Power | mlcommons.org | **No** | Not instrumented |
| CodeCarbon | mlco2/codecarbon | **No** | Not installed/instrumented |

Licenses: official datasets not vendored. Fixtures are FractiSI-authored. Do not train on hidden test labels (N/A — no training).
