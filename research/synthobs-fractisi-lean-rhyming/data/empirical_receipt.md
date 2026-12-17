# FRAC-TISI-LEAN-001 receipt

**Verdict:** YES — initial Lean 4 formalization compiler-checks; deeper Gateway/registry proofs remain open  
**Score:** 8/8  
**Toolchain:** leanprover/lean4:v4.14.0  
**Project:** `lean/FractiSIRhyming`

| Exp | Name | Pass |
|-----|------|:----:|
| E1 | Lean toolchain project present | YES |
| E2 | FRAC-TISI-LEAN-001 Basic.lean present | YES |
| E3 | Theorem stubs declared (10/10) | YES |
| E4 | lake build succeeds (compiler-checked) | YES |
| E5 | Incompatible recombination rejected theorem present | YES |
| E6 | Compatible recombine decomposes parents theorem present | YES |
| E7 | No Mathlib dependency (lean package self-contained) | YES |
| E8 | Honesty: open obligations documented in README | YES |

Honesty: Application companion · Lean 4.14 lake build of FRAC-TISI-LEAN-001 · theorems are local composition/recombination safety — not registry uniqueness, Gateway preservation, or production SI proof · linked to ENGINE_SHELF #58 architecture paper · Φ_EGS catalog nesting only.
