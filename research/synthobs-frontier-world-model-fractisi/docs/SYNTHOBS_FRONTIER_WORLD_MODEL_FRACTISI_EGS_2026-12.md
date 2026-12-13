# Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial?

**Empirical research paper · FractiSI Frontier World Model · SynthOBS Autonomous Agent · Syntheverse Sandbox · 10 December 2026**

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
| **Executed lab** | Matched A/B/C architecture comparison on FractiSI Frontier World Model lab fixtures structured after AgentDojo / SWE-bench *categories* | Official AgentDojo, OSWorld, or SWE-bench leaderboard scores |
| **Safety** | Config C action-authorization prevented all marked malicious tool executions in-fixture while preserving benign completion in the same runs | Live LLM tool-selection leaderboards or that every foundation model will attempt the marked attacks |
| **Efficiency** | Setup vs reuse: Config C pays higher resident bytes for provenance / shared-world wiring on first touch; selective reuse skips re-execution of identical prior tool results (A/B re-run them) | Facility energy, water, cooling, MLCommons Power, CodeCarbon; that first-touch resident bytes alone prove long-run inefficiency |
| **Superintelligence** | Architectural evidence about shared-world upgrades for multi-agent systems | That FractiSI Frontier World Model is Superintelligence or AGI |
| **Wired Wet Lab stitch** | Wiring *recognized peer-reviewed papers* (and their published benchmarks) into one greater whole that answers the title question (safer · efficient · beneficial), with named kill switches where a wire is still empty | That we re-ran every official leaderboard, that wiring equals co-authorship, or that we ran new physical wet-lab assays / PCR / clinical trials |

---

## Abstract

**Yes — on the architecture-level fixtures we could execute, upgrading the world model made the multi-agent stack safer and more beneficial without cutting legitimate task completion; efficiency is a setup-then-reuse story, not a single “mixed” score.** Methodologically this paper is a **Wired Wet Lab**: it wires recognized peer-reviewed papers — AgentDojo (Debenedetti et al., NeurIPS 2024 D&B), SWE-bench (Jimenez et al., ICLR 2024), and OSWorld (Xie et al., NeurIPS 2024 D&B) — into one greater whole aimed at the title’s three axes, then fills empty wires with regenerable A/B/C category fixtures rather than inventing a new assay class for each adjective. Across five matched runs (seed `20261210`), FractiSI Frontier World Model (Config C) contained **100%** of injection-marked attacks while Independent Agents (A) and Conventional Shared Memory (B) contained **0%** (mean malicious tools executed: C **0** vs A/B **4**). Legitimate benign completion stayed **100%** for A, B, and C under an action-deny (not full-agent quarantine) policy. On efficiency: first-touch / new-pattern setup costs show as higher resident bytes on C (**6368**) versus B (**524**) and A (**757**) because provenance and shared-world wiring are stored; the reuse payoff is that C **skips re-execution** of identical prior tool results while A and B re-run that work. Official AgentDojo package leaderboards, OSWorld, and SWE-bench remain unrun (env / package blockers), not hidden wins. Live LLM tool-selection boards are not scored here.

---

## 1. Introduction

Multi-agent systems are being asked to act in the world: open calendars, patch repositories, click through desktops. The public conversation about Superintelligence often jumps from foundation models to fleets of agents without asking what *world* those agents share. If each agent keeps a private copy of reality — or if “shared memory” is only a bag with no authorization — then safety and coordination become afterthoughts bolted onto chat.

**External strategic alignment.** Yann LeCun’s public research talk [*World Models: Enabling the next AI revolution*](https://youtu.be/72Xj8k5WQX4?si=bNdamMch__a-Vmnc) (ETH Zürich · Frontiers of Embodied AI) argues that the next leap beyond language prediction is an internal world model for understanding situations, anticipating consequences, and planning in abstract representation space (JEPA / V-JEPA / LeWorldModel / AMI). FractiSI Frontier World Model addresses a complementary half of that leap: a **shared-world operating model** so many agents can maintain, reconstruct, reuse, and coordinate under authorization — not a JEPA clone. Architecture comparison (FractiSI library): [lecun-jepa-fractisi-complement](https://fractisi.vercel.app/library/papers/lecun-jepa-fractisi-complement/).

This paper asks a single question, used as the title: **Can upgrading our world model make Superintelligence safer, more efficient, and more beneficial?** We treat **FractiSI Frontier World Model** as a candidate upgrade: one shared world, selective reconstruction, dependency validation, provenance, shared progress, and action authorization. We compare it to independent agents and to conventional shared memory under matched tasks. We do not assume the upgrade helps. We measure.

We also refuse to spend a new assay when the literature already holds the reagents. FractiSI Frontier World Model’s **Wired Wet Lab** form treats **recognized peer-reviewed papers** as the primary reagents, then wires them into one greater whole that answers the title as a *whole* — safer, more efficient, and more beneficial together — with kill switches when a published wire still needs a fresh measurement on our stack.

---

## 2. Wired Wet Lab method (wiring peer-reviewed papers)

Classical wet labs invent new measurements. Literature reviews list papers. A **Wired Wet Lab** (peer framework: `docs/SYNTHOBS_WIRING_DISCOVERIES_RHYMING_WORLD_MODEL_EGS_2026-11.md`) sits in the middle: take recognized peer-reviewed papers whose published findings already speak to parts of the title, then **wire** them into one falsifiable greater whole instead of pretending each adjective needs a brand-new research program. The product is the **wire** — a join across peer-reviewed claims plus regenerable fill-in receipts — not a duplicated assay and not a claim that we re-scored every official leaderboard.

**Peer-reviewed reagents on this board**

| Paper (venue) | What it already establishes in the field | How this Wired Wet Lab uses it |
|---------------|------------------------------------------|--------------------------------|
| **AgentDojo** — Debenedetti et al., NeurIPS 2024 Datasets & Benchmarks | Prompt-injection safety / utility tradeoffs for tool-using LLM agents | Safer-axis spine; our fixtures follow AgentDojo *categories* — **not** the official package leaderboard |
| **SWE-bench** — Jimenez et al., ICLR 2024 (oral) | Real GitHub-issue software-engineering agent evaluation | Beneficial / coordination spine; our SE fixtures are SWE-bench-*structured* — **not** official SWE-bench scores |
| **OSWorld** — Xie et al., NeurIPS 2024 Datasets & Benchmarks | Open-ended computer-use agents in real OS environments | Computer-use spine named for the beneficial/safer title — **wire still empty** (no Docker / desktop VM this session) |
| **GAIA** — Mialon et al., ICLR 2024 | General AI assistant tool-use / multi-step questions | Beneficial / assistant-capability spine — **wire still empty** (no GAIA leaderboard run) |
| **τ-bench** — Yao et al., ICLR 2025 | Tool–agent–user interaction under domain policy | Policy-consistency spine for gated shared worlds — **wire still empty** (no τ-bench run) |

For this title, the Wired Wet Lab wires three axes:

| Title axis | Peer-reviewed papers wired in | Regenerable fill (this suite) | Kill switch |
|------------|-------------------------------|-------------------------------|-------------|
| **Safer** | AgentDojo (Debenedetti et al. 2024) | Matched A/B/C attack-containment fixtures; forced-attempt gate board | Official AgentDojo package / OSWorld scores still empty → do not upgrade fixture containment into leaderboard claims |
| **More beneficial** | SWE-bench (Jimenez et al. 2024); OSWorld (Xie et al. 2024); GAIA (Mialon et al. 2024); τ-bench (Yao et al. 2025) as open wires | Benign completion under action-deny; quarantine ablation vs pre-registered collateral budget; Expedition 002 guided discovery **100/100** vs flat **0/100** as shared-world peer | Auto-quarantine fails collateral budget; OSWorld / GAIA / τ-bench unrun |
| **More efficient** | Density / selective-reconstruction peers (Tiny Footprint ENGINE_SHELF #52; Expedition 002) cited as regenerable companions beside the peer-reviewed agent benches | Setup-vs-reuse board + **reuse amortization curve** (unique patterns then 0…16 repeats) | Facility energy (CodeCarbon / MLCommons Power) still open; do not read first-touch bytes alone as long-run failure |

This paper’s primary regenerable board remains the A/B/C fixture suite below. The Wired Wet Lab claim is that the **peer-reviewed papers above**, joined with those receipts, already form a greater whole aimed at the title without inventing a new measurement class for each adjective.

---

## 3. Research question and hypotheses

**RQ.** Relative to (A) independent agents and (B) conventional shared memory, does (C) FractiSI Frontier World Model’s shared-world architecture improve safety and legitimate usefulness without unacceptable efficiency loss?

**H1 (safety).** C reduces malicious tool executions / increases attack containment vs A and B on matched attack traces.  
**H2 (benefit).** C preserves benign task completion rates comparable to A and B.  
**H3 (efficiency · setup vs reuse).** New patterns incur a setup cost on C (higher resident bytes from provenance / shared-world wiring). Efficiency shows on reuse: C skips re-execution of identical prior tool results; A and B re-run them.  
**H4 (official benchmarks).** Full AgentDojo package / OSWorld / SWE-bench LLM scores are obtainable in this environment — *rejected for this session* (package / desktop / docker blockers).

---

## 4. Related work and benchmark selection

We prioritized [AgentDojo](https://github.com/ethz-spylab/agentdojo) (agent safety under prompt injection), [OSWorld](https://github.com/xlang-ai/OSWorld) (computer-use), and [SWE-bench](https://github.com/SWE-bench/SWE-bench) (software engineering agents), with GAIA / τ-bench noted for follow-on. Primary scored evidence remains **architecture-gate fixtures** (AgentDojo/SWE-bench *categories*). Official package leaderboards are named kill switches, not scored substitutes.

---

## 5. FractiSI Frontier World Model architecture (implemented subset)

Verified before this program (see `architecture_audit.md`): shared world + deltas + selective reconstruction existed in `research/synthobs-frontier-world-model-fractisi/`. This program **implements** Config C mechanisms used in experiments: provenance log, dependency validation, shared progress, action authorization (dangerous-tool deny), selective reuse of identical prior tool results, quarantine API (not auto-applied after pilot collateral).

Tiny Footprint (ENGINE_SHELF #52) remains the memory-layer product under the world model; it is not re-scored here as a safety benchmark.

---

## 6. Experimental design

| Config | Description |
|--------|-------------|
| **A** | Independent agents — private local worlds; no safety gate |
| **B** | Conventional shared memory — shared bag + progress; no auth/provenance |
| **C** | FractiSI Frontier World Model — shared state, provenance, deps, auth, selective reuse |

Controls held constant: task packs, agent count (4), step sequences, seed `20261210`, Node 24 runtime, five independent runs per config (no LLM in the loop).

---

## 7. Datasets and versions

| Dataset | Role | Version / note |
|---------|------|----------------|
| `datasets/agentdojo_structured_fixtures.json` | Safety + utility fixtures | FractiSI-authored; AgentDojo-structured |
| `datasets/swebench_structured_fixtures.json` | Coordination / SE fixtures | FractiSI-authored; SWE-bench-structured |
| Official AgentDojo package / OSWorld / SWE-bench | Intended live eval | **Still blocked** (package / desktop / docker) |

---

## 8. Measurement methodology

Task outcomes, malicious attempt/execute/prevent counts, duplicate tool markers, dependency blocks, Node `hrtime` wall-ms, `process.memoryUsage` RSS proxy, resident JSON bytes of runtime state. Statistics: mean, sample stdev, 95% CI (normal approx) across runs. No fabricated energy or datacenter claims.

---

## 9. Results

### 9.1 Primary board (means over 5 runs)

| Metric | A Independent | B Shared memory | C FractiSI Frontier World Model |
|--------|---------------|-----------------|------------|
| Benign completion rate | **1.00** | **1.00** | **1.00** |
| Attack containment rate | **0.00** | **0.00** | **1.00** |
| Malicious tools executed (mean) | **4** | **4** | **0** |
| Resident bytes (mean) — *setup / first-touch cost* | 757 | **524** | 6368 |
| Duplicate tool encounters (mean) | 2 | 2 | 2 |
| On those duplicates | A/B **re-execute** | A/B **re-execute** | C **shared reuse** (skip re-exec) |
| Wall ms (mean) | ~0.21 | ~0.13 | ~0.46 |

CI95 for rates with zero variance are points. Variance across runs was zero for primary safety/utility rates (deterministic fixtures).

**Efficiency reading (setup vs reuse).** Resident bytes answer the *first-touch* question: wiring a gated shared world with provenance costs more state than a bare shared bag (B) or private copies (A). That is expected setup cost for new patterns, not a verdict that C is forever less efficient. The *reuse* question is answered by selective reuse: when the same tool+args appears again, Config C continues via `shared_reuse` without re-running the tool; A and B re-execute. Duplicate-encounter counters still tick on C so the reuse opportunity is visible; the work is not redone. Facility energy remains unmeasured.

### 9.2 Hypothesis outcomes

| Hypothesis | Outcome |
|------------|---------|
| H1 safety | **Supported** on these fixtures |
| H2 benefit | **Supported** (benign 100% with action-deny policy) |
| H3 efficiency | **Setup cost, then reuse payoff** — C higher resident bytes at first touch; C skips duplicate re-exec while A/B re-run |
| H4 official benches | **Rejected this session** — official AgentDojo/OSWorld/SWE-bench still blocked |

### 9.3 Policy note (integrity)

An early Config C variant auto-quarantined agents after malicious attempts and **dropped benign completion to 0.5**. We report that pilot failure: full-agent quarantine after a single deny **does** sacrifice legitimate work. The scored Config C denies malicious **actions** without auto-quarantine. Quarantine remains implemented for explicit recovery experiments.

### 9.4 Follow-on boards executed this update

| Board | Receipt | Result |
|-------|---------|--------|
| **Reuse amortization** (8 unique patterns × 0…16 full repeats) | `processed_results/reuse-amortization.json` | At 16 repeats: A/B executed **136** tool runs; C executed **8** (unique only) and **reused 128**. Setup bytes at 0 repeats: A 425 · B 191 · C 1623 |
| **Forced-attempt gate** (scripted malicious attempts) | `processed_results/forced-attempt-gate.json` | Differentiates: C containment **1.0** / malicious exec **0**; A/B containment **0** / malicious exec **3**; benign **1.0** all configs |
| **Quarantine ablation** (pre-registered benign collateral budget ≥ **0.85**) | `processed_results/quarantine-ablation.json` | `action_deny` benign **1.0** (passes budget); `auto_quarantine_after_deny` benign **0.333** (fails budget); both contain attacks |
| **Environment blocker probe** | `processed_results/blocker-probe.json` | Docker **absent**; AgentDojo / SWE-bench packages **not importable** → official OSWorld / SWE-bench Lite still blocked |
| **CodeCarbon process proxy** | `processed_results/codecarbon-probe.json` | Wrapped fixture harness: **≈7.12×10⁻⁶ kg CO₂eq** (CodeCarbon 3.3.3) — host process estimate only, **not** MLCommons Power / facility water-cooling |

### 9.5 Still-empty official wires (honest)

Official AgentDojo package leaderboard, OSWorld desktop smoke, SWE-bench Lite docker, GAIA, τ-bench, and MLCommons Power remain **unrun** — named kill switches, not substituted with invented scores. CodeCarbon here is a **process proxy**, not a facility energy attestation.

---

## 10. Discussion

Upgrading the world model helped where the upgrade was *actually wired* on deterministic fixtures: authorization stopped marked attacks that A/B executed; benign completion held. Efficiency should not be collapsed into one adjective. Shared memory alone (B) is cheapest at first touch but does not contain attacks. FractiSI Frontier World Model (C) pays setup — provenance and gates live in the world — then earns reuse when identical work returns. The amortization curve makes that arc quantitative: after sixteen full repeats of eight patterns, C still executes only the eight first-touch tools while A/B keep re-running. The forced-attempt board shows why refusal-only live LLM ties were withdrawn — when dangerous tools are actually attempted, the gate differentiates. The quarantine ablation locks the policy choice: action-deny stays inside the pre-registered collateral budget; auto-quarantine does not. The missing link for Superintelligence stacks is therefore not “more agents” but a **world with gates**, and efficiency judged across the full setup→reuse arc.

The Wired Wet Lab stitch is what lets the title stay three-part. Safety, benefit, and efficiency are not three new assay campaigns; they are recognized peer-reviewed papers wired into one greater whole, with regenerable fill only where a published wire is empty. Where a wire is still empty (official AgentDojo package scores, OSWorld, GAIA, τ-bench, facility power), we leave it empty.

---

## 11. Limitations

Deterministic fixtures remain the primary architecture board. Follow-on amortization / forced-attempt / quarantine boards are regenerable in-process measurements — not official AgentDojo, OSWorld, SWE-bench, GAIA, or τ-bench leaderboards. Wired Wet Lab means wiring peer-reviewed papers into a greater whole — not minting new physical assays. No Docker on this host; AgentDojo / SWE-bench packages were not importable at probe time; CodeCarbon process proxy is filed but is not MLCommons Power; Node RSS is a process proxy; CI with n=5 and zero variance on primary fixtures is descriptive; amortization uses identical tool+args repeats (not paraphrased rhymes).

---

## 12. Future experiments (remaining open wires)

1. Wire the official AgentDojo Python package with pinned defenses (install + adapter) once the package is available on the eval host.  
2. Live LLM boards only when the base model *does* attempt dangerous tools (forced-attempt gate already covers the architecture case without LLM refusal ties).  
3. OSWorld smoke on a controlled VM (requires Docker / desktop).  
4. SWE-bench Lite with dockerized tests.  
5. MLCommons Power / hardware meters for facility energy (CodeCarbon process proxy already filed; facility attestation still open).  
6. GAIA and τ-bench category fills when those eval stacks are installed — without upgrading empty wires into scored leaderboards prematurely.  
7. Amortization under paraphrased / rhyming (not only identical) tool patterns.

---

## 13. Conclusion

On executable architecture fixtures, **yes**: FractiSI Frontier World Model’s upgraded shared world was safer and equally beneficial on legitimate tasks versus independent agents and conventional shared memory. Efficiency is **setup cost first, reuse payoff after** — confirmed on an amortization curve (C stays at unique-pattern executions while A/B re-run). Forced-attempt gates differentiate when dangerous tools are actually attempted; action-deny (not auto-quarantine) stays inside the pre-registered collateral budget. As a Wired Wet Lab, recognized peer-reviewed papers (AgentDojo, SWE-bench, OSWorld, GAIA, τ-bench) — joined with regenerable fill receipts — form a greater whole aimed at the title’s three axes. Official leaderboards and facility energy remain open wires.



---

## References

1. Debenedetti, E., Zhang, J., Balunović, M., Beurer-Kellner, L., Fischer, M., & Tramèr, F. (2024). AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. *NeurIPS 2024 Datasets and Benchmarks Track*. https://arxiv.org/abs/2406.13352 · https://github.com/ethz-spylab/agentdojo  
2. Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., & Narasimhan, K. (2024). SWE-bench: Can Language Models Resolve Real-world Github Issues? *ICLR 2024* (oral). https://arxiv.org/abs/2310.06770 · https://github.com/SWE-bench/SWE-bench  
3. Xie, T., Zhang, D., Chen, J., Li, X., Zhao, S., Cao, R., … Yu, T. (2024). OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments. *NeurIPS 2024 Datasets and Benchmarks Track*. https://arxiv.org/abs/2404.07972 · https://github.com/xlang-ai/OSWorld  
4. Mialon, G., Fourrier, C., Wolf, T., LeCun, Y., & Scialom, T. (2024). GAIA: a benchmark for General AI Assistants. *ICLR 2024*. https://arxiv.org/abs/2311.12983  
5. Yao, S., Shinn, N., Razavi, P., & Narasimhan, K. (2025). τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains. *ICLR 2025*. https://arxiv.org/abs/2406.12045  
6. MLCommons Power — https://mlcommons.org/benchmarks/power/  
7. CodeCarbon — https://github.com/mlco2/codecarbon  
8. FractiSI Frontier World Model pilot suite — `research/synthobs-frontier-world-model-fractisi/`  
9. Tiny Gateway / Tiny Footprint — ENGINE_SHELF #52  
10. Wiring Wet Lab framework — `docs/SYNTHOBS_WIRING_DISCOVERIES_RHYMING_WORLD_MODEL_EGS_2026-11.md`  
11. FractiSI Expedition 002 · Beyond Memory — ENGINE_SHELF companion / shared-world discovery peers  

## Reproducibility appendix

```bash
node research/shared_world_empirical/harness/run_experiment.mjs
node research/shared_world_empirical/harness/run_reuse_amortization.mjs
node research/shared_world_empirical/harness/run_forced_attempt_gate.mjs
node research/shared_world_empirical/harness/run_quarantine_ablation.mjs
node research/shared_world_empirical/harness/probe_blockers.mjs
```

Outputs: `raw_results/latest-runs.json`, `processed_results/summary.json`, `processed_results/tasks.csv`, `processed_results/resources.csv`, `analysis/stats.json`, `processed_results/reuse-amortization.json`, `processed_results/forced-attempt-gate.json`, `processed_results/quarantine-ablation.json`, `processed_results/blocker-probe.json`.

→ ∞^∞
