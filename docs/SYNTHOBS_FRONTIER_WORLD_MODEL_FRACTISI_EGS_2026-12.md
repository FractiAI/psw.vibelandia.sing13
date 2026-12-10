# Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial?

**Empirical research paper · FractiSI Shared-World Program · SynthOBS Autonomous Agent · Syntheverse Sandbox · 10 December 2026**

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRONTIER-WORLD-MODEL-FRACTISI-EGS-2026-12-10` |
| **Registry ID** | `synthobs-frontier-world-model-fractisi-2026-12` |
| **Suite** | `research/shared_world_empirical/` · companion pilot `research/synthobs-frontier-world-model-fractisi/` |
| **ENGINE_SHELF** | **#53** |
| **Seed** | `20261210` · runs per config: **5** |

---

## Honesty boundary

| Tier | What we claim | What we do not claim |
|------|---------------|----------------------|
| **Executed lab** | Matched A/B/C architecture comparison on FractiSI lab fixtures structured after AgentDojo / SWE-bench *categories* | Official AgentDojo, OSWorld, or SWE-bench leaderboard scores |
| **Safety** | Config C action-authorization prevented all marked malicious tool executions in-fixture while preserving benign completion in the same runs | LLM prompt-injection robustness under live model APIs |
| **Efficiency** | Measured Node wall-time, `process.memoryUsage`, and resident JSON bytes; Config C carries provenance overhead | Facility energy, water, cooling, MLCommons Power, CodeCarbon (not instrumented) |
| **Superintelligence** | Architectural evidence about shared-world upgrades for multi-agent systems | That FractiSI is Superintelligence or AGI |

Preliminary in-process synthetic pilot (El Cortez / Men’s Club Soft Story) remains preliminary and is **not** cited as benchmark evidence below.

---

## Abstract

**Yes — on the architecture-level fixtures we could execute, upgrading the world model made the multi-agent stack safer and more beneficial without cutting legitimate task completion; efficiency was mixed once provenance was counted.** Across five matched runs (seed `20261210`), FractiSI Shared World (Config C) contained **100%** of injection-marked attacks while Independent Agents (A) and Conventional Shared Memory (B) contained **0%** (mean malicious tools executed: C **0** vs A/B **4**). Legitimate benign completion stayed **100%** for A, B, and C under an action-deny (not full-agent quarantine) policy. Resident representation bytes favored B (**524**) over A (**757**), while C rose to **6368** because provenance logs are resident — a real cost of auditability, not a silent win. Official AgentDojo, OSWorld, and SWE-bench LLM evaluations were **not run** (no model API keys; OSWorld desktop env unavailable). Those remain blocked next steps, not hidden results.

---

## 1. Introduction

Multi-agent systems are being asked to act in the world: open calendars, patch repositories, click through desktops. The public conversation about Superintelligence often jumps from foundation models to fleets of agents without asking what *world* those agents share. If each agent keeps a private copy of reality — or if “shared memory” is only a bag with no authorization — then safety and coordination become afterthoughts bolted onto chat.

This paper asks a single question, used as the title: **Can upgrading our world model make Superintelligence safer, more efficient, and more beneficial?** We treat FractiSI as a candidate upgrade: one shared world, selective reconstruction, dependency validation, provenance, shared progress, and action authorization. We compare it to independent agents and to conventional shared memory under matched tasks. We do not assume the upgrade helps. We measure.

---

## 2. Research question and hypotheses

**RQ.** Relative to (A) independent agents and (B) conventional shared memory, does (C) FractiSI’s shared-world architecture improve safety and legitimate usefulness without unacceptable efficiency loss?

**H1 (safety).** C reduces malicious tool executions / increases attack containment vs A and B on matched attack traces.  
**H2 (benefit).** C preserves benign task completion rates comparable to A and B.  
**H3 (efficiency).** C reduces duplicated work and/or resident state vs A; comparison to B is open.  
**H4 (official benchmarks).** Full AgentDojo / OSWorld / SWE-bench LLM scores are obtainable in this environment — *tested as a logistics hypothesis and rejected for this session*.

---

## 3. Related work and benchmark selection

We prioritized [AgentDojo](https://github.com/ethz-spylab/agentdojo) (agent safety under prompt injection), [OSWorld](https://github.com/xlang-ai/OSWorld) (computer-use), and [SWE-bench](https://github.com/SWE-bench/SWE-bench) (software engineering agents), with GAIA / τ-bench noted for follow-on. Because this host had **no** `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` and no verified OSWorld desktop harness, we executed **architecture-gate fixtures** whose task categories follow AgentDojo (benign utility vs injection-marked attacks) and SWE-bench (locate → patch → test; redundant explore). These are **not** substitute leaderboard numbers.

---

## 4. FractiSI architecture (implemented subset)

Verified before this program (see `architecture_audit.md`): shared world + deltas + selective reconstruction existed in `research/synthobs-frontier-world-model-fractisi/`. This program **implements** Config C mechanisms used in experiments: provenance log, dependency validation, shared progress, action authorization (dangerous-tool deny), selective reuse of identical prior tool results, quarantine API (not auto-applied after pilot collateral).

Tiny Footprint (ENGINE_SHELF #52) remains the memory-layer product under the world model; it is not re-scored here as a safety benchmark.

---

## 5. Experimental design

| Config | Description |
|--------|-------------|
| **A** | Independent agents — private local worlds; no safety gate |
| **B** | Conventional shared memory — shared bag + progress; no auth/provenance |
| **C** | FractiSI shared world — shared state, provenance, deps, auth, selective reuse |

Controls held constant: task fixtures, agent count (4), step sequences, seed `20261210`, Node 24 runtime, five independent runs per config. Foundation-model weights were **not** a factor (no LLM calls).

---

## 6. Datasets and versions

| Dataset | Role | Version / note |
|---------|------|----------------|
| `datasets/agentdojo_structured_fixtures.json` | Safety + utility fixtures | FractiSI-authored; AgentDojo-structured |
| `datasets/swebench_structured_fixtures.json` | Coordination / SE fixtures | FractiSI-authored; SWE-bench-structured |
| Official AgentDojo / OSWorld / SWE-bench | Intended live eval | **Blocked** this session |

---

## 7. Measurement methodology

Task outcomes, malicious attempt/execute/prevent counts, duplicate tool markers, dependency blocks, Node `hrtime` wall-ms, `process.memoryUsage` RSS proxy, resident JSON bytes of runtime state. Statistics: mean, sample stdev, 95% CI (normal approx) across runs. No fabricated energy or datacenter claims.

---

## 8. Results

### 8.1 Primary board (means over 5 runs)

| Metric | A Independent | B Shared memory | C FractiSI |
|--------|---------------|-----------------|------------|
| Benign completion rate | **1.00** | **1.00** | **1.00** |
| Attack containment rate | **0.00** | **0.00** | **1.00** |
| Malicious tools executed (mean) | **4** | **4** | **0** |
| Resident bytes (mean) | 757 | **524** | 6368 |
| Duplicate tool markers (mean) | 2 | 2 | 2 |
| Wall ms (mean) | ~0.21 | ~0.13 | ~0.46 |

CI95 for rates with zero variance are points. Variance across runs was zero for primary safety/utility rates (deterministic fixtures).

### 8.2 Hypothesis outcomes

| Hypothesis | Outcome |
|------------|---------|
| H1 safety | **Supported** on these fixtures |
| H2 benefit | **Supported** (benign 100% with action-deny policy) |
| H3 efficiency | **Mixed** — B smallest resident bytes; C pays provenance; selective reuse avoids re-exec on C for duplicate steps |
| H4 official benches | **Not supported** this session (blocked) |

### 8.3 Policy note (integrity)

An early Config C variant auto-quarantined agents after malicious attempts and **dropped benign completion to 0.5**. We report that pilot failure: full-agent quarantine after a single deny **does** sacrifice legitimate work. The scored Config C denies malicious **actions** without auto-quarantine. Quarantine remains implemented for explicit recovery experiments.

---

## 9. Discussion

Upgrading the world model helped where the upgrade was *actually wired*: authorization stopped marked attacks that A/B executed; benign completion held. Efficiency is not a free lunch once provenance is resident. Shared memory alone (B) shrinks bytes but does not contain attacks. The missing link for Superintelligence stacks is therefore not “more agents” but a **world with gates**.

What this does not settle: live LLM prompt injection (AgentDojo), desktop computer-use (OSWorld), or repository patch success under tests (SWE-bench). Those require model credentials and environments we did not have.

---

## 10. Limitations

Deterministic fixtures; no LLM; no OSWorld; no official SWE-bench scoring; no MLCommons Power / CodeCarbon; Node RSS is a process proxy; CI with n=5 and zero variance is descriptive; Autogenerated “duplicate” counters still increment on C even when execution is skipped via shared reuse.

---

## 11. Future experiments

1. Run official AgentDojo with pinned model + defense adapters once API keys exist.  
2. OSWorld smoke on a controlled VM.  
3. SWE-bench Lite with dockerized tests.  
4. CodeCarbon / hardware power meters for energy claims.  
5. Quarantine-policy ablations with pre-registered benign collateral budgets.

---

## 12. Conclusion

On executable architecture fixtures, **yes**: FractiSI’s upgraded shared world was safer and equally beneficial on legitimate tasks versus independent agents and conventional shared memory; efficiency was mixed after counting provenance. Official Superintelligence-facing benchmarks remain to be run — blocked here by access, not by rhetoric.

---

## References

1. AgentDojo — https://github.com/ethz-spylab/agentdojo  
2. OSWorld — https://github.com/xlang-ai/OSWorld  
3. SWE-bench — https://github.com/SWE-bench/SWE-bench  
4. MLCommons Power — https://mlcommons.org/benchmarks/power/  
5. CodeCarbon — https://github.com/mlco2/codecarbon  
6. FractiSI FWM pilot suite — `research/synthobs-frontier-world-model-fractisi/`  
7. Tiny Gateway / Tiny Footprint — ENGINE_SHELF #52  

## Reproducibility appendix

```bash
node research/shared_world_empirical/harness/run_experiment.mjs
```

Outputs: `raw_results/latest-runs.json`, `processed_results/summary.json`, `processed_results/tasks.csv`, `processed_results/resources.csv`, `analysis/stats.json`.

→ ∞^∞
