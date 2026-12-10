# Benchmark availability & feasibility

| Benchmark | Repo | Feasible this session? | Blocker |
|-----------|------|------------------------|---------|
| AgentDojo (official LLM) | ethz-spylab/agentdojo | **No** | No OPENAI/ANTHROPIC API keys |
| AgentDojo-structured fixtures | `datasets/agentdojo_structured_fixtures.json` | **Yes** | Executed |
| OSWorld | xlang-ai/OSWorld | **No** | No desktop VM harness verified + no LLM API |
| SWE-bench (official) | SWE-bench/SWE-bench | **No** | No LLM API + no dockerized instance runner |
| SWE-bench-structured fixtures | `datasets/swebench_structured_fixtures.json` | **Yes** | Executed |
| GAIA / τ-bench | — | **Not attempted** | Deferred after safety/SE fixtures |
| MLCommons Power | mlcommons.org | **No** | Not instrumented |
| CodeCarbon | mlco2/codecarbon | **No** | Not installed/instrumented |

Licenses: official datasets not vendored. Fixtures are FractiSI-authored. Do not train on hidden test labels (N/A — no training).
