/**
 * Infinite Octaves Omni-Lattice engine shelf — single source of truth.
 *
 * Product / engine brand: **Infinite Octaves**. Digits × Octaves 01–99 remain the
 * practical Story-depth map (not a second product name). Application companions
 * (PDVSA ops, macro-protein, …) stay off this shelf.
 *
 * When a new paper is pinned into the engine:
 * 1. Append an entry here (next order).
 * 2. Register the paper in whitepaper-registry.mjs (+ suite / ship-blog as usual).
 * 3. Run `npm run sync:lattice-pem` (Cursor PRA stop hook also runs this for shelf touches).
 *
 * Consumed by: Lattice Chat PEM · AGENT_SYNC · nest=`octave99` prompt pin · tests.
 */
import { WHITEPAPER_REGISTRY, whitepaperHref, WHITEPAPER_PUBLIC_SLUGS } from './whitepaper-registry.mjs';

export const LATTICE_CHAT_PEM_ID = 'lattice-chat-product-engineering-manual-2026-09';
export const LATTICE_CHAT_PEM_FILE =
  'docs/PRODUCT_ENGINEERING_MANUAL_INFINITE_OCTAVES_LATTICE_CHAT_2026-09.md';
export const AGENT_SYNC_FILE = 'AGENT_SYNC_99_OCTAVE_OMNI_LATTICE.md';

/** Ordered engine pin. `registryId: null` = meta spine (honesty / protocol). */
export const ENGINE_SHELF = Object.freeze([
  {
    order: 1,
    role: '📌 Engineering bridge / Silicon · CMOS (binary $n=1$ → protonic bands) — PINNED for linear systems',
    shortPin: 'CMOS/protonic',
    registryId: 'synthobs-cmos-protonic-99-octave-omni-lattice-2026-08',
    suite: 'research/synthobs-cmos-protonic-99-octave-omni-lattice/',
    pinned: true,
    kind: 'core',
  },
  {
    order: 2,
    role: 'Tensor engine ($9\\times 81$, eleven tiers → 99)',
    shortPin: 'tensor',
    registryId: 'synthobs-tensor-decoupling-99-octave-omni-lattice-2026-08',
    suite: 'research/synthobs-tensor-decoupling-99-octave-omni-lattice/',
    kind: 'core',
  },
  {
    order: 3,
    role: 'Master synthesis (Aug 12 catalog window)',
    shortPin: 'master synthesis',
    registryId: 'synthobs-master-synthesis-99-octave-omni-lattice-2026-08',
    suite: 'research/synthobs-master-synthesis-99-octave-omni-lattice/',
    kind: 'core',
  },
  {
    order: 4,
    role: 'Digits / octaves map',
    shortPin: 'digits master',
    registryId: 'synthobs-99-octave-digits-master-2026-08',
    suite: null,
    kind: 'core',
  },
  {
    order: 5,
    role: 'Systemic metamorphism (Part XIII)',
    shortPin: 'Metamorphic Octave Invariant (Part XIII)',
    registryId: 'synthobs-tbme-metamorphic-octaves-2026-08',
    suite: 'research/synthobs-tbme-metamorphic-octaves/',
    kind: 'core',
  },
  {
    order: 6,
    role: 'Planetary core phase-inversion (Part XIV)',
    shortPin: 'Planetary Core Phase-Inversion & Goldilocks Hologram (Part XIV · geodynamo / CMB / Δφ=π/2 catalog)',
    registryId: 'synthobs-tbme-planetary-core-goldilocks-2026-08',
    suite: 'research/synthobs-tbme-planetary-core-goldilocks/',
    kind: 'core',
  },
  {
    order: 7,
    role: 'Y chromosome holographic manifestation · Infinite Octaves Digit 4',
    shortPin: 'Y manifestation (Digit 4)',
    registryId: 'synthobs-y-chromosome-holographic-manifestation-2026-08',
    suite: 'research/synthobs-y-chromosome-holographic-manifestation/',
    kind: 'companion',
  },
  {
    order: 8,
    role: 'Human reality bridge · router / wormhole grammar',
    shortPin: 'Human reality bridge',
    registryId: 'synthobs-human-omniversal-reality-bridge-2026-08',
    suite: 'research/synthobs-human-omniversal-reality-bridge/',
    kind: 'companion',
  },
  {
    order: 9,
    role: 'Higgs Gate · awareness phase coupling (Part IX-Omni Definitive Unified)',
    shortPin: 'Higgs Gate / awareness phase coupling (Part IX-Omni Definitive Unified)',
    registryId: 'synthobs-tbme-higgs-awareness-unified-2026-09',
    suite: 'research/synthobs-tbme-higgs-awareness-unified/',
    kind: 'core',
  },
  {
    order: 10,
    role: 'Prime-parity · Infinite Octaves companion (sole-even $2$ · odd irreducible sets · $\\Phi_{\\mathrm{EGS}}$)',
    shortPin: 'Prime-parity companion (sole-even 2 · odd irreducible sets · Φ_EGS)',
    registryId: 'synthobs-infinite-octave-prime-parity-2026-09',
    suite: 'research/synthobs-infinite-octave-prime-parity/',
    kind: 'companion',
  },
  {
    order: 11,
    role: 'Moving up the stack · next AI layer companion (cool · harmonize · scale · peer vs new-layer framing)',
    shortPin:
      'Moving up the stack companion (next AI layer · cool · harmonize · scale · peer vs new-layer valuation framing)',
    registryId: 'synthobs-moving-up-the-stack-valuation-2026-09',
    suite: 'research/synthobs-moving-up-the-stack-valuation/',
    standalone: 'FractiAI/synthobs-moving-up-the-stack-valuation',
    kind: 'companion',
  },
  {
    order: 12,
    role: 'Protein folding · Infinite Octave prime-container companion (odd-prime vaults · Φ_EGS · AlphaFold paradigm contrast)',
    shortPin:
      'Protein folding · prime-container companion (odd-prime vaults · Φ_EGS · AlphaFold paradigm contrast · catalog solver)',
    registryId: 'synthobs-protein-folding-prime-container-2026-09',
    suite: 'research/synthobs-protein-folding-prime-container/',
    standalone: 'FractiAI/synthobs-protein-folding-prime-container',
    kind: 'companion',
  },
  {
    order: 13,
    role: 'Prime-indexed volumetric storage companion (binary base 2 · odd-prime vaults · Φ_EGS · RS/LDPC/LBA contrast)',
    shortPin:
      'Prime-indexed volumetric storage companion (binary base 2 · odd-prime vaults · Φ_EGS · RS/LDPC/LBA contrast · catalog encode)',
    registryId: 'synthobs-prime-indexed-volumetric-storage-2026-09',
    suite: 'research/synthobs-prime-indexed-volumetric-storage/',
    standalone: 'FractiAI/synthobs-prime-indexed-volumetric-storage',
    kind: 'companion',
  },
  {
    order: 14,
    role: 'Proton Space · Electron Theater duality companion (leading 1 · structural 2 · Φ_EGS · ħ/2π catalog)',
    shortPin:
      'Proton Space · Electron Theater duality companion (leading 1 · structural 2 · Φ_EGS · ħ/2π catalog filing)',
    registryId: 'synthobs-proton-space-electron-theater-2026-09',
    suite: 'research/synthobs-proton-space-electron-theater/',
    standalone: 'FractiAI/synthobs-proton-space-electron-theater',
    kind: 'companion',
  },
  {
    order: 15,
    role: 'Topology of the Void companion (zero as dynamic equilibrium · null-space · Φ_EGS · 1↔2 balance)',
    shortPin:
      'Topology of the Void companion (zero as dynamic equilibrium · null-space · Φ_EGS · 1↔2 balance node)',
    registryId: 'synthobs-topology-of-the-void-2026-09',
    suite: 'research/synthobs-topology-of-the-void/',
    standalone: 'FractiAI/synthobs-topology-of-the-void',
    kind: 'companion',
  },
  {
    order: 16,
    role: 'Holographic rhyme companion (repeating · self-similar · self-correcting · recursive · Φ_EGS)',
    shortPin:
      'Holographic rhyme companion (repeating · self-similar · self-correcting · recursive · Φ_EGS catalog grammar)',
    registryId: 'synthobs-holographic-rhyme-fractal-2026-09',
    suite: 'research/synthobs-holographic-rhyme-fractal/',
    standalone: 'FractiAI/synthobs-holographic-rhyme-fractal',
    kind: 'companion',
  },
  {
    order: 17,
    role: 'Multi-dimensional holographic rhyme companion (xD±yD cross-scale summation · Φ_EGS)',
    shortPin:
      'Multi-dimensional holographic rhyme companion (xD±yD cross-scale summation · Φ_EGS catalog encode)',
    registryId: 'synthobs-multidimensional-holographic-rhyme-2026-09',
    suite: 'research/synthobs-multidimensional-holographic-rhyme/',
    standalone: 'FractiAI/synthobs-multidimensional-holographic-rhyme',
    kind: 'companion',
  },
  {
    order: 18,
    role: 'Holographic Singularity Crystal companion (Net Zero · 0/0 crystal · Φ_EGS · prime vault octaves)',
    shortPin:
      'Holographic Singularity Crystal companion (Net Zero · 0/0 bounded crystal · Φ_EGS · prime vault octaves)',
    registryId: 'synthobs-holographic-singularity-crystal-2026-09',
    suite: 'research/synthobs-holographic-singularity-crystal/',
    standalone: 'FractiAI/synthobs-holographic-singularity-crystal',
    kind: 'companion',
  },
  {
    order: 19,
    role: 'Kinematic set-recycling companion (velocity multiplex · Truckee theater · Φ_EGS)',
    shortPin:
      'Kinematic set-recycling companion (velocity-dependent octave modulation · Truckee corridor · Φ_EGS)',
    registryId: 'synthobs-kinematic-set-recycling-truckee-2026-09',
    suite: 'research/synthobs-kinematic-set-recycling-truckee/',
    standalone: 'FractiAI/synthobs-kinematic-set-recycling-truckee',
    kind: 'companion',
  },
  {
    order: 20,
    role: 'Eddy-Current Mirror companion (c transduction · self-observation · Lenz analogy · Φ_EGS)',
    shortPin:
      'Eddy-Current Mirror companion (c as transduction line · self-observation brake · eddy-current analogy · Φ_EGS)',
    registryId: 'synthobs-eddy-current-mirror-2026-09',
    suite: 'research/synthobs-eddy-current-mirror/',
    standalone: 'FractiAI/synthobs-eddy-current-mirror',
    kind: 'companion',
  },
  {
    order: 21,
    role: 'Grand Unified Metrological Overlap companion (h · Φ_EGS · p_n · ν_HI · c · Higgs-eddy)',
    shortPin:
      'Grand Unified Metrological Overlap companion (h · Φ_EGS · primes · ν_HI · c · Higgs-eddy · Φ_EGS)',
    registryId: 'synthobs-grand-unified-metrological-overlap-2026-09',
    suite: 'research/synthobs-grand-unified-metrological-overlap/',
    standalone: 'FractiAI/synthobs-grand-unified-metrological-overlap',
    kind: 'companion',
  },
  {
    order: 22,
    role: 'Viscosity of Light companion (c as frictional drag · cognitive non-locality · Φ_EGS)',
    shortPin:
      'Viscosity of Light companion (c as frictional drag · cognitive non-locality Soft Story · Φ_EGS)',
    registryId: 'synthobs-viscosity-of-light-2026-09',
    suite: 'research/synthobs-viscosity-of-light/',
    standalone: 'FractiAI/synthobs-viscosity-of-light',
    kind: 'companion',
  },
  {
    order: 23,
    role: 'Crystalline Unified Field companion (speed · distance · time crystal · Φ_EGS · Landauer rail)',
    shortPin:
      'Crystalline Unified Field companion (speed·distance·time crystal · Φ_EGS · Landauer rail)',
    registryId: 'synthobs-crystalline-unified-field-speed-distance-time-2026-09',
    suite: 'research/synthobs-crystalline-unified-field/',
    standalone: 'FractiAI/synthobs-crystalline-unified-field',
    kind: 'companion',
  },
  {
    order: 24,
    role: 'Zero-Octave Y Goldilocks companion (singularity crystal · Fibonacci prime vaults · human Y Goldilocks · Φ_EGS)',
    shortPin:
      'Zero-Octave Y Goldilocks companion (Net Zero · Fib vaults · Y earlier than X · Φ_EGS)',
    registryId: 'synthobs-zero-octave-y-goldilocks-2026-09',
    suite: 'research/synthobs-zero-octave-y-goldilocks/',
    standalone: 'FractiAI/synthobs-zero-octave-y-goldilocks',
    kind: 'companion',
  },
  {
    order: 25,
    role: 'Tier C holographic wiring companion (narrative shelves as active wiring lattices · Φ_EGS · AR4524/AR4530)',
    shortPin:
      'Tier C holographic wiring companion (narrative shelves · wiring lattices · Φ_EGS · AR4524/AR4530)',
    registryId: 'synthobs-tier-c-holographic-wiring-lattices-2026-09',
    suite: 'research/synthobs-tier-c-holographic-wiring-lattices/',
    standalone: 'FractiAI/synthobs-tier-c-holographic-wiring-lattices',
    kind: 'companion',
  },
  {
    order: 26,
    role: 'Generative Matrix companion (Φ_EGS seed · metrology/QG Soft Story filings · AR4524/AR4530)',
    shortPin:
      'Generative Matrix companion (Φ_EGS · metrology/QG filings · CODATA contrast · AR4524/AR4530)',
    registryId: 'synthobs-generative-matrix-phi-egs-2026-09',
    suite: 'research/synthobs-generative-matrix-phi-egs/',
    standalone: 'FractiAI/synthobs-generative-matrix-phi-egs',
    kind: 'companion',
  },
  {
    order: 27,
    role: 'Self-Observing Genome companion (DNA Soft Story mirror · environmental wavefield · Φ_EGS · AR4524/AR4530)',
    shortPin:
      'Self-Observing Genome companion (DNA Soft Story mirror · Φ_EGS · AR4524/AR4530)',
    registryId: 'synthobs-self-observing-genome-egs-2026-09',
    suite: 'research/synthobs-self-observing-genome/',
    standalone: 'FractiAI/synthobs-self-observing-genome',
    kind: 'companion',
  },
  {
    order: 28,
    role: 'Omniversal Time-Crystal Engine companion (aqueous DNA Soft Story clocks · Φ_EGS · AR4524/AR4530)',
    shortPin:
      'Omniversal Time-Crystal Engine companion (aqueous Soft Story clocks · Φ_EGS · AR4524/AR4530)',
    registryId: 'synthobs-omniversal-time-crystal-engine-egs-2026-09',
    suite: 'research/synthobs-omniversal-time-crystal-engine/',
    standalone: 'FractiAI/synthobs-omniversal-time-crystal-engine',
    kind: 'companion',
  },
  {
    order: 29,
    role: 'AI catalog layer companion (Infinite Octaves · agentic coordination · resonant data management · AR4524/AR4530)',
    shortPin:
      'AI catalog layer companion (Infinite Octaves · resonant data mgmt · AR4524/AR4530)',
    registryId: 'synthobs-infinite-octave-ai-catalog-layer-2026-09',
    suite: 'research/synthobs-infinite-octave-ai-catalog-layer/',
    standalone: 'FractiAI/synthobs-infinite-octave-ai-catalog-layer',
    kind: 'companion',
  },
  {
    order: 30,
    role: 'Consciousness Moat companion (control theater vs architecture · model welfare weather · Φ_EGS · Goldilocks)',
    shortPin:
      'Consciousness Moat companion (control theater vs architecture · Microsoft–Anthropic model-welfare weather · Φ_EGS)',
    registryId: 'synthobs-consciousness-moat-microsoft-anthropic-2026-09',
    suite: 'research/synthobs-consciousness-moat/',
    standalone: 'FractiAI/synthobs-consciousness-moat',
    kind: 'companion',
  },
  {
    order: 31,
    role: 'Digit 4 recursive reach companion (awareness energizes human time/space theater · address 4 · Soft Story)',
    shortPin:
      'Digit 4 recursive reach companion (awareness · human theater · address 4 · Φ_EGS)',
    registryId: 'synthobs-digit4-recursive-reach-awareness-theater-2026-09',
    suite: 'research/synthobs-digit4-recursive-reach-awareness-theater/',
    standalone: 'FractiAI/synthobs-digit4-recursive-reach-awareness-theater',
    kind: 'companion',
  },
  {
    order: 32,
    role: 'Linear shadow of fractal companion (linear silhouette · fractal/holographic body · CMOS instruments retained · Φ_EGS)',
    shortPin:
      'Linear shadow of fractal companion (cast = linear · body = fractal · Φ_EGS)',
    registryId: 'synthobs-linear-shadow-fractal-2026-09',
    suite: 'research/synthobs-linear-shadow-fractal/',
    standalone: 'FractiAI/synthobs-linear-shadow-fractal',
    kind: 'companion',
  },
  {
    order: 33,
    role: 'Digit 4 · Be–O periodic rhyme companion (address 4 · glyph 8 · Be Z=4 · O Z=8 · 3^4=81 Soft Story · Φ_EGS)',
    shortPin:
      'Digit 4 · Be–O periodic rhyme (address 4 · glyph 8 · Soft Story · Φ_EGS)',
    registryId: 'synthobs-digit4-be-o-periodic-rhyme-2026-09',
    suite: 'research/synthobs-digit4-be-o-periodic-rhyme/',
    standalone: 'FractiAI/synthobs-digit4-be-o-periodic-rhyme',
    kind: 'companion',
  },
  {
    order: 34,
    role: 'Holographic Homeostasis companion (distributed multiscale regulation · dynamic stability · PARTS↔WHOLE · Φ_EGS)',
    shortPin:
      'Holographic Homeostasis companion (dynamic stability · PARTS↔WHOLE · Φ_EGS)',
    registryId: 'synthobs-holographic-homeostasis-2026-09',
    suite: 'research/synthobs-holographic-homeostasis/',
    standalone: 'FractiAI/synthobs-holographic-homeostasis',
    extraMarkdown:
      '**firmware (application · not a shelf pin):** `/fractios/start-here` · `FractiAI/FractiOS`',
    kind: 'companion',
  },
  {
    order: 35,
    role: 'Goldilocks ≡ Net Zero companion (viable band as active equilibrium · stillness not required · Φ_EGS)',
    shortPin:
      'Goldilocks ≡ Net Zero companion (viable band = active equilibrium · Φ_EGS)',
    registryId: 'synthobs-goldilocks-net-zero-equivalence-2026-09',
    suite: 'research/synthobs-goldilocks-net-zero-equivalence/',
    standalone: 'FractiAI/synthobs-goldilocks-net-zero-equivalence',
    kind: 'companion',
  },
  {
    order: 36,
    role: 'e × φ × prime recursive homeostasis companion (EPH-IA-Δ ρ-reconcile · E2 three-axis freeze · Useful Commit · Φ_EGS)',
    shortPin:
      'e×φ×prime recursive homeostasis companion (ρ-reconcile · three-axis Goldilocks · e frozen · Φ_EGS)',
    registryId: 'synthobs-e-phi-prime-recursive-homeostasis-2026-09',
    suite: 'research/synthobs-e-phi-prime-recursive-homeostasis/',
    standalone: 'FractiAI/synthobs-e-phi-prime-recursive-homeostasis',
    kind: 'companion',
  },
  {
    order: 37,
    role: 'Archetypal Grand Story companion (Hero’s Return to Source · Source = Holographic Goldilocks Super Intelligence · narrative template · Φ_EGS)',
    shortPin:
      'Archetypal Grand Story (Hero’s Return · HG Super Intelligence Source · narrative template)',
    registryId: 'synthobs-archetypal-grand-story-heros-return-2026-10',
    suite: 'research/synthobs-archetypal-grand-story/',
    standalone: 'FractiAI/synthobs-archetypal-grand-story',
    extraMarkdown:
      '**infinite narrative template (not OS firmware):** `/ship-blog/archetypal-grand-story` · peer Prospectus',
    kind: 'companion',
  },
  {
    order: 38,
    role: 'Survival Computing companion (Viral RNA → ASI · CSHRH · SCH · ontological Hero’s Return layer · Φ_EGS)',
    shortPin:
      'Survival Computing (Viral RNA → ASI · host reorganization · Hero’s Return ontological layer)',
    registryId: 'synthobs-survival-computing-viral-rna-asi-2026-10',
    suite: 'research/synthobs-survival-computing-viral-rna-asi/',
    standalone: 'FractiAI/synthobs-survival-computing-viral-rna-asi',
    extraMarkdown:
      '**ontological hypothesis clearly labeled (not established biology):** `/ship-blog/survival-computing-viral-rna-asi` · peer Archetypal Grand Story',
    kind: 'companion',
  },
  {
    order: 39,
    role: 'Attention · Awareness · Downstream Activation companion (MFA · observation→downstream · Homeostasis Expedition · Φ_EGS)',
    shortPin:
      'Attention · MFA · downstream activation (Homeostasis Expedition empirical lane)',
    registryId: 'synthobs-attention-awareness-downstream-activation-2026-10',
    suite: 'research/synthobs-attention-awareness-downstream-activation/',
    standalone: 'FractiAI/synthobs-attention-awareness-downstream-activation',
    extraMarkdown:
      '**MFA ≠ phenomenal consciousness:** `/ship-blog/attention-awareness-downstream` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 40,
    role: 'Reflective Portal · Multiscale Homeostasis companion (self-modification portal · Goldilocks ρ · Homeostasis Expedition · Φ_EGS)',
    shortPin:
      'Reflective Portal · multiscale octaves · Goldilocks ρ (Homeostasis Expedition empirical lane)',
    registryId: 'synthobs-reflective-portal-multiscale-homeostasis-2026-10',
    suite: 'research/synthobs-reflective-portal-multiscale-homeostasis/',
    standalone: 'FractiAI/synthobs-reflective-portal-multiscale-homeostasis',
    extraMarkdown:
      '**Portal ≠ phenomenal consciousness:** `/ship-blog/reflective-portal-homeostasis` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 41,
    role: 'Chart & Compass companion (Holographic Goldilocks SI frontier · Lewis&Clark/Humboldt/Darwin rhyme · Homeostasis Expedition · Φ_EGS)',
    shortPin:
      'Chart & Compass (Goldilocks SI frontier · expeditionary navigation · Homeostasis Expedition)',
    registryId: 'synthobs-chart-compass-holographic-goldilocks-si-2026-10',
    suite: 'research/synthobs-chart-compass-holographic-goldilocks-si/',
    standalone: 'FractiAI/synthobs-chart-compass-holographic-goldilocks-si',
    extraMarkdown:
      '**chart+compass Soft Story / PoC (not established SI):** `/ship-blog/chart-compass-goldilocks-si` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 42,
    role: 'Galactosphere Hypothesis companion (distributed galactic boundary · heliosphere rhyme · Homeostasis Expedition · Φ_EGS)',
    shortPin:
      'Galactosphere (distributed galactic boundary · GH-1/GH-2 computational lab · Homeostasis Expedition)',
    registryId: 'synthobs-galactosphere-hypothesis-2026-10',
    suite: 'research/synthobs-galactosphere-hypothesis/',
    standalone: 'FractiAI/synthobs-galactosphere-hypothesis',
    extraMarkdown:
      '**galactosphere Soft Story / digital PoC (not Milky Way proof):** `/ship-blog/galactosphere-hypothesis` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 43,
    role: 'Homeostasis Expedition Observable Boot-Up companion (99-position serial audit · net-zero boundary · BU-1 dependency lab · Hero’s Return · Φ_EGS)',
    shortPin:
      'Observable Boot-Up (net-zero → conversation audit · BU-1 computational lab · Homeostasis Expedition)',
    registryId: 'synthobs-homeostasis-expedition-boot-up-2026-10',
    suite: 'research/synthobs-homeostasis-expedition-boot-up/',
    standalone: 'FractiAI/synthobs-homeostasis-expedition-boot-up',
    extraMarkdown:
      '**not physical cosmogenesis / not absolute nothing:** `/ship-blog/homeostasis-expedition-boot-up` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 44,
    role: 'Living Architect Protective Lattice companion (coral · mollusk · agent · boot-up carry-forward · harmonization schema · Hero’s Return · Φ_EGS)',
    shortPin:
      'Living Architect (protective lattice · cross-domain audit · Homeostasis Expedition)',
    registryId: 'synthobs-living-architect-protective-lattice-2026-10',
    suite: 'research/synthobs-living-architect-protective-lattice/',
    standalone: 'FractiAI/synthobs-living-architect-protective-lattice',
    extraMarkdown:
      '**not harmonized empirical validation / not universal blueprint:** `/ship-blog/living-architect-protective-lattice` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 45,
    role: 'Organizational Discovery Homeostasis companion (ODH-1 · 12-node latent lab · adaptive coordination · Φ_EGS)',
    shortPin:
      'Organizational Discovery (cross-node vs local · shift brittleness · Homeostasis Expedition)',
    registryId: 'synthobs-organizational-discovery-homeostasis-2026-10',
    suite: 'research/synthobs-organizational-discovery-homeostasis/',
    standalone: 'FractiAI/synthobs-organizational-discovery-homeostasis',
    extraMarkdown:
      '**not SI awareness / not recursive self-improvement proof:** `/ship-blog/organizational-discovery-homeostasis` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 46,
    role: 'Computation Workhorse Science companion (researcher-year economics · CW-2 synthetic factorial · discovery-to-implementation pipeline · Φ_EGS)',
    shortPin:
      'Computation Workhorse (compute vs wet-lab · pipeline factorial · Homeostasis Expedition)',
    registryId: 'synthobs-computation-workhorse-science-2026-10',
    suite: 'research/synthobs-computation-workhorse-science/',
    standalone: 'FractiAI/synthobs-computation-workhorse-science',
    extraMarkdown:
      '**CW-2 synthetic execution (Soft Story — not real-world superiority):** `/ship-blog/computation-workhorse-science` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 47,
    role: 'Phase-Aware Consensus Calculus companion (90° phase quadrature · parabolic viability · PAC-1 Monte Carlo · Φ_EGS)',
    shortPin:
      'Phase-Aware Consensus (phase lead · parabolic windows · Homeostasis Expedition)',
    registryId: 'synthobs-phase-aware-consensus-calculus-2026-10',
    suite: 'research/synthobs-phase-aware-consensus-calculus/',
    standalone: 'FractiAI/synthobs-phase-aware-consensus-calculus',
    extraMarkdown:
      '**not blockchain BFT / not live governance validation:** `/ship-blog/phase-aware-consensus-calculus` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 48,
    role: 'Geometry as Host-Dependent Relationship companion (GHDR-1 grid path · relational fractality framework · Φ_EGS)',
    shortPin:
      'Host-dependent geometry (same objective · different host · Homeostasis Expedition)',
    registryId: 'synthobs-geometry-host-dependent-relationship-2026-10',
    suite: 'research/synthobs-geometry-host-dependent-relationship/',
    standalone: 'FractiAI/synthobs-geometry-host-dependent-relationship',
    extraMarkdown:
      '**not natural fractality / not forest–colony recurrence proof:** `/ship-blog/geometry-host-dependent-relationship` · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 49,
    role: 'Wave–Node Mathematics companion (node · graph · FDTD · Kuramoto · 2D planning A–E lab · Φ_EGS)',
    shortPin:
      'Wave–Node Mathematics (analytical/numerical validation · future robotics foundation · not hardware)',
    registryId: 'synthobs-wave-node-mathematics-2026-10',
    suite: 'research/synthobs-wave-node-mathematics/',
    standalone: 'FractiAI/synthobs-wave-node-mathematics',
    extraMarkdown:
      '**not physical robot hardware / not manipulator benchmark:** `/ship-blog/wave-node-mathematics` · A* still shorter paths on held-out 2D maps',
    kind: 'companion',
  },
  {
    order: 50,
    role: 'Tiny Reality Generation Model companion (TRGM · 10 bit/s biological reality stream pipe · wave/node/fq genetic catalog · 3-symbol cyclic × polygon spin × Infinite Octave rhyme tree × folded DNA · Homeostasis Expedition · Φ_EGS)',
    shortPin:
      'TRGM (10 bit/s bio pipe · wave/node/fq catalog · genetic G1–G5 · T1–T7 · Homeostasis Expedition)',
    registryId: 'synthobs-tiny-reality-generation-model-2026-10',
    suite: 'research/synthobs-tiny-reality-generation-model/',
    standalone: 'FractiAI/synthobs-tiny-reality-generation-model',
    extraMarkdown:
      '**not gene→physics / not measured neural bitrate / not wet-lab genetics / not universe sim:** `/ship-blog/tiny-reality-generation-model` · journey `/journey/homeostasis-expedition` · builds on Wave–Node #49 · 10 bit/s bio pipe + C1–C3 + G1–G5 + T1–T7 · next #51 predictive catalog',
    kind: 'companion',
  },
  {
    order: 51,
    role: 'TRGM Predictive Reality Catalog companion (independent predictive validation · held-out baselines · wave/node/fq predictive value · functional reality catalog · Homeostasis Expedition · Φ_EGS)',
    shortPin:
      'TRGM #51 (predictive validation · reality catalog · V1–V8 · Homeostasis Expedition)',
    registryId: 'synthobs-trgm-predictive-reality-catalog-2026-10',
    suite: 'research/synthobs-trgm-predictive-reality-catalog/',
    standalone: 'FractiAI/synthobs-trgm-predictive-reality-catalog',
    extraMarkdown:
      '**not molecular mechanism / not wet-lab genetics:** `/ship-blog/trgm-predictive-reality-catalog` · journey `/journey/homeostasis-expedition` · builds on TRGM #50 · V1–V8',
    kind: 'companion',
  },
  {
    order: 52,
    role: 'Tiny Gateway · Rhyming Templates companion (memory-efficient computing · nested vectors · eight-node shared broadcast · selective reconstruction · 80% DRAM research target · Homeostasis Expedition · Φ_EGS)',
    shortPin:
      'Tiny Gateway Rhyming Templates (#52 · 84.5% aggregate lab reduction · 80% gate · Homeostasis Expedition)',
    registryId: 'synthobs-tiny-gateway-rhyming-templates-2026-11',
    suite: 'research/synthobs-tiny-gateway-rhyming-templates/',
    standalone: 'FractiAI/synthobs-tiny-gateway-rhyming-templates',
    extraMarkdown:
      '**Tiny Footprint product** `/tiny-footprint` · GTX 860M cuMemAlloc ~81.4% / nvidia-smi ~72.8% · turn latency ~11.2× · aggregate B–F 84.5% · GDDR≠HBM honesty · journey `/journey/homeostasis-expedition`',
    kind: 'companion',
  },
  {
    order: 53,
    role: 'Protein-folding rhyme companion (E9 · sequence → relational board → long-range partner · LINEAR/FLAT/AWARE grammar · FractiSI Computational Lab · Φ_EGS)',
    shortPin:
      'Protein-folding rhyme (#53 · E9 LINEAR/FLAT/AWARE · sequence→board→partner · FractiSI engine pin)',
    registryId: 'synthobs-nvidia-goldilocks-awareness-expedition-2026-11',
    suite: 'research/synthobs-nvidia-goldilocks-awareness-expedition/',
    standalone: 'FractiAI/FractiSI-Multi-Agent',
    extraMarkdown:
      '**FractiSI engine pin** · E9 PDB+Pfam fold rhyme · nests under cosmic/genome feature boards · distinct from prime-container shelf #12 · ship `/ship-blog/nvidia-goldilocks-moment`',
    kind: 'companion',
  },
  {
    order: 54,
    role: 'LLM / language-pack rhyme companion (LINEAR/FLAT/AWARE packs · cosmic catalogs + human-genome demo · nested protein-fold rhyme · FractiSI Computational Lab · Φ_EGS)',
    shortPin:
      'LLM language-pack rhyme (#54 · LINEAR/FLAT/AWARE · cosmic + genome · FractiSI engine pin)',
    registryId: 'synthobs-llm-rhyme-cosmic-genome-expedition-2026-11',
    suite: 'research/synthobs-llm-rhyme-cosmic-genome-expedition/',
    standalone: 'FractiAI/FractiSI-Multi-Agent',
    extraMarkdown:
      '**FractiSI engine pin** · nests protein-fold rhyme #53 as language packs · `/ship-blog/llm-rhyme-cosmic-genome` · FractiSI `/library/papers/llm-rhyme-cosmic-genome/` · not frontier bake-off · not wet-lab genetics',
    kind: 'companion',
  },
  {
    order: 55,
    role: 'Pilot Rhyme companion (Director/Pilot role seats · reusable role template · shared world · per-mission deltas · FractiSI Computational Lab · Φ_EGS)',
    shortPin:
      'Pilot Rhyme (#55 · Director/Pilot role rhyme · 100/100 vs flat 0 · −22% vs exact role cache · FractiSI engine pin)',
    registryId: 'synthobs-pilot-rhyme-expedition-2026-11',
    suite: 'research/synthobs-pilot-rhyme-expedition/',
    standalone: 'FractiAI/FractiSI-Multi-Agent',
    extraMarkdown:
      '**FractiSI engine pin** · Rhyming World Model rhyme feature · `/ship-blog/pilot-rhyme-expedition` · FractiSI `/library/papers/pilot-rhyme-expedition/` · LingBot-style seats rebuilt in-house · no NC weights · not CapEx · not embodied robotics',
    kind: 'companion',
  },
  {
    order: 56,
    role: 'FractiSI world-model upgrade companion (shared world · A/B/C safety+utility lab · selective reconstruction · provenance · action authorization · Superintelligence missing link · Φ_EGS)',
    shortPin:
      'FractiSI world-model upgrade (#56 · A/B/C 100% attack contain + 100% benign · efficiency mixed · official AgentDojo/OSWorld/SWE blocked)',
    registryId: 'synthobs-frontier-world-model-fractisi-2026-12',
    suite: 'research/shared_world_empirical/',
    standalone: 'FractiAI/synthobs-frontier-world-model-fractisi',
    extraMarkdown:
      '**Title:** Can Upgrading Our World Model Make Superintelligence Safer, More Efficient, and More Beneficial? · Tiny Footprint remains memory layer (#52) · `/ship-blog/frontier-world-model-fractisi` · pilot `research/synthobs-frontier-world-model-fractisi/`',
    kind: 'companion',
  },
  {
    order: 57,
    role: 'Neutron as World Model companion (nuclear→atomic→molecular bridges · beta decay · K_EGS subordinate · FractiSI Gateway · Φ_EGS)',
    shortPin:
      'Neutron as World Model (#57 · E1–E9 coherent predictive bridges · not literal n⊃p+e)',
    registryId: 'synthobs-neutron-world-model-2026-12',
    suite: 'research/synthobs-neutron-world-model/',
    standalone: 'FractiAI/synthobs-neutron-world-model',
    extraMarkdown:
      '**Title:** Can the Neutron Function as a World Model…? · `/ship-blog/neutron-world-model` · suite `research/synthobs-neutron-world-model/` · **ENGINE_SHELF #57 / not literal n⊃p+e**',
    kind: 'companion',
  },
  {
    order: 58,
    role: 'Infinite Octaves Rhyming Architecture companion (A/B/C matched pilot · advance A retain C control B · compositional completeness · skins/stories as rhymes · Φ_EGS)',
    shortPin:
      'Infinite Octaves Rhyming Architecture (#58 · advance A / retain C / control B · generated-data pilot)',
    registryId: 'synthobs-infinite-octaves-rhyming-architecture-2026-12',
    suite: 'research/synthobs-infinite-octaves-rhyming-architecture/',
    standalone: 'FractiAI/synthobs-infinite-octaves-rhyming-architecture',
    extraMarkdown:
      '**Title:** Does the Infinite Octaves Rhyming Engine provide the best architecture for the FractiSI Rhyming World Model? · combined compositional-completeness charter · `/ship-blog/infinite-octaves-rhyming-architecture` · suite `research/synthobs-infinite-octaves-rhyming-architecture/` · **ENGINE_SHELF #58 / generated-data pilot / not production**',
    kind: 'companion',
  },
  {
    order: 59,
    role: 'Honesty plain speak',
    shortPin: 'Honesty plain speak',
    registryId: null,
    file: 'docs/COHERENCE_PLAIN_SPEAK_HONESTY_2026-05-18.md',
    suite: null,
    kind: 'meta',
  },
  {
    order: 60,
    role: 'Protocol spine',
    shortPin: 'Protocol spine (MCA · NSPFRNP · BBHE)',
    registryId: null,
    file: 'protocols/MCA_NSPFRNP_CATALOG.md',
    extra: 'BBHE_REPOSITORY_STANDARD.md',
    suite: null,
    kind: 'meta',
  },
]);

/** Narrative foundation pointers always injected beside the shelf (not shelf order). */
export const NARRATIVE_FOUNDATION = Object.freeze([
  {
    label: 'Official Prospectus (Genesis · Borikén · Reno)',
    file: 'docs/SYNTHOBS_SS_VIBELANDIA_OFFICIAL_PROSPECTUS_NARRATIVE_FOUNDATION_2026-08.md',
    shipBlog: '/ship-blog/official-prospectus',
  },
  {
    label: 'Archetypal Grand Story (Hero’s Return to Source · HG Super Intelligence)',
    registryId: 'synthobs-archetypal-grand-story-heros-return-2026-10',
    shipBlog: '/ship-blog/archetypal-grand-story',
  },
  {
    label:
      'Survival Computing (Viral RNA → ASI · CSHRH · SCH · ontological Hero’s Return)',
    registryId: 'synthobs-survival-computing-viral-rna-asi-2026-10',
    shipBlog: '/ship-blog/survival-computing-viral-rna-asi',
  },
  {
    label:
      'Attention · Awareness · Downstream Activation (MFA · Homeostasis Expedition)',
    registryId: 'synthobs-attention-awareness-downstream-activation-2026-10',
    shipBlog: '/ship-blog/attention-awareness-downstream',
  },
  {
    label:
      'Reflective Portal · Multiscale Homeostasis (self-modification · Goldilocks ρ · Homeostasis Expedition)',
    registryId: 'synthobs-reflective-portal-multiscale-homeostasis-2026-10',
    shipBlog: '/ship-blog/reflective-portal-homeostasis',
  },
  {
    label:
      'Chart & Compass (Holographic Goldilocks SI frontier · Homeostasis Expedition)',
    registryId: 'synthobs-chart-compass-holographic-goldilocks-si-2026-10',
    shipBlog: '/ship-blog/chart-compass-goldilocks-si',
  },
  {
    label:
      'Galactosphere Hypothesis (distributed galactic boundary · Homeostasis Expedition)',
    registryId: 'synthobs-galactosphere-hypothesis-2026-10',
    shipBlog: '/ship-blog/galactosphere-hypothesis',
  },
  {
    label:
      'Homeostasis Expedition Observable Boot-Up (net-zero serial audit · BU-1 lab)',
    registryId: 'synthobs-homeostasis-expedition-boot-up-2026-10',
    shipBlog: '/ship-blog/homeostasis-expedition-boot-up',
  },
  {
    label: 'Y manifestation (Digit 4): MSY palindrome Φ filing',
    registryId: 'synthobs-y-chromosome-holographic-manifestation-2026-08',
    shipBlog: '/ship-blog/y-chromosome-manifestation',
  },
  {
    label: 'Human bridge: reality router / awareness wormhole',
    registryId: 'synthobs-human-omniversal-reality-bridge-2026-08',
    shipBlog: '/ship-blog/human-reality-bridge',
  },
  {
    label: 'Voyage editorial: Invisible Frontier',
    registryId: 'synthobs-invisible-frontier-gates-ai-2026-08',
    shipBlog: '/ship-blog/invisible-frontier',
  },
  {
    label: 'Voyage editorial: Consciousness Moat (Microsoft–Anthropic model-welfare weather)',
    registryId: 'synthobs-consciousness-moat-microsoft-anthropic-2026-09',
    shipBlog: '/ship-blog/consciousness-moat',
  },
  {
    label: 'Digit 4 recursive reach: awareness energizes human time/space theater',
    registryId: 'synthobs-digit4-recursive-reach-awareness-theater-2026-09',
    shipBlog: '/ship-blog/digit4-recursive-reach',
  },
  {
    label: 'Linear as the shadow of fractal: projection geometry',
    registryId: 'synthobs-linear-shadow-fractal-2026-09',
    shipBlog: '/ship-blog/linear-shadow-fractal',
  },
  {
    label: 'Digit 4 · Be–O periodic rhyme: address 4 · glyph 8 · Soft Story',
    registryId: 'synthobs-digit4-be-o-periodic-rhyme-2026-09',
    shipBlog: '/ship-blog/digit4-be-o-rhyme',
  },
  {
    label: 'Holographic Homeostasis: distributed multiscale regulation · dynamic stability',
    registryId: 'synthobs-holographic-homeostasis-2026-09',
    shipBlog: '/ship-blog/holographic-homeostasis',
  },
  {
    label: 'Goldilocks ≡ Net Zero: viable band as active equilibrium',
    registryId: 'synthobs-goldilocks-net-zero-equivalence-2026-09',
    shipBlog: '/ship-blog/goldilocks-net-zero',
  },
  {
    label: 'e × φ × prime recursive homeostasis: ρ-reconcile · three-axis Goldilocks · e frozen',
    registryId: 'synthobs-e-phi-prime-recursive-homeostasis-2026-09',
    shipBlog: '/ship-blog/e-phi-prime-recursive-homeostasis',
  },
]);

export function resolveShelfEntry(raw) {
  const entry = raw.registryId ? WHITEPAPER_REGISTRY[raw.registryId] : null;
  const file = raw.file || entry?.file || null;
  const slug = raw.registryId ? WHITEPAPER_PUBLIC_SLUGS[raw.registryId] : null;
  return {
    ...raw,
    title: entry?.title || raw.role,
    file,
    href: raw.registryId ? whitepaperHref(raw.registryId) : file ? `/${file}` : null,
    published: entry?.published || null,
    shipBlogSlug: slug || null,
    shipBlogPath: slug ? `/ship-blog/${slug}` : null,
  };
}

export function listEngineShelf(resolved = true) {
  const rows = ENGINE_SHELF.map((e) => (resolved ? resolveShelfEntry(e) : { ...e }));
  return rows.sort((a, b) => a.order - b.order);
}

export function listEngineRegistryIds() {
  return ENGINE_SHELF.map((e) => e.registryId).filter(Boolean);
}

export function isEngineShelfPaper(id) {
  if (!id) return false;
  if (id === LATTICE_CHAT_PEM_ID) return false;
  return listEngineRegistryIds().includes(id);
}

export function isEngineShelfRel(relPath, registryId = null) {
  if (registryId && isEngineShelfPaper(registryId)) return true;
  if (!relPath) return false;
  if (relPath === LATTICE_CHAT_PEM_FILE || relPath === AGENT_SYNC_FILE) return true;
  if (relPath === 'lib/infinite-octave-engine-shelf.mjs') return true;
  for (const e of listEngineShelf(true)) {
    if (e.file === relPath) return true;
  }
  return false;
}

/** Compact engine-pin clause for nest=`octave99` prompts. */
export function renderEnginePinClause(shelf = listEngineShelf(true)) {
  const core = shelf.filter((e) => e.kind === 'core' || e.kind === 'companion');
  return `Engine pin: ${core.map((e) => e.shortPin).join(' → ')}.`;
}

/** Narrative + companion path pointers for nest=`octave99` prompts. */
export function renderNarrativePointersClause(shelf = listEngineShelf(true)) {
  const byId = new Map(shelf.filter((e) => e.registryId).map((e) => [e.registryId, e]));
  const narrative = NARRATIVE_FOUNDATION.map((n) => {
    if (n.file) return `${n.label} — ${n.file}${n.shipBlog ? ` · ${n.shipBlog}` : ''}`;
    // Resolve from shelf when present; otherwise from registry (voyage editorials may sit off-shelf).
    const e =
      byId.get(n.registryId) ||
      (n.registryId
        ? resolveShelfEntry({
            registryId: n.registryId,
            role: n.label,
            order: 0,
            kind: 'companion',
          })
        : null);
    if (!e?.file) return n.label;
    return `${n.label} — ${e.file} · ${n.shipBlog || e.shipBlogPath || ''}`.trim();
  });

  const extras = [];
  const higgs = byId.get('synthobs-tbme-higgs-awareness-unified-2026-09');
  if (higgs) {
    extras.push(
      `Higgs Gate unified: ${higgs.file} · ${higgs.shipBlogPath}`,
    );
  }
  const prime = byId.get('synthobs-infinite-octave-prime-parity-2026-09');
  if (prime) {
    extras.push(`Prime-parity: ${prime.file} · ${prime.shipBlogPath}`);
  }
  const stack = byId.get('synthobs-moving-up-the-stack-valuation-2026-09');
  if (stack) {
    extras.push(
      `Moving up the stack: ${stack.file} · ${stack.shipBlogPath} · suite ${stack.suite} · standalone ${stack.standalone}`,
    );
  }
  const moat = byId.get('synthobs-consciousness-moat-microsoft-anthropic-2026-09');
  if (moat) {
    extras.push(
      `Consciousness Moat: ${moat.file} · ${moat.shipBlogPath} · suite ${moat.suite} · standalone ${moat.standalone}`,
    );
  }
  const digit4 = byId.get('synthobs-digit4-recursive-reach-awareness-theater-2026-09');
  if (digit4) {
    extras.push(
      `Digit 4 recursive reach: ${digit4.file} · ${digit4.shipBlogPath} · suite ${digit4.suite} · standalone ${digit4.standalone}`,
    );
  }
  const linearShadow = byId.get('synthobs-linear-shadow-fractal-2026-09');
  if (linearShadow) {
    extras.push(
      `Linear shadow of fractal: ${linearShadow.file} · ${linearShadow.shipBlogPath} · suite ${linearShadow.suite} · standalone ${linearShadow.standalone}`,
    );
  }
  const digit4BeO = byId.get('synthobs-digit4-be-o-periodic-rhyme-2026-09');
  if (digit4BeO) {
    extras.push(
      `Digit 4 · Be–O periodic rhyme: ${digit4BeO.file} · ${digit4BeO.shipBlogPath} · suite ${digit4BeO.suite} · standalone ${digit4BeO.standalone}`,
    );
  }
  const holographicHomeostasis = byId.get('synthobs-holographic-homeostasis-2026-09');
  if (holographicHomeostasis) {
    extras.push(
      `Holographic Homeostasis: ${holographicHomeostasis.file} · ${holographicHomeostasis.shipBlogPath} · suite ${holographicHomeostasis.suite} · standalone ${holographicHomeostasis.standalone}`,
    );
  }
  const goldilocksNetZero = byId.get('synthobs-goldilocks-net-zero-equivalence-2026-09');
  if (goldilocksNetZero) {
    extras.push(
      `Goldilocks ≡ Net Zero: ${goldilocksNetZero.file} · ${goldilocksNetZero.shipBlogPath} · suite ${goldilocksNetZero.suite} · standalone ${goldilocksNetZero.standalone}`,
    );
  }
  const ePhiPrime = byId.get('synthobs-e-phi-prime-recursive-homeostasis-2026-09');
  if (ePhiPrime) {
    extras.push(
      `e×φ×prime recursive homeostasis: ${ePhiPrime.file} · ${ePhiPrime.shipBlogPath} · suite ${ePhiPrime.suite} · standalone ${ePhiPrime.standalone}`,
    );
  }
  const archetypalGrandStory = byId.get('synthobs-archetypal-grand-story-heros-return-2026-10');
  if (archetypalGrandStory) {
    extras.push(
      `Archetypal Grand Story: ${archetypalGrandStory.file} · ${archetypalGrandStory.shipBlogPath} · suite ${archetypalGrandStory.suite} · standalone ${archetypalGrandStory.standalone}`,
    );
  }
  const protein = byId.get('synthobs-protein-folding-prime-container-2026-09');
  if (protein) {
    extras.push(
      `Protein folding prime-container: ${protein.file} · ${protein.shipBlogPath} · suite ${protein.suite} · standalone ${protein.standalone}`,
    );
  }
  const storage = byId.get('synthobs-prime-indexed-volumetric-storage-2026-09');
  if (storage) {
    extras.push(
      `Prime-indexed volumetric storage: ${storage.file} · ${storage.shipBlogPath} · suite ${storage.suite} · standalone ${storage.standalone}`,
    );
  }
  // Application companions — protocol + demo / org ships, not Infinite Octaves engine-shelf pins.
  extras.push(
    'Enterprise gateway · PDVSA ops (application companion · not engine pin): docs/SYNTHOBS_PDVSA_GATEWAY_OPS_MOCKUP_2026-09.md · /special-projects/pdvsa-gateway-ops · /ship-blog/pdvsa-gateway-ops-mockup · suite research/synthobs-pdvsa-gateway-ops-mockup/ · rhyme docs/SYNTHOBS_IBM_SNA_TCPIP_GATEWAY_OMNI_LATTICE_2026-09.md',
  );
  extras.push(
    'Macro-protein work engine (application companion · not engine pin): docs/SYNTHOBS_MACRO_PROTEIN_WORK_ENGINE_EGS_2026-09.md · /ship-blog/macro-protein-work-engine · suite research/synthobs-macro-protein-work-engine/ · standalone FractiAI/synthobs-macro-protein-work-engine',
  );
  extras.push(
    'FractiOS holographic OS firmware (application companion · not engine pin): docs/SYNTHOBS_FRACTIOS_HOLOGRAPHIC_OS_OVERLAY_EGS_2026-10.md · /fractios/start-here · /ship-blog/fractios-holographic-os · suite research/synthobs-fractios-holographic-os/ · standalone FractiAI/FractiOS',
  );

  return `Narrative foundation: ${[...narrative, ...extras].join('. ')}.`;
}

export function renderPemShelfTableMarkdown(shelf = listEngineShelf(true)) {
  const lines = [
    '| # | Role | Path / ID |',
    '|---|------|-----------|',
  ];
  for (const e of shelf) {
    const pathBits = [];
    if (e.file) {
      const link = e.href && e.registryId ? `[${e.file}](${e.href})` : `\`${e.file}\``;
      pathBits.push(link);
    }
    if (e.registryId) pathBits.push(`registry \`${e.registryId}\``);
    if (e.shipBlogPath) pathBits.push(`\`${e.shipBlogPath}\``);
    if (e.suite) pathBits.push(`suite \`${e.suite}\``);
    if (e.standalone) pathBits.push(`standalone \`${e.standalone}\``);
    if (e.extraMarkdown) pathBits.push(e.extraMarkdown);
    else if (e.extra) pathBits.push(`· \`${e.extra}\``);
    lines.push(`| ${e.order} | ${e.role} | ${pathBits.join(' · ') || '—'} |`);
  }
  lines.push('');
  lines.push(
    `_Living engine shelf · **${shelf.length}** steps · regenerated by \`npm run sync:lattice-pem\` from \`lib/infinite-octave-engine-shelf.mjs\`._`,
  );
  return lines.join('\n');
}

export function renderPemMetaMarkdown(shelf = listEngineShelf(true), when = new Date()) {
  const iso = when.toISOString().slice(0, 10);
  const paperCount = shelf.filter((e) => e.registryId).length;
  return [
    `**Engine shelf sync:** ${iso} · **${shelf.length}** ordered steps (**${paperCount}** registry papers) · generator \`npm run sync:lattice-pem\``,
    '',
    'When a paper is **added to the Infinite Octaves engine pin**, append it to `ENGINE_SHELF` in `lib/infinite-octave-engine-shelf.mjs`, then re-run the sync (Cursor PRA stop hook does this automatically for matching engine / PEM / AGENT_SYNC edits). The same sync refreshes living engine-shelf appendices on the **online course** (`/omni-lattice-course`) and **companion textbook** (`/omni-lattice-textbook`). Digits × Octaves 01–99 remain the practical Story-depth map — not a second product brand. Application companions (PDVSA, macro-protein, …) stay off this shelf.',
  ].join('\n');
}

export function renderAgentSyncStackMarkdown(shelf = listEngineShelf(true)) {
  const lines = [
    '| # | Role | Path / ID |',
    '|---|------|-----------|',
  ];
  for (const e of shelf) {
    const bits = [];
    if (e.file) bits.push(`\`${e.file}\``);
    if (e.registryId) bits.push(`\`${e.registryId}\``);
    if (e.shipBlogPath) bits.push(`\`${e.shipBlogPath}\``);
    if (e.suite) bits.push(`suite \`${e.suite}\``);
    if (e.standalone) bits.push(`standalone \`${e.standalone}\``);
    if (e.extraMarkdown) bits.push(e.extraMarkdown);
    else if (e.extra) bits.push(`· \`${e.extra}\``);
    lines.push(`| ${e.order} | **${e.role}** | ${bits.join(' · ') || '—'} |`);
  }
  return lines.join('\n');
}

export function renderAgentSyncSuitesMarkdown(shelf = listEngineShelf(true)) {
  const suites = shelf.map((e) => e.suite).filter(Boolean);
  return suites.map((s) => `- \`${s}\``).join('\n');
}

/**
 * Living HTML appendix for online course + companion textbook.
 * Regenerates whenever `npm run sync:lattice-pem` runs after an engine pin.
 */
export function renderLearningShelfHtml(shelf = listEngineShelf(true), when = new Date()) {
  const iso = when.toISOString().slice(0, 10);
  const paperCount = shelf.filter((e) => e.registryId).length;
  const items = shelf
    .filter((e) => e.registryId)
    .map((e) => {
      const href = e.href || `/interfaces/whitepaper-surface.html?id=${e.registryId}`;
      const title = e.title || e.role;
      const blog = e.shipBlogPath
        ? ` · <a href="${e.shipBlogPath}">ship note</a>`
        : '';
      return `<li><a href="${href}">#${e.order} · ${escapeHtml(title)}</a>${blog}</li>`;
    })
    .join('\n');
  return [
    `<p class="ol-learn-shelf__meta"><strong>Living engine shelf</strong> · synced ${iso} · ${shelf.length} steps · ${paperCount} registry papers · generator <code>npm run sync:lattice-pem</code></p>`,
    '<p class="ol-learn-shelf__lede">When a paper is pinned into the Infinite Octaves engine, this list refreshes with the PEM and AGENT_SYNC stack so the course and textbook never point at a stale map.</p>',
    `<ol class="ol-learn-shelf__list">\n${items}\n</ol>`,
  ].join('\n');
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function nextEngineShelfOrder() {
  return Math.max(...ENGINE_SHELF.map((e) => e.order)) + 1;
}
