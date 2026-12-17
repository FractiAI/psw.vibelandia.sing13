namespace FractiSI

/-!
  FRAC-TISI-LEAN-001
  FractiSI Infinite Octaves Rhyming Engine
  Initial formal specification (Lean 4 compiler-checked draft)

  Distinguishes implemented definitions from deeper theorems still open:
  registry uniqueness, Gateway preservation, evidence strength, etc.
-/

-- =========================================================
-- 1. FOUNDATIONAL IDENTITIES
-- =========================================================

structure RhymeId where
  value : Nat
  deriving Repr, DecidableEq, BEq

structure OccurrenceId where
  value : Nat
  deriving Repr, DecidableEq, BEq

structure AgentId where
  value : Nat
  deriving Repr, DecidableEq, BEq

structure Version where
  value : Nat
  deriving Repr, DecidableEq, BEq

/-- Infinite Octaves are unbounded natural labels, not a fixed enumeration. -/
abbrev Octave := Nat

-- =========================================================
-- 2. UNIVERSAL RHYME GRAMMAR
-- =========================================================

inductive RhymeFamily where
  | identity
  | difference
  | boundary
  | relational
  | recursive
  | quantitative
  | geometric
  | structural
  | functional
  | causal
  | mechanism
  | skin
  | story
  | agent
  | evidence
  | computational
  deriving Repr, DecidableEq

inductive EpistemicState where
  | primitive
  | candidate
  | observed
  | supported
  | validated
  | conditional
  | contradicted
  | rejected
  | fictional
  | unknown
  deriving Repr, DecidableEq

inductive OrganizingRelation where
  | contains
  | connects
  | dependsOn
  | transforms
  | precedes
  | corresponds
  | constrains
  | recurs
  | manifests
  deriving Repr, DecidableEq

inductive Difference where
  | structural (description : String)
  | mechanistic (description : String)
  | contextual (description : String)
  | temporal (description : String)
  | evidentiary (description : String)
  deriving Repr, DecidableEq

-- =========================================================
-- 3. RECURSIVE RHYME EXPRESSION
-- =========================================================

inductive RhymeExpr where
  | primitive
      (id : RhymeId)
      (family : RhymeFamily)
  | compound
      (id : RhymeId)
      (constituents : List RhymeExpr)
      (relations : List OrganizingRelation)
  deriving Repr

def RhymeExpr.rootId : RhymeExpr → RhymeId
  | .primitive id _ => id
  | .compound id _ _ => id

def RhymeExpr.directConstituents : RhymeExpr → List RhymeExpr
  | .primitive _ _ => []
  | .compound _ constituents _ => constituents

/-- Collect root and nested constituent ids (structural recursion via `List.attach`). -/
def RhymeExpr.constituentIds : RhymeExpr → List RhymeId
  | .primitive id _ => [id]
  | .compound id constituents _ =>
      id :: constituents.attach.flatMap fun ⟨c, _⟩ => RhymeExpr.constituentIds c

def RhymeExpr.decompose : RhymeExpr → Option (List RhymeExpr)
  | .primitive _ _ => none
  | .compound _ constituents _ => some constituents

-- =========================================================
-- 4. COMPOSITION THEOREMS
-- =========================================================

theorem decompose_compound
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    RhymeExpr.decompose (.compound id constituents relations) = some constituents := by
  rfl

theorem primitive_has_no_constituents
    (id : RhymeId)
    (family : RhymeFamily) :
    RhymeExpr.directConstituents (.primitive id family) = [] := by
  rfl

theorem compound_preserves_direct_constituents
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    RhymeExpr.directConstituents (.compound id constituents relations) = constituents := by
  rfl

-- =========================================================
-- 5. CANONICAL RHYME RECORD
-- =========================================================

structure RhymeRecord where
  id : RhymeId
  name : String
  family : RhymeFamily
  version : Version
  expression : RhymeExpr
  invariants : List String
  differences : List Difference
  constraints : List String
  epistemicState : EpistemicState
  deriving Repr

-- =========================================================
-- 6. OCCURRENCE IDENTITY
-- =========================================================

structure RhymeOccurrence where
  id : OccurrenceId
  canonicalId : RhymeId
  octave : Octave
  domain : String
  context : String
  observedDifferences : List Difference
  provenance : List String
  deriving Repr

def sameCanonicalRhyme (a b : RhymeOccurrence) : Prop :=
  a.canonicalId = b.canonicalId

def distinctOccurrences (a b : RhymeOccurrence) : Prop :=
  a.id ≠ b.id

-- =========================================================
-- 7. TYPED CORRESPONDENCES
-- =========================================================

inductive CorrespondenceType where
  | structural
  | functional
  | causal
  | mechanisticEquivalence
  | geometric
  | temporal
  | proportional
  | symbolic
  | skin
  | story
  | compositional
  deriving Repr, DecidableEq

inductive Compatibility where
  | compatible
  | conditionallyCompatible
  | unresolved
  | incompatible
  deriving Repr, DecidableEq

structure RhymeCorrespondence where
  source : RhymeId
  target : RhymeId
  correspondenceType : CorrespondenceType
  preservedRelations : List OrganizingRelation
  unmatchedConstituents : List RhymeId
  differences : List Difference
  conditions : List String
  evidenceRefs : List String
  counterexamples : List String
  compatibility : Compatibility
  deriving Repr

/-- Structural similarity does not imply mechanistic equivalence. -/
def structuralOnly (c : RhymeCorrespondence) : Prop :=
  c.correspondenceType = .structural

def mechanisticallyEquivalent (c : RhymeCorrespondence) : Prop :=
  c.correspondenceType = .mechanisticEquivalence

-- =========================================================
-- 8. EVIDENCE AND VALIDATION
-- =========================================================

inductive EvidenceType where
  | measurement
  | observation
  | experiment
  | primarySource
  | secondarySource
  | modelGenerated
  | counterexample
  deriving Repr, DecidableEq

structure EvidenceRecord where
  id : Nat
  source : String
  evidenceType : EvidenceType
  methodology : String
  conditions : List String
  measurement : Option String
  units : Option String
  provenance : String
  limitations : List String
  supportsClaim : Bool
  deriving Repr

structure ValidationRecord where
  hypothesis : String
  method : String
  acceptanceCriteria : List String
  evidence : List EvidenceRecord
  counterexamples : List EvidenceRecord
  conditions : List String
  reproducibility : String
  accepted : Bool
  deriving Repr

def promoteWithValidation
    (record : RhymeRecord)
    (validation : ValidationRecord) : RhymeRecord :=
  if validation.accepted && !validation.evidence.isEmpty then
    { record with epistemicState := .validated }
  else
    record

-- =========================================================
-- 9. FIRST-CLASS SKIN RHYMES
-- =========================================================

inductive SkinType where
  | physical
  | biological
  | computational
  | sensory
  | symbolic
  | narrative
  deriving Repr, DecidableEq

structure SkinRhyme where
  id : RhymeId
  skinType : SkinType
  expression : RhymeExpr
  context : String
  deriving Repr

-- =========================================================
-- 10. FIRST-CLASS STORY RHYMES
-- =========================================================

inductive StoryElement where
  | agent
  | event
  | setting
  | temporal
  | causal
  | transformation
  | journey
  | historical
  | discovery
  deriving Repr, DecidableEq

structure StoryRhyme where
  id : RhymeId
  expression : RhymeExpr
  elements : List StoryElement
  historicalStatus : EpistemicState
  deriving Repr

-- =========================================================
-- 11. FIRST-CLASS AGENT RHYMES
-- =========================================================

structure AgentRhyme where
  id : AgentId
  identity : RhymeId
  capabilities : List String
  responsibilities : List String
  permissions : List String
  knowledge : List RhymeId
  objectives : List String
  deriving Repr

-- =========================================================
-- 12. RECOMBINATION LINEAGE
-- =========================================================

structure RecombinationLineage where
  child : RhymeId
  parents : List RhymeId
  parentVersions : List Version
  operation : String
  context : String
  generatingAgent : Option AgentId
  deriving Repr

def hasParent (lineage : RecombinationLineage) (parent : RhymeId) : Prop :=
  parent ∈ lineage.parents

-- =========================================================
-- 13. SHARED WORLD AND AGENT DELTAS
-- =========================================================

structure CanonicalSharedState where
  definitions : List RhymeRecord
  occurrences : List RhymeOccurrence
  evidence : List EvidenceRecord
  lineage : List RecombinationLineage
  deriving Repr

structure AgentDelta where
  agent : AgentId
  localKnowledge : List RhymeId
  localObservations : List OccurrenceId
  interpretations : List String
  deriving Repr

structure SessionState where
  agent : AgentId
  task : String
  context : List String
  deriving Repr

structure SharedWorld where
  canonical : CanonicalSharedState
  agentDeltas : List AgentDelta
  sessions : List SessionState
  deriving Repr

-- =========================================================
-- 14. SELECTIVE RECONSTRUCTION
-- =========================================================

structure ReconstructionRequest where
  requestedRhyme : RhymeId
  requiredVersion : Version
  requiredConstituents : List RhymeId
  requiredEvidence : List Nat
  requiredDifferences : List Difference
  agent : AgentId
  requestedResolution : Nat
  deriving Repr

structure ReconstructionResult where
  reconstructed : List RhymeId
  preservedEvidence : List Nat
  preservedDifferences : List Difference
  omittedInformation : List String
  complete : Bool
  deriving Repr

-- =========================================================
-- 15. ADAPTIVE RESOLUTION
-- =========================================================

inductive Resolution where
  | overview
  | primaryConstituents
  | relationalStructure
  | mechanismAndContext
  | evidenceAndLineage
  | fullDecomposition
  deriving Repr, DecidableEq

def resolutionLevel : Resolution → Nat
  | .overview => 0
  | .primaryConstituents => 1
  | .relationalStructure => 2
  | .mechanismAndContext => 3
  | .evidenceAndLineage => 4
  | .fullDecomposition => 5

theorem resolution_levels_ordered (r : Resolution) :
    resolutionLevel r ≤ 5 := by
  cases r <;> decide

-- =========================================================
-- 16. ENGINE OPERATIONS
-- =========================================================

structure EngineInput where
  expression : RhymeExpr
  context : String
  deriving Repr

structure CandidateRhyme where
  expression : RhymeExpr
  correspondence : Option RhymeCorrespondence
  state : EpistemicState
  deriving Repr

def recognize (input : EngineInput) : CandidateRhyme :=
  { expression := input.expression
    correspondence := none
    state := .candidate }

def differentiate
    (candidate : CandidateRhyme)
    (differences : List Difference) :
    CandidateRhyme × List Difference :=
  (candidate, differences)

def decompose (expression : RhymeExpr) : Option (List RhymeExpr) :=
  RhymeExpr.decompose expression

def recombine
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation)
    (compatibility : Compatibility) : Option RhymeExpr :=
  match compatibility with
  | .compatible => some (.compound id constituents relations)
  | .conditionallyCompatible => some (.compound id constituents relations)
  | .unresolved => none
  | .incompatible => none

-- =========================================================
-- 17. RECOMBINATION SAFETY THEOREMS
-- =========================================================

theorem incompatible_composition_rejected
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    recombine id constituents relations .incompatible = none := by
  rfl

theorem unresolved_composition_rejected
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    recombine id constituents relations .unresolved = none := by
  rfl

theorem compatible_composition_constructed
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    recombine id constituents relations .compatible =
      some (.compound id constituents relations) := by
  rfl

-- =========================================================
-- 18. SAMPLE RECURSIVE COMPOSITION
-- =========================================================

def boundaryRhyme : RhymeExpr :=
  .primitive ⟨1⟩ .boundary

def connectionRhyme : RhymeExpr :=
  .primitive ⟨2⟩ .relational

def recursiveRhyme : RhymeExpr :=
  .compound ⟨3⟩ [boundaryRhyme, connectionRhyme] [.contains, .connects]

def higherOrderRhyme : RhymeExpr :=
  .compound ⟨4⟩ [recursiveRhyme, boundaryRhyme] [.recurs, .contains]

/-- Direct constituents of a compound are recovered by decomposition. -/
theorem decompose_recovers_constituents
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    RhymeExpr.decompose (.compound id constituents relations) = some constituents ∧
      RhymeExpr.directConstituents (.compound id constituents relations) = constituents := by
  constructor <;> rfl

/-- Root id of a compound is the compound id (canonical identity preserved at root). -/
theorem compound_root_id
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    RhymeExpr.rootId (.compound id constituents relations) = id := by
  rfl

/-- Compatible recombination yields a compound whose decomposition recovers parents. -/
theorem compatible_recombine_decomposes
    (id : RhymeId)
    (constituents : List RhymeExpr)
    (relations : List OrganizingRelation) :
    (recombine id constituents relations .compatible).bind RhymeExpr.decompose =
      some constituents := by
  rfl

end FractiSI
