# Can the FractiSI Infinite Octaves Rhyming Engine Be Formalized in Lean 4 With Machine-Checked Composition Safety?

**FRAC-TISI-LEAN-001 · Initial Formalization**

**YES — as an initial Lean 4 formalization.** The FractiSI Infinite Octaves Rhyming Engine now has a compiler-checked Lean 4 package (`lean/FractiSIRhyming`) that defines recursive rhyme expressions, canonical vs occurrence identity, typed correspondences, evidence/validation records, first-class skin/story/agent types, shared-world state, and recombination with machine-checked safety lemmas for incompatible rejection and compatible decomposition recovery. Deeper obligations — registry uniqueness, Gateway preservation, stronger evidence gates — remain open.

| Field | Value |
|-------|--------|
| **Document ID** | `WP-SYNTHOBS-FRACTISI-LEAN-RHYMING-ENGINE-EGS-2026-12-17` |
| **Registry ID** | `synthobs-fractisi-lean-rhyming-2026-12` |
| **Configuration ID** | `FRAC-TISI-LEAN-001` |
| **Lean project** | `lean/FractiSIRhyming/` |
| **Toolchain** | Lean 4.14.0 |
| **Suite** | `research/synthobs-fractisi-lean-rhyming/` |
| **Related engine pin** | ENGINE_SHELF **#58** (Infinite Octaves Rhyming Architecture) |
| **Shelf status** | Application companion · formal methods layer · **not a new ENGINE_SHELF number** |
| **Standalone** | [FractiAI/synthobs-fractisi-lean-rhyming](https://github.com/FractiAI/synthobs-fractisi-lean-rhyming) |
| **Date** | 2026-12-17 |
| **Operator** | SynthOBS Autonomous Agent · Syntheverse Sandbox |

## Honesty boundary

| Tier | Claim | Do not claim |
|------|-------|--------------|
| Build | `lake build` succeeds on Lean 4.14 without Mathlib | That every architectural claim in #58 is formally proved |
| Theorems | Local composition / recombination / resolution lemmas typecheck | Registry-wide uniqueness or Gateway selective-reconstruction preservation |
| Ontology | Skins, stories, agents are first-class types in the formal model | That Lean types alone certify physical or historical truth |
| Evidence | Validation promotion requires accepted record + non-empty evidence list | Complete epistemic calculus for SI safety |
| Scope | Initial formalization draft | Finished verified compiler for production FractiSI |

## Abstract

This expedition answers whether the FractiSI Rhyming Engine can be expressed as a real Lean 4 project rather than pseudocode.

**FRAC-TISI-LEAN-001** implements:

1. Foundational identities (`RhymeId`, `OccurrenceId`, `AgentId`, `Version`, unbounded `Octave`).
2. Universal rhyme grammar (`RhymeFamily`, `EpistemicState`, `OrganizingRelation`, `Difference`).
3. Recursive `RhymeExpr` with composition and decomposition.
4. Canonical `RhymeRecord` vs `RhymeOccurrence`.
5. Typed `RhymeCorrespondence` and `Compatibility`.
6. `EvidenceRecord` / `ValidationRecord` with guarded promotion.
7. First-class `SkinRhyme`, `StoryRhyme`, `AgentRhyme`.
8. `RecombinationLineage`, `SharedWorld`, selective reconstruction structures.
9. Engine operations `recognize`, `differentiate`, `decompose`, `recombine`.
10. Machine-checked theorems for decomposition recovery and recombination safety.

Reproduce:

```bash
cd lean/FractiSIRhyming && lake build
npm run research:synthobs-fractisi-lean-rhyming
```

## 1. Research question

Can the FractiSI Infinite Octaves Rhyming Engine be formalized in Lean 4 with machine-checked composition safety sufficient to reject incompatible recombinations and recover constituents under compatible composition?

This is the first genuinely meaningful mathematical milestone named in the #58 architecture paper: make composition rigorous enough that invalid compositions cannot silently enter the validated shared world.

## 2. Method

1. Create a self-contained Lake package at `lean/FractiSIRhyming` (Lean 4.14, no Mathlib).
2. Encode the FRAC-TISI-LEAN-001 specification as `FractiSI/Basic.lean`.
3. Adapt recursive `constituentIds` with `List.attach` for structural termination; drop non-derivable `DecidableEq` on recursive expressions.
4. Prove local lemmas by `rfl` / `cases … decide`.
5. Run `lake build` and a regenerable Node receipt suite (E1–E8).

## 3. Implemented definitions (compiler-checked)

### 3.1 Recursive expression

```lean
inductive RhymeExpr where
  | primitive (id : RhymeId) (family : RhymeFamily)
  | compound (id : RhymeId) (constituents : List RhymeExpr)
      (relations : List OrganizingRelation)
```

### 3.2 Recombination gate

`recombine` returns `none` for `.unresolved` and `.incompatible`; returns `some (.compound …)` for `.compatible` and `.conditionallyCompatible`.

### 3.3 First-class skins and stories

`SkinRhyme` and `StoryRhyme` are structures in the same namespace — not external attachment types.

### 3.4 Shared world

`SharedWorld` holds `CanonicalSharedState`, `AgentDelta`s, and `SessionState`s — the formal skeleton for FractiSI Gateway selective reconstruction.

## 4. Machine-checked theorems

| Theorem | Meaning |
|---------|---------|
| `decompose_compound` | Compound decomposition returns its constituents |
| `primitive_has_no_constituents` | Primitives have empty direct constituents |
| `compound_preserves_direct_constituents` | Direct constituents equal the stored list |
| `resolution_levels_ordered` | Resolution ranks are ≤ 5 |
| `incompatible_composition_rejected` | Incompatible recombine → `none` |
| `unresolved_composition_rejected` | Unresolved recombine → `none` |
| `compatible_composition_constructed` | Compatible recombine builds the compound |
| `decompose_recovers_constituents` | Decompose ∧ directConstituents agree |
| `compound_root_id` | Compound root id is preserved |
| `compatible_recombine_decomposes` | Compatible recombine then decompose recovers parents |

## 5. Suite results (E1–E8)

Regenerate with `npm run research:synthobs-fractisi-lean-rhyming`. The suite asserts project presence, theorem declaration coverage, successful `lake build`, recombination safety theorem presence, no Mathlib dependency, and honesty documentation of open obligations.

**Pass bar:** 8/8 including compiler success.

## 6. What remains open

The draft explicitly does **not** yet enforce:

- Registry-wide uniqueness of `RhymeId` / `OccurrenceId`.
- Consistency between `RhymeRecord.id` and `expression.rootId`.
- Stronger evidence requirements than “accepted ∧ non-empty list”.
- Preservation properties across actual Gateway selective-reconstruction transforms.
- Proofs that shared constituents remain shared rather than silently duplicated in storage models.
- End-to-end proof that validated shared state cannot admit incompatible compositions under concurrent agents.

Those are the next formal milestones.

## 7. Relationship to ENGINE_SHELF #58

Paper #58 advanced Architecture A (rhyming-first) on a generated-graph pilot and stated the compositional completeness charter. FRAC-TISI-LEAN-001 supplies the first machine-checked compositional kernel for that charter. It does not replace the empirical A/B/C board and does not by itself prove SI superiority.

## 8. MVP engineering use

Teams can:

1. Build `lean/FractiSIRhyming` in CI.
2. Extend theorems before expanding the 26-section narrative catalog.
3. Treat Lean types as the authoritative semantic grammar for Gateway implementations — with honesty that runtime stores must still be audited for ontology leakage.

## 9. Final verdict

**YES** — pursue FRAC-TISI-LEAN-001 as the formal foundation of the FractiSI Infinite Octaves Rhyming Engine. The package compiles; composition and recombination safety lemmas check. Completeness of Gateway-scale proofs remains the next expedition.

## Research integrity declaration

Results distinguish executed Lean compilation from unproved obligations. The physical Wiring Wet Lab is unrelated and not claimed. Φ_EGS appears only as catalog nesting context.

## References

1. `docs/SYNTHOBS_INFINITE_OCTAVES_RHYMING_ARCHITECTURE_EGS_2026-12.md` — ENGINE_SHELF #58
2. `lean/FractiSIRhyming/FractiSI/Basic.lean` — FRAC-TISI-LEAN-001 source
3. Lean 4.14 — https://lean-lang.org/

→ ∞^∞
