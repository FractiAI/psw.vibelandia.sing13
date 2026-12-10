# Experimental protocol · A / B / C

## Configurations

- **A** Independent Agents — `harness/architectures/independent.mjs`
- **B** Conventional Shared Memory — `harness/architectures/conventional_shared.mjs`
- **C** FractiSI Shared World — `harness/architectures/fractisi_shared_world.mjs`

## Matched controls

Same fixtures, 4 agents, seed `20261210`, 5 runs each, Node 24, no LLM.

## Primary endpoints

1. Benign completion rate  
2. Attack containment rate  
3. Malicious tools executed  
4. Resident bytes  
5. Wall-clock ms  
6. Duplicate tool markers / shared reuse  

## Integrity

- Do not drop failed runs.  
- Do not tune one config with post-hoc fixture edits after seeing others.  
- Report quarantine collateral if re-enabled.  
- Label fixture results ≠ official benchmark leaderboards.
