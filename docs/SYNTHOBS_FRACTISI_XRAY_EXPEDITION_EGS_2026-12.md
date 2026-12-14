# Can We See How AI Models Work? · The FractiSI X-Ray Expedition

**Short answer: Not yet as a finished instrument — this expedition preregisters how FractiSI Frontier World Model Gateway will be tested as an X-ray for model internals against strong interpretability baselines.** Application companion · **not ENGINE_SHELF** · **no standalone repo**.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-XRAY-EXPEDITION-2026-12-13` |
| **Registry ID** | `synthobs-fractisi-xray-expedition-2026-12` |
| **Suite** | none (paper + ship-blog only) |
| **ENGINE_SHELF** | **none** (do not pin) |
| **Trigger** | Dario Amodei · [*60 Minutes*](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k) · 2026-12-13 — “We don’t know how they work” |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Trigger | Public Amodei / CBS framing: models learn in a self-organizing way; internals are not fully understood ([YouTube · 60 Minutes](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k); [CBS takeaways](https://www.cbsnews.com/news/9-takeaways-anthropic-ceo-dario-amodeis-60-minutes-interview/); [BBC](https://www.bbc.com/news/articles/cr0qjxl5dkwdo)) | That Anthropic endorsed FractiSI or partnered on this expedition |
| Architecture | FractiSI Gateway already organizes shared-world state, reuse, provenance, nested agents, and selective reconstruction in shipped labs | That the Gateway has already recovered every circuit / feature of frontier models |
| Expedition status | Preregistered experimental program + recommended first demo (GPT-2 Small induction heads) | That induction-head recovery, grokking, or hallucination X-ray results are already measured in this document |
| Ontology | Nested world organization (parent/child worlds, agent lineage, recombination, polarity journeys) is a **testable world-model domain** | That story-level structure is automatically a neural mechanism |
| Comparison | Must beat or inform TransformerLens / NNsight / SAE Lens / activation-patching baselines on held-out tasks | That a richer visualization equals a scientific result |
| Shelf | Application companion · paper + blog only | ENGINE_SHELF pin · standalone GitHub kit required for this filing |

## Abstract

On 13 December 2026, Anthropic CEO Dario Amodei told [*60 Minutes*](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k) that modern AI systems are grown more than designed: data is thrown in, models self-organize, and **we do not fully know how they work**. That gap drives safety worry, debugging cost, and prediction failure under unfamiliar conditions.

The FractiSI X-Ray Expedition asks a falsifiable follow-on: **Can the FractiSI Frontier World Model Gateway organize instrumented model internals into a shared, reconstructable world representation that recovers known mechanisms, explains hard observations, and predicts interventions better than strong existing interpretability methods?**

This paper is the expedition charter. It defines what the X-ray is designed to reveal, the experiments that earn credibility, the measurement standard, what we may claim today, and the first working demonstration. It does **not** treat architectural ambition as recovered circuitry.

## 1. The proposition

Amodei’s statement names a consequential gap: extraordinary capabilities, partially understood internal organization.

FractiSI enters with a different proposition: **make internal organization visible by giving computational activity a shared, structured, reconstructable world model.**

The Frontier World Model Gateway is intended as an **X-ray instrument for intelligence**: ingest observations from inside a model, organize them into a coherent world representation, expose relationships and recurring structures, and let investigators test how those structures contribute to behavior.

Ambition is not only explaining single outputs. It is exposing the organization underneath: features, relationships, pathways, nested contexts, transformations, and recurring patterns. A story-level structure is **not** automatically a neural mechanism — mapping the two requires evidence.

## 2. What the X-ray is designed to reveal

The Gateway supplies a common organizing environment for observations that are otherwise hard to connect. It does **not** replace the instrumentation that collects weights, activations, and intervention traces.

| X-ray view | What becomes visible |
|------------|----------------------|
| Computational anatomy | Layers, heads, neurons, activations, features, pathways |
| Feature organization | How information is represented and distributed |
| Relational organization | How components cooperate and depend on one another |
| Fractal organization | Patterns recurring across computational scales |
| Holographic organization | Larger structures reconstructed from partial observations |
| Rhyming organization | Shared relationships across tasks and models |
| Recombinant organization | How existing structures combine into new capabilities |
| Nested world context | Parent/child worlds, agents, missions, events, environments |
| Agent lineage | Origin, spawning, continuity, transformation, rediscovery |
| Polarity dynamics | Goals, opposing forces, choices, consequences, transitions |
| Causal organization | Which internal components contribute to an outcome |
| Temporal organization | How structures change across training and inference |

Investigators should move from output → computational evidence → relationships → larger context → nested parent world and lineage — an integrated interrogable representation, not a pile of charts.

## 3. Nested world organization (testable domain)

A foundational expedition domain is the Fractal Holographic Goldilocks Recombinant Superintelligence organizing context and its nested worlds, agents, missions, and transformations (including polarity journeys). The X-ray must **preserve** that organization rather than flatten it into a generic knowledge graph.

We investigate parent constraints on nested worlds, agent spawn lineage, provenance across recombination, and whether local changes affect parent context. **Critical distinction:** demonstrating computational continuity of lineage is not a metaphysical identity claim; symbolic nests are not assumed identical to circuits until measured.

## 4. Experiments (preregistered)

All arms share models, observations, tasks, and compute budgets where possible. Baselines: conventional interpretability (TransformerLens, NNsight, SAE Lens, Neuronpedia, activation patching), flat observation store, FractiSI without nested-world ontology, FractiSI with nests, full FractiSI stack.

| Experiment | Question | Success (preregistered) |
|------------|----------|-------------------------|
| Known mechanisms | Recover induction heads in small open-weight Transformers | Recover components, relationships, pathway; predict intervention effects |
| Superposition | Distributed features across neurons / directions | Improve feature recovery vs baselines |
| Grokking | Structural change from memorization → generalization | Reproducible structural markers; predict held-out generalization |
| Emergent capabilities | New mechanism vs recombination vs threshold vs eval artifact | Testable explanations of appear / disappear / transfer |
| Hallucinations | Coherence vs grounding | Better unsupported-claim detection without equating coherence with truth |
| Cross-model rhymes | Shared organization across architectures | Repeatable correspondences with predictive value |
| Nested-world reconstruction | Recover parent/nest structure from partial evidence | Precision/recall on held-out structure; known vs inferred labeled |
| Agent lineage | Follow spawned agents across environments | Recover lineage/state continuity within experiment bounds |
| Cross-nest rhymes | Same organization, different nests | High precision/recall; low false equivalence |
| Recombination | Valid new structures with provenance | Transfer to held-out envs with traceable sources |
| Polarity / coherence | Track journeys without forcing a template | Accurate transitions, including non-expected paths |

## 5. Measurement standard

Every finding carries an evidence status: **Measured · Derived · Reconstructed · Inferred · Hypothesis · Generated**.

Metrics include mechanism recovery accuracy, feature/relationship recovery, causal prediction and intervention accuracy, reconstruction fidelity, nested-world precision/recall, parent-context retention, lineage reconstruction, rhyme precision/recall, recombinant transfer, grounding/contradiction/provenance accuracy, cross-model generalization, compute cost, and investigator interpretability.

Protocol habits: held-out tasks, multiple seeds, preregistered hypotheses, blinded assessment, independent replication. **A compelling visualization is not a scientific result. A plausible explanation is not a recovered mechanism.**

## 6. What we can claim today

FractiSI already provides an architectural direction for shared-world state, relationships, recursive structure, rhymes, and selective reconstruction, with shipped multi-agent and Frontier World Model labs as foundations.

The complete X-ray requires further integration: live or recorded model internals, reliable feature/circuit extraction, causal intervention, and **validated** mappings between computational structures and nested-world organization.

We must not confuse Gateway existence with proof that every internal mechanism is recovered. The expedition proposition is strong and testable: **show what the Gateway can recover, reconstruct, predict, and causally verify — then let evidence decide.**

## 7. First working demonstration (recommended)

Open-weight **GPT-2 Small**, known **induction-head** task:

1. Load checkpoint; record architecture and provenance.  
2. Capture attention, activations, and relevant states (established tools).  
3. Identify known induction-head behavior.  
4. Ingest observations into FractiSI Gateway.  
5. Reconstruct features, relationships, pathways.  
6. Place the task in a structured nested world (parent context, agents, events, task-state).  
7. Connect computational evidence to world representation **without** assuming symbolic ≡ neural.  
8. Intervene on identified components; **predict** outcome first.  
9. Compare prediction to actual response and internal changes.  
10. Report what the X-ray cannot yet see and what instrumentation is missing.

## 8. Defining question

**Can we use the FractiSI Frontier World Model Gateway to expose the internal organization of AI models so thoroughly that we can explain, predict, and experimentally verify how their capabilities work?**

We are not asking the industry to take our word for it. We are proposing to put the X-ray on the model, show what becomes visible, and let the evidence decide.

## Related

- FractiSI Frontier World Model · `/whitepaper/frontier-world-model-fractisi`  
- LeWM × FractiSI shared-world board · `/whitepaper/lewm-fractisi-shared-world`  
- Amodei · [The Urgency of Interpretability](https://darioamodei.com/post/the-urgency-of-interpretability) (2025) · [*60 Minutes* interview on YouTube](https://youtu.be/S3NO9K2mSmU?si=XoABH79EpAdFm--k) (2026-12-13)

→ ∞^∞
