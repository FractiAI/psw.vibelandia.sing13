# FractiSIRhyming · FRAC-TISI-LEAN-001

Lean 4 formalization of the FractiSI Infinite Octaves Rhyming Engine (initial draft).

## Toolchain

- Lean 4.14.0 (`lean-toolchain`)
- No Mathlib dependency (fast cold build)

## Build

```bash
cd lean/FractiSIRhyming
lake build
```

Expected: `Build completed successfully.` with `FractiSI.Basic` and `FractiSI` targets.

## What is proved here

Machine-checked theorems include:

- `decompose_compound` / `compound_preserves_direct_constituents`
- `primitive_has_no_constituents`
- `resolution_levels_ordered`
- `incompatible_composition_rejected` / `unresolved_composition_rejected`
- `compatible_composition_constructed`
- `decompose_recovers_constituents` / `compound_root_id` / `compatible_recombine_decomposes`

## Still open

Registry-wide uniqueness, record↔expression ID consistency, Gateway preservation across selective reconstruction, and stronger evidence→validation obligations.

Paper: `docs/SYNTHOBS_FRACTISI_LEAN_RHYMING_ENGINE_EGS_2026-12.md`  
Suite: `research/synthobs-fractisi-lean-rhyming/`
