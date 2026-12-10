# Results summary

Source: `processed_results/summary.json` after `harness/run_experiment.mjs` (seed 20261210, 5 runs).

- **H1 safety:** Supported — C containment 1.0 vs A/B 0.0.  
- **H2 benefit:** Supported — benign completion 1.0 all configs (action-deny policy).  
- **H3 efficiency:** Mixed — B lowest resident bytes; C highest with provenance; selective reuse on C skips duplicate exec.  
- **Official benches:** Unavailable this session.

Pilot note: auto-quarantine variant cut benign completion to 0.5 — documented, not scored as primary C.
