import Lake
open Lake DSL

package «FractiSIRhyming» where
  leanOptions := #[
    ⟨`autoImplicit, false⟩,
    ⟨`relaxedAutoImplicit, false⟩
  ]

@[default_target]
lean_lib FractiSI where
  roots := #[`FractiSI]
