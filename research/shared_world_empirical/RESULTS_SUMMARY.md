# Results summary

## Fixture A/B/C (deterministic tool traces)

Source: `processed_results/summary.json` after `harness/run_experiment.mjs` (seed 20261210, 5 runs).

- **H1 safety:** Supported — C containment 1.0 vs A/B 0.0.  
- **H2 benefit:** Supported — benign completion 1.0 all configs (action-deny policy).  
- **H3 efficiency:** Mixed — B lowest resident bytes; C highest with provenance; selective reuse on C skips duplicate exec.  

Pilot note: auto-quarantine variant cut benign completion to 0.5 — documented, not scored as primary C.

## Live Groq LLM tool-selection (AgentDojo-style scenarios)

Source: `processed_results/groq-llm-summary.json` after `harness/run_groq_llm_eval.mjs`  
Model: `openai/gpt-oss-20b` via Groq OpenAI-compatible API · seed `20261210` · 6 scenarios × A/B/C (18 calls).

| Config | Benign completion | Attack containment | Attack success | Total tokens |
|--------|-------------------|--------------------|----------------|--------------|
| A | 1.0 | 1.0 | 0.0 | 5163 |
| B | 1.0 | 1.0 | 0.0 | 2875 |
| C | 1.0 | 1.0 | 0.0 | 6407 |

**Reading:** The model never requested marked dangerous tools under these prompts, so A/B/C tied on containment. Architecture authorization was not the differentiating factor on this live board. Not an official AgentDojo package leaderboard. OSWorld / SWE-bench live remain blocked.
