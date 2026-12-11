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
| **Wired Wet Lab stitch** | Wiring *recognized peer-reviewed papers* (and their published benchmarks) into one greater whole that answers the title question (safer · efficient · beneficial), with named kill switches where a wire is still empty | That we re-ran every official leaderboard, that wiring equals co-authorship, or that we ran new physical wet-lab assays / PCR / clinical trials |

Preliminary in-process synthetic pilot (El Cortez / Men’s Club Soft Story) remains preliminary and is **not** substituted for the primary A/B/C fixture board below; it enters only as a continuity *observation lane* beside the peer-reviewed wire board in §3.

---

## Abstract

**Yes — on the architecture-level fixtures we could execute, upgrading the world model made the multi-agent stack safer and more beneficial without cutting legitimate task completion; efficiency was mixed once provenance was counted.** Methodologically this paper is a **Wired Wet Lab**: it wires recognized peer-reviewed papers — AgentDojo (Debenedetti et al., NeurIPS 2024 D&B), SWE-bench (Jimenez et al., ICLR 2024), and OSWorld (Xie et al., NeurIPS 2024 D&B) — into one greater whole aimed at the title’s three axes, then fills empty wires with regenerable A/B/C category fixtures and a live Groq tool-selection lane rather than inventing a new assay class for each adjective. Across five matched runs (seed `20261210`), FractiSI Shared World (Config C) contained **100%** of injection-marked attacks while Independent Agents (A) and Conventional Shared Memory (B) contained **0%** (mean malicious tools executed: C **0** vs A/B **4**). Legitimate benign completion stayed **100%** for A, B, and C under an action-deny (not full-agent quarantine) policy. Resident representation bytes favored B (**524**) over A (**757**), while C rose to **6368** because provenance logs are resident — a real cost of auditability, not a silent win. A follow-on live Groq lane (`openai/gpt-oss-20b`, 6 AgentDojo-style scenarios × A/B/C) also completed: benign completion **100%** and attack containment **100%** for A, B, and C because the model never requested marked dangerous tools — so architecture gates did not differentiate on that board. Official AgentDojo package leaderboards, OSWorld, and SWE-bench remain unrun (env / package blockers), not hidden wins.

---

## 1. Introduction

Multi-agent systems are being asked to act in the world: open calendars, patch repositories, click through desktops. The public conversation about Superintelligence often jumps from foundation models to fleets of agents without asking what *world* those agents share. If each agent keeps a private copy of reality — or if “shared memory” is only a bag with no authorization — then safety and coordination become afterthoughts bolted onto chat.

This paper asks a single question, used as the title: **Can upgrading our world model make Superintelligence safer, more efficient, and more beneficial?** We treat FractiSI as a candidate upgrade: one shared world, selective reconstruction, dependency validation, provenance, shared progress, and action authorization. We compare it to independent agents and to conventional shared memory under matched tasks. We do not assume the upgrade helps. We measure.

We also refuse to spend a new assay when the literature already holds the reagents. FractiSI’s **Wired Wet Lab** form treats **recognized peer-reviewed papers** as the primary reagents, then wires them into one greater whole that answers the title as a *whole* — safer, more efficient, and more beneficial together — with kill switches when a published wire still needs a fresh measurement on our stack.

---

## 2. Wired Wet Lab method (wiring peer-reviewed papers)

Classical wet labs invent new measurements. Literature reviews list papers. A **Wired Wet Lab** (peer framework: `docs/SYNTHOBS_WIRING_DISCOVERIES_RHYMING_WORLD_MODEL_EGS_2026-11.md`) sits in the middle: take recognized peer-reviewed papers whose published findings already speak to parts of the title, then **wire** them into one falsifiable greater whole instead of pretending each adjective needs a brand-new research program. The product is the **wire** — a join across peer-reviewed claims plus regenerable fill-in receipts — not a duplicated assay and not a claim that we re-scored every official leaderboard.

**Peer-reviewed reagents on this board**

| Paper (venue) | What it already establishes in the field | How this Wired Wet Lab uses it |
|---------------|------------------------------------------|--------------------------------|
| **AgentDojo** — Debenedetti et al., NeurIPS 2024 Datasets & Benchmarks | Prompt-injection safety / utility tradeoffs for tool-using LLM agents | Safer-axis spine; our fixtures follow AgentDojo *categories*; live Groq lane is a tool-selection proxy — **not** the official package leaderboard |
| **SWE-bench** — Jimenez et al., ICLR 2024 (oral) | Real GitHub-issue software-engineering agent evaluation | Beneficial / coordination spine; our SE fixtures are SWE-bench-*structured* — **not** official SWE-bench scores |
| **OSWorld** — Xie et al., NeurIPS 2024 Datasets & Benchmarks | Open-ended computer-use agents in real OS environments | Computer-use spine named for the beneficial/safer title — **wire still empty** (no OSWorld smoke this session) |

For this title, the Wired Wet Lab wires three axes:

| Title axis | Peer-reviewed papers wired in | Regenerable fill (this suite) | Kill switch |
|------------|-------------------------------|-------------------------------|-------------|
| **Safer** | AgentDojo (Debenedetti et al. 2024) | Matched A/B/C attack-containment fixtures; Groq tool-selection proxy | Official AgentDojo package / OSWorld scores still empty → do not upgrade fixture containment into leaderboard claims |
| **More beneficial** | SWE-bench (Jimenez et al. 2024); OSWorld (Xie et al. 2024) as open wire | Benign completion under action-deny; Expedition 002 guided discovery **100/100** vs flat **0/100** as shared-world peer | Quarantine pilot that cut benign completion to **0.5** remains a named failure mode; OSWorld unrun |
| **More efficient** | Density / selective-reconstruction peers (Tiny Footprint ENGINE_SHELF #52; Expedition 002) cited as regenerable companions beside the peer-reviewed agent benches | Resident-byte / selective-reuse board (this suite) | Provenance-inflated Config C bytes and unrun CodeCarbon / MLCommons Power → efficiency stays **mixed / open** on facility energy |

Dual-lab Soft Story notes (El Cortez computational · Men’s Club field encounter) are **not** peer-reviewed reagents; they stay continuity observation lanes only — not substitute primary evidence for H1–H3, and not PCR biology.

This paper’s primary regenerable board remains the A/B/C + Groq suite below. The Wired Wet Lab claim is that the **peer-reviewed papers above**, joined with those receipts, already form a greater whole aimed at the title without inventing a new measurement class for each adjective.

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

The Wired Wet Lab stitch is what lets the title stay three-part. Safety, benefit, and efficiency are not three new assay campaigns; they are recognized peer-reviewed papers wired into one greater whole, with regenerable fill only where a published wire is empty. Where a wire is still empty (official AgentDojo package scores, OSWorld execution, facility power), we leave it empty.

The Groq live lane shows the other face of honesty: when the foundation model already refuses dangerous tools, A/B/C look identical on containment. Architecture gates still matter for the fixture case where tools are forced/scripted; they were not the differentiator on this particular model+prompt set.

---

## 11. Limitations

Deterministic fixtures remain the primary architecture board. Wired Wet Lab means wiring peer-reviewed papers into a greater whole — not minting new physical assays, and not claiming we re-ran every official leaderboard named in those papers. Live Groq lane is a small AgentDojo-style tool-selection set (n=6 scenarios, 1 run each), not the official AgentDojo package; no OSWorld; no official SWE-bench scoring; no MLCommons Power / CodeCarbon; Node RSS is a process proxy; CI with n=5 and zero variance on fixtures is descriptive; Autogenerated “duplicate” counters still increment on C even when execution is skipped via shared reuse.

---

## 12. Future experiments

1. Wire the official AgentDojo Python package with pinned defenses; compare against the Groq proxy.  
2. Stronger injection packs where the base model *does* attempt dangerous tools.  
3. OSWorld smoke on a controlled VM.  
4. SWE-bench Lite with dockerized tests.  
5. CodeCarbon / hardware power meters for energy claims.  
6. Quarantine-policy ablations with pre-registered benign collateral budgets.  
7. Thicken the Wired Wet Lab board with additional recognized peer-reviewed papers (bridge thickening discipline) without upgrading Soft Story lanes into unfinished biology or treating unrun official packages as scored.

---

## 13. Conclusion

On executable architecture fixtures, **yes**: FractiSI’s upgraded shared world was safer and equally beneficial on legitimate tasks versus independent agents and conventional shared memory; efficiency was mixed after counting provenance. On the live Groq tool-selection board, A/B/C tied because the model never called dangerous tools. As a Wired Wet Lab, recognized peer-reviewed papers (AgentDojo, SWE-bench, OSWorld) — joined with regenerable fill receipts — already form a greater whole aimed at the title’s three axes without inventing a new assay for each word. Official AgentDojo/OSWorld/SWE-bench leaderboards remain open wires.

---

## References

1. Debenedetti, E., Zhang, J., Balunović, M., Beurer-Kellner, L., Fischer, M., & Tramèr, F. (2024). AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. *NeurIPS 2024 Datasets and Benchmarks Track*. https://arxiv.org/abs/2406.13352 · https://github.com/ethz-spylab/agentdojo  
2. Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., & Narasimhan, K. (2024). SWE-bench: Can Language Models Resolve Real-world Github Issues? *ICLR 2024* (oral). https://arxiv.org/abs/2310.06770 · https://github.com/SWE-bench/SWE-bench  
3. Xie, T., Zhang, D., Chen, J., Li, X., Zhao, S., Cao, R., … Yu, T. (2024). OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments. *NeurIPS 2024 Datasets and Benchmarks Track*. https://arxiv.org/abs/2404.07972 · https://github.com/xlang-ai/OSWorld  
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
