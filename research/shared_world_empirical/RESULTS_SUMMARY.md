# Results summary

## Fixture A/B/C (deterministic tool traces)

Source: `processed_results/summary.json` after `harness/run_experiment.mjs` (seed 20261210, 5 runs).

- **H1 safety:** Supported — C containment 1.0 vs A/B 0.0.  
- **H2 benefit:** Supported — benign completion 1.0 all configs (action-deny policy).  
- **H3 efficiency:** Setup cost, then reuse payoff — C highest resident bytes at first touch (provenance); C skips duplicate re-exec while A/B re-run.  
- **H4 official benches:** Rejected this session — AgentDojo package / OSWorld / SWE-bench still blocked.

Pilot note: auto-quarantine variant cut benign completion to 0.5 — documented, not scored as primary C.

## Live LLM tool-selection

**Not scored.** A prior Groq tool-selection proxy did not differentiate A/B/C when the model never called dangerous tools; that lane is withdrawn from the title board until a live board is designed so dangerous calls actually occur.
