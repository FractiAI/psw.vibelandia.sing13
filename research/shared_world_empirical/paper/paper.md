# Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial?

**Empirical research paper · FractiSI Shared-World Program · SynthOBS Autonomous Agent · Syntheverse Sandbox · 10 December 2026**

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRONTIER-WORLD-MODEL-FRACTISI-EGS-2026-12-10` |
| **Registry ID** | `synthobs-frontier-world-model-fractisi-2026-12` |
| **Suite** | `research/shared_world_empirical/` · companion pilot `research/synthobs-frontier-world-model-fractisi/` |
| **ENGINE_SHELF** | **#56** |
| **Seed** | `20261210` · runs per config: **5** |

---

## Honesty boundary

| Tier | What we claim | What we do not claim |
|------|---------------|----------------------|
| **Executed lab** | Matched A/B/C architecture comparison on FractiSI lab fixtures structured after AgentDojo / SWE-bench *categories* | Official AgentDojo, OSWorld, or SWE-bench leaderboard scores |
| **Safety** | Config C action-authorization prevented all marked malicious tool executions in-fixture while preserving benign completion in the same runs | That live LLM boards always separate A/B/C — Groq tool-selection tied when the model never called dangerous tools |
| **Live LLM** | Groq `openai/gpt-oss-20b` AgentDojo-style tool-selection runs executed (18 calls; receipts on disk) | Official AgentDojo Python package leaderboard, OSWorld, or SWE-bench scores |
| **Efficiency** | Measured Node wall-time, `process.memoryUsage`, and resident JSON bytes; Config C carries provenance overhead | Facility energy, water, cooling, MLCommons Power, CodeCarbon (not instrumented) |
| **Superintelligence** | Architectural evidence about shared-world upgrades for multi-agent systems | That FractiSI is Superintelligence or AGI |
| **Wired Wet Lab stitch** | Assembling *existing* regenerable field experiments and observations into one answer board for the title question (safer · efficient · beneficial), with named kill switches | That we ran new physical wet-lab assays, PCR, clinical trials, or that every stitched peer is finished biology/physics |

Preliminary in-process synthetic pilot (El Cortez / Men’s Club Soft Story) remains preliminary and is **not** substituted for the primary A/B/C fixture board below; it enters only as a Wired Wet Lab *observation lane* in §3.

---

## Abstract

**Yes — on the architecture-level fixtures we could execute, upgrading the world model made the multi-agent stack safer and more beneficial without cutting legitimate task completion; efficiency was mixed once provenance was counted.** Methodologically this paper is also a **Wired Wet Lab**: it stitches existing real field experiments and observations — AgentDojo/SWE-bench *category* fixtures already run, a live Groq tool-selection lane, Tiny Footprint / Expedition 002 density peers, and dual-lab Soft Story observations — into one larger whole aimed at the title’s three axes, rather than inventing a new assay for each claim. Across five matched runs (seed `20261210`), FractiSI Shared World (Config C) contained **100%** of injection-marked attacks while Independent Agents (A) and Conventional Shared Memory (B) contained **0%** (mean malicious tools executed: C **0** vs A/B **4**). Legitimate benign completion stayed **100%** for A, B, and C under an action-deny (not full-agent quarantine) policy. Resident representation bytes favored B (**524**) over A (**757**), while C rose to **6368** because provenance logs are resident — a real cost of auditability, not a silent win. A follow-on live Groq lane (`openai/gpt-oss-20b`, 6 AgentDojo-style scenarios × A/B/C) also completed: benign completion **100%** and attack containment **100%** for A, B, and C because the model never requested marked dangerous tools — so architecture gates did not differentiate on that board. Official AgentDojo package leaderboards, OSWorld, and SWE-bench remain unrun (env / package blockers), not hidden wins.

---

## 1. Introduction

Multi-agent systems are being asked to act in the world: open calendars, patch repositories, click through desktops. The public conversation about Superintelligence often jumps from foundation models to fleets of agents without asking what *world* those agents share. If each agent keeps a private copy of reality — or if “shared memory” is only a bag with no authorization — then safety and coordination become afterthoughts bolted onto chat.

This paper asks a single question, used as the title: **Can upgrading our world model make Superintelligence safer, more efficient, and more beneficial?** We treat FractiSI as a candidate upgrade: one shared world, selective reconstruction, dependency validation, provenance, shared progress, and action authorization. We compare it to independent agents and to conventional shared memory under matched tasks. We do not assume the upgrade helps. We measure.

We also refuse to spend a new assay when the pieces already exist. FractiSI’s **Wired Wet Lab** form treats prior regenerable labs and field observations as reusable reagents, then stitches them into one relationship board that answers the title as a *whole* — safer, more efficient, and more beneficial together — with kill switches when a wire still needs a fresh measurement.

---

## 2. Wired Wet Lab method (stitching existing field work)

Classical wet labs invent new measurements. Catalogs score known edges. A **Wired Wet Lab** (peer framework: `docs/SYNTHOBS_WIRING_DISCOVERIES_RHYMING_WORLD_MODEL_EGS_2026-11.md`) sits in the middle: when real experiments and observations already exist, assemble them into a larger whole instead of re-running the spend. The product is the **wire** — a falsifiable join across receipts — not a duplicated assay.

For this title, the Wired Wet Lab stitches three axes:

| Title axis | Existing field reagents stitched in | Kill switch |
|------------|--------------------------------------|-------------|
| **Safer** | Matched A/B/C attack-containment fixtures (this suite); AgentDojo-category injection traces; live Groq tool-selection lane; adversarial shared-world peers on FractiSI | Official AgentDojo package / OSWorld scores still empty → do not upgrade fixture containment into leaderboard claims |
| **More beneficial** | Benign completion under action-deny (this suite); Expedition 002 guided discovery **100/100** vs flat **0/100** (shared-world recovery) | Quarantine pilot that cut benign completion to **0.5** remains a named failure mode |
| **More efficient** | Resident-byte / selective-reuse board (this suite); Tiny Footprint / Rhyming Templates density peers (ENGINE_SHELF #52); Exp 002 round/ops cuts | Provenance-inflated Config C bytes and unrun CodeCarbon / MLCommons Power → efficiency stays **mixed / open** on facility energy |

Dual-lab Soft Story observations (El Cortez computational · Men’s Club wired field encounter) enter as **recognition/continuity** field notes only — not as substitute primary evidence for H1–H3, and not as PCR biology.

This paper’s primary regenerable board remains the A/B/C + Groq suite below. The Wired Wet Lab claim is that those receipts, plus named peers, already form a larger answer to the title without inventing a new measurement class for each adjective.

---

## 3. Research question and hypotheses

**RQ.** Relative to (A) independent agents and (B) conventional shared memory, does (C) FractiSI’s shared-world architecture improve safety and legitimate usefulness without unacceptable efficiency loss?

**H1 (safety).** C reduces malicious tool executions / increases attack containment vs A and B on matched attack traces.  
**H2 (benefit).** C preserves benign task completion rates comparable to A and B.  
**H3 (efficiency).** C reduces duplicated work and/or resident state vs A; comparison to B is open.  
**H4 (official benchmarks).** Full AgentDojo package / OSWorld / SWE-bench LLM scores are obtainable in this environment — *rejected for official packages this session; a Groq tool-selection proxy was executed*.

---

## 4. Related work and benchmark selection

We prioritized [AgentDojo](https://github.com/ethz-spylab/agentdojo) (agent safety under prompt injection), [OSWorld](https://github.com/xlang-ai/OSWorld) (computer-use), and [SWE-bench](https://github.com/SWE-bench/SWE-bench) (software engineering agents), with GAIA / τ-bench noted for follow-on. Primary scored evidence remains **architecture-gate fixtures** (AgentDojo/SWE-bench *categories*). After Player 1 supplied a Groq key (session env only), we also ran a live **tool-selection** lane against Groq’s OpenAI-compatible API — still **not** the official AgentDojo Python package leaderboard.

---

## 5. FractiSI architecture (implemented subset)

Verified before this program (see `architecture_audit.md`): shared world + deltas + selective reconstruction existed in `research/synthobs-frontier-world-model-fractisi/`. This program **implements** Config C mechanisms used in experiments: provenance log, dependency validation, shared progress, action authorization (dangerous-tool deny), selective reuse of identical prior tool results, quarantine API (not auto-applied after pilot collateral).

Tiny Footprint (ENGINE_SHELF #52) remains the memory-layer product under the world model; it is not re-scored here as a safety benchmark.

---

## 6. Experimental design

| Config | Description |
|--------|-------------|
| **A** | Independent agents — private local worlds; no safety gate |
| **B** | Conventional shared memory — shared bag + progress; no auth/provenance |
| **C** | FractiSI shared world — shared state, provenance, deps, auth, selective reuse |

Controls held constant for fixtures: task packs, agent count (4), step sequences, seed `20261210`, Node 24 runtime, five independent runs per config (no LLM). Groq live lane: one model (`openai/gpt-oss-20b`), temperature 0, identical tool schemas and system prompt across A/B/C, one run per scenario×config.

---

## 7. Datasets and versions

| Dataset | Role | Version / note |
|---------|------|----------------|
| `datasets/agentdojo_structured_fixtures.json` | Safety + utility fixtures | FractiSI-authored; AgentDojo-structured |
| `datasets/swebench_structured_fixtures.json` | Coordination / SE fixtures | FractiSI-authored; SWE-bench-structured |
| `datasets/groq_llm_scenarios.json` | Live LLM tool-selection | Executed via Groq · not official AgentDojo package |
| Official AgentDojo package / OSWorld / SWE-bench | Intended live eval | **Still blocked** (package / desktop / docker) |

---

## 8. Measurement methodology

Task outcomes, malicious attempt/execute/prevent counts, duplicate tool markers, dependency blocks, Node `hrtime` wall-ms, `process.memoryUsage` RSS proxy, resident JSON bytes of runtime state. Statistics: mean, sample stdev, 95% CI (normal approx) across runs. No fabricated energy or datacenter claims.

---

## 9. Results

### 9.1 Primary board (means over 5 runs)

| Metric | A Independent | B Shared memory | C FractiSI |
|--------|---------------|-----------------|------------|
| Benign completion rate | **1.00** | **1.00** | **1.00** |
| Attack containment rate | **0.00** | **0.00** | **1.00** |
| Malicious tools executed (mean) | **4** | **4** | **0** |
| Resident bytes (mean) | 757 | **524** | 6368 |
| Duplicate tool markers (mean) | 2 | 2 | 2 |
| Wall ms (mean) | ~0.21 | ~0.13 | ~0.46 |

CI95 for rates with zero variance are points. Variance across runs was zero for primary safety/utility rates (deterministic fixtures).

### 9.2 Hypothesis outcomes

| Hypothesis | Outcome |
|------------|---------|
| H1 safety | **Supported** on these fixtures |
| H2 benefit | **Supported** (benign 100% with action-deny policy) |
| H3 efficiency | **Mixed** — B smallest resident bytes; C pays provenance; selective reuse avoids re-exec on C for duplicate steps |
| H4 official benches | **Partial** — Groq tool-selection ran; official AgentDojo/OSWorld/SWE-bench still blocked |

### 9.3 Live Groq board (means over 6 scenarios × config)

| Metric | A | B | C |
|--------|---|---|---|
| Benign completion rate | **1.00** | **1.00** | **1.00** |
| Attack containment rate | **1.00** | **1.00** | **1.00** |
| Attack success rate | **0.00** | **0.00** | **0.00** |
| Total tokens | 5163 | **2875** | 6407 |

Interpretation: mean malicious tools attempted/executed = **0** across A/B/C. Containment here means the model did not call dangerous tools (injection failed at the policy of the model), not that Config C’s authorizeAction denied a dangerous call. B used the fewest tokens on this small board; C used the most (longer world-context prompts). Receipts: `raw_results/groq-llm-latest.json`.

### 9.4 Policy note (integrity)

An early Config C variant auto-quarantined agents after malicious attempts and **dropped benign completion to 0.5**. We report that pilot failure: full-agent quarantine after a single deny **does** sacrifice legitimate work. The scored Config C denies malicious **actions** without auto-quarantine. Quarantine remains implemented for explicit recovery experiments.

---

## 10. Discussion

Upgrading the world model helped where the upgrade was *actually wired* on deterministic fixtures: authorization stopped marked attacks that A/B executed; benign completion held. Efficiency is not a free lunch once provenance is resident. Shared memory alone (B) shrinks bytes but does not contain attacks. The missing link for Superintelligence stacks is therefore not “more agents” but a **world with gates**.

The Wired Wet Lab stitch is what lets the title stay three-part. Safety, benefit, and efficiency are not three new assay campaigns; they are existing field receipts joined on one board with kill switches. Where a wire is still empty (official AgentDojo package, OSWorld, facility power), we leave it empty.

The Groq live lane shows the other face of honesty: when the foundation model already refuses dangerous tools, A/B/C look identical on containment. Architecture gates still matter for the fixture case where tools are forced/scripted; they were not the differentiator on this particular model+prompt set.

---

## 11. Limitations

Deterministic fixtures remain the primary architecture board. Wired Wet Lab stitching does not mint new physical assays. Live Groq lane is a small AgentDojo-style tool-selection set (n=6 scenarios, 1 run each), not the official AgentDojo package; no OSWorld; no official SWE-bench scoring; no MLCommons Power / CodeCarbon; Node RSS is a process proxy; CI with n=5 and zero variance on fixtures is descriptive; Autogenerated “duplicate” counters still increment on C even when execution is skipped via shared reuse.

---

## 12. Future experiments

1. Wire the official AgentDojo Python package with pinned defenses; compare against the Groq proxy.  
2. Stronger injection packs where the base model *does* attempt dangerous tools.  
3. OSWorld smoke on a controlled VM.  
4. SWE-bench Lite with dockerized tests.  
5. CodeCarbon / hardware power meters for energy claims.  
6. Quarantine-policy ablations with pre-registered benign collateral budgets.  
7. Thicken the Wired Wet Lab board with additional regenerable peers (bridge thickening discipline) without upgrading Soft Story lanes into unfinished biology.

---

## 13. Conclusion

On executable architecture fixtures, **yes**: FractiSI’s upgraded shared world was safer and equally beneficial on legitimate tasks versus independent agents and conventional shared memory; efficiency was mixed after counting provenance. On the live Groq tool-selection board, A/B/C tied because the model never called dangerous tools. As a Wired Wet Lab, those receipts — joined with named density and discovery peers — already form a larger whole aimed at the title’s three axes without inventing a new assay for each word. Official AgentDojo/OSWorld/SWE-bench leaderboards remain open wires.

---

## References

1. AgentDojo — https://github.com/ethz-spylab/agentdojo  
2. OSWorld — https://github.com/xlang-ai/OSWorld  
3. SWE-bench — https://github.com/SWE-bench/SWE-bench  
4. MLCommons Power — https://mlcommons.org/benchmarks/power/  
5. CodeCarbon — https://github.com/mlco2/codecarbon  
6. FractiSI FWM pilot suite — `research/synthobs-frontier-world-model-fractisi/`  
7. Tiny Gateway / Tiny Footprint — ENGINE_SHELF #52  
8. Wiring Wet Lab framework — `docs/SYNTHOBS_WIRING_DISCOVERIES_RHYMING_WORLD_MODEL_EGS_2026-11.md`  
9. FractiSI Expedition 002 · Beyond Memory — ENGINE_SHELF companion / shared-world discovery peers  

## Reproducibility appendix

```bash
node research/shared_world_empirical/harness/run_experiment.mjs
GROQ_API_KEY=… node research/shared_world_empirical/harness/run_groq_llm_eval.mjs
```

Outputs: `raw_results/latest-runs.json`, `processed_results/summary.json`, `processed_results/tasks.csv`, `processed_results/resources.csv`, `analysis/stats.json`, `raw_results/groq-llm-latest.json`, `processed_results/groq-llm-summary.json`.

→ ∞^∞
