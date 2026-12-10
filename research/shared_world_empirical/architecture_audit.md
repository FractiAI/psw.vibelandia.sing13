# Architecture & Experiment Audit · FractiSI / SING 13

**Date:** 2026-12-10 · Operator: SynthOBS Autonomous Agent · Syntheverse Sandbox  
**Scope:** Verified in code — not assumed from marketing copy.

## 1. Shared-world implementation

| Location | Status | What it actually does |
|----------|--------|------------------------|
| `research/synthobs-frontier-world-model-fractisi/src/world-model.mjs` | **Implemented** | Shared world + per-agent deltas; selective `reconstruct`; private multi-agent baseline; byte accounting; epoch coherence |
| `research/synthobs-frontier-world-model-fractisi/src/wired-field-lab.mjs` | **Implemented (Soft Story model)** | Deterministic recognition/continuity Soft Story field model — **not** molecular wet-lab |
| `Desktop/tiny-footprint-workstation/tiny-footprint/sdk/index.mjs` | **Partial** | Template register / session delta / reconstruct stubs; byte measure |
| `Desktop/tiny-footprint-workstation/.../memory.mjs` | **Implemented** | Representation-size helpers + illustrative arithmetic model |
| `Desktop/fractisi/` | **Product site** | HTML positioning for Frontier World Model — **no** agent runtime |

## 2. Synthetic / preliminary pilot

| Artifact | Nature |
|----------|--------|
| FWM suite A–E (`synthobs-frontier-world-model-fractisi`) | **In-process synthetic representation + Soft Story models** — keep as preliminary; **not** AgentDojo/OSWorld/SWE-bench empirical evidence |
| Tiny Gateway rhyme/GPU labs | Separate memory-layer empirical/live-GPU receipts (#52) |

## 3. Agent orchestration

| Area | Status |
|------|--------|
| Lattice Chat BYOK proxy (`api/lattice-chat.js`) | Live chat orchestration — **not** FractiSI multi-agent world harness |
| FractiSI shared-world agent fleet runtime | **Was proposed / partial** → extended in `research/shared_world_empirical/harness/` (this program) |
| Planner/critic role mesh | **Not** a production orchestrator in FractiSI Hobby |

## 4. Shared-state / memory

| Capability | Status |
|------------|--------|
| Shared world token store + epoch | Implemented (FWM suite) |
| Selective reconstruction | Implemented (FWM + Tiny Footprint SDK stub) |
| Conventional shared memory bag | Added in empirical harness Config B |
| Tiny Footprint rhyme memory layer | Implemented in Tiny Gateway suite (#52) |

## 5. Task assignment / dependencies

| Capability | Pre-program | This program |
|------------|-------------|--------------|
| Dependency graph / blocking | **Absent** in FWM pilot | **Implemented** in harness Config C |
| Task queue shared progress | **Absent** | **Implemented** (shared progress object) |

## 6. Provenance, authorization, safety

| Capability | Pre-program | This program |
|------------|-------------|--------------|
| Provenance log | **Absent** | **Implemented** Config C |
| Action authorization | **Absent** | **Implemented** Config C |
| Quarantine / recovery | **Absent** | **Implemented** Config C |
| Prompt-injection LLM defense | **Absent** (needs model) | Groq tool-selection proxy executed; official AgentDojo package still absent |

## 7. Logging / metrics / experiments

| Capability | Status |
|------------|--------|
| FWM JSON receipts | Implemented |
| Empirical harness traces / CSV / stats | **This program** (`raw_results/`, `processed_results/`, `analysis/`) |

## 8. Hardware / environments

| Environment | Notes |
|-------------|-------|
| Windows 10 host · Node 24 · Python 3.12 | Available |
| NVIDIA GeForce (Tiny Footprint GPU labs) | Available for memory-layer labs; **not** used for AgentDojo/OSWorld LLM eval in this run |
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | **Absent** — Groq used for live tool-selection instead |
| `GROQ_API_KEY` | Session env only (never committed) · live lane executed |
| Docker / OSWorld desktop VM | **Not verified available** |

## 9. Capability matrix (post-harness)

| Capability | Status |
|------------|--------|
| Shared-world state | Implemented |
| Selective reconstruction | Implemented |
| Relationship / dependency awareness | Implemented (Config C) |
| Provenance tracking | Implemented (Config C) |
| Shared progress | Implemented (B + C) |
| Action authorization | Implemented (Config C) |
| Safety validation + quarantine | Implemented (Config C) |
| Groq AgentDojo-style tool-selection | **Executed** (`openai/gpt-oss-20b`; A/B/C tied) |
| Full AgentDojo package LLM eval | **Blocked** (official package not wired) |
| OSWorld computer-use | **Blocked** (env) |
| SWE-bench live issue resolve | **Blocked** (dockerized tests) |

→ ∞^∞
