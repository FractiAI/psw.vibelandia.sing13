import { describe, expect, it } from 'vitest';
import {
  findStandaloneSuite,
  loadStandaloneSuiteManifest,
  standaloneGithubHrefForResearch,
} from '../../lib/standalone-suite-manifest.mjs';
import { normalizeRepoLinksInHtml } from '../../lib/whitepaper-render.mjs';

describe('standalone-suite-manifest', () => {
  it('lists Synthio, Metamorphic, Planetary-core, HEP/stellar, Prospectus, Infinite Octaves, and Triadic suites', () => {
    const m = loadStandaloneSuiteManifest();
    expect(m.suites.map((s) => s.id).sort()).toEqual([
      'synthio-mri-cloud-antenna',
      'synthio-mri-vs-legacy-perf',
      'synthobs-agentic-convergence-experiment',
      'synthobs-archetypal-grand-story',
      'synthobs-attention-awareness-downstream-activation',
      'synthobs-awareness-vs-brute-force-leverage',
      'synthobs-beyond-crispr-biological-discovery',
      'synthobs-born-again-world-model',
      'synthobs-chart-compass-holographic-goldilocks-si',
      'synthobs-computation-workhorse-science',
      'synthobs-consciousness-moat',
      'synthobs-crystalline-unified-field',
      'synthobs-digit4-be-o-periodic-rhyme',
      'synthobs-digit4-recursive-reach-awareness-theater',
      'synthobs-e-phi-prime-recursive-homeostasis',
      'synthobs-eddy-current-mirror',
      'synthobs-egs-recursive-fidelity-test',
      'synthobs-erft-e-continuous-regulation',
      'synthobs-fractios-holographic-os',
      'synthobs-fractisi-lean-rhyming',
      'synthobs-fractiskills-portable-agent-skills',
      'synthobs-frontier-agent-convergence',
      'synthobs-frontier-world-model-fractisi',
      'synthobs-fsi-alignment-expedition',
      'synthobs-galactosphere-hypothesis',
      'synthobs-generative-matrix-phi-egs',
      'synthobs-geometry-host-dependent-relationship',
      'synthobs-goldilocks-net-zero-equivalence',
      'synthobs-grand-unified-metrological-overlap',
      'synthobs-holographic-homeostasis',
      'synthobs-holographic-rhyme-fractal',
      'synthobs-holographic-singularity-crystal',
      'synthobs-homeostasis-expedition-boot-up',
      'synthobs-human-omniversal-reality-bridge',
      'synthobs-humans-ai-infinite-octave-offset',
      'synthobs-ibm-sna-tcpip-gateway-omni-lattice',
      'synthobs-infinite-octave-ai-catalog-layer',
      'synthobs-infinite-octave-prime-parity',
      'synthobs-infinite-octaves-omniversal-lattice',
      'synthobs-infinite-octaves-rhyming-architecture',
      'synthobs-invisible-frontier-gates-ai',
      'synthobs-kinematic-set-recycling-truckee',
      'synthobs-lattice-vs-vibe-coding',
      'synthobs-lewm-fractisi-shared-world',
      'synthobs-living-architect-protective-lattice',
      'synthobs-macro-protein-work-engine',
      'synthobs-magneto-harmonic-stellar-99-octave',
      'synthobs-moving-up-the-stack-valuation',
      'synthobs-multidimensional-holographic-rhyme',
      'synthobs-net-zero-missing-half',
      'synthobs-net-zero-periodic-table',
      'synthobs-omniversal-time-crystal-engine',
      'synthobs-organizational-discovery-homeostasis',
      'synthobs-pdvsa-gateway-ops-mockup',
      'synthobs-phase-aware-consensus-calculus',
      'synthobs-prime-indexed-volumetric-storage',
      'synthobs-prime-vault-alphafold-race',
      'synthobs-protein-folding-prime-container',
      'synthobs-proton-space-electron-theater',
      'synthobs-reflective-portal-multiscale-homeostasis',
      'synthobs-self-observing-genome',
      'synthobs-ss-vibelandia-official-prospectus',
      'synthobs-survival-computing-viral-rna-asi',
      'synthobs-table-top-hep-99-octave',
      'synthobs-tbme-higgs-awareness-unified',
      'synthobs-tbme-metamorphic-octaves',
      'synthobs-tbme-planetary-core-goldilocks',
      'synthobs-tier-c-holographic-wiring-lattices',
      'synthobs-tiny-gateway-language-radar',
      'synthobs-tiny-gateway-rhyming-templates',
      'synthobs-tiny-reality-generation-model',
      'synthobs-topology-of-the-void',
      'synthobs-trgm-gateway-agent-performance',
      'synthobs-trgm-predictive-reality-catalog',
      'synthobs-triadic-nested-hemispheres-99-octave',
      'synthobs-viscosity-of-light',
      'synthobs-wave-node-mathematics',
      'synthobs-y-chromosome-holographic-manifestation',
    ]);
  });

  it('finds suite by id and path', () => {
    expect(findStandaloneSuite('synthio-mri-vs-legacy-perf')?.github).toBe(
      'https://github.com/FractiAI/synthio-mri-vs-legacy-perf',
    );
    expect(findStandaloneSuite('research/synthio-mri-cloud-antenna')?.id).toBe(
      'synthio-mri-cloud-antenna',
    );
  });

  it('rewrites ../research/ suite roots to standalone GitHub', () => {
    expect(standaloneGithubHrefForResearch('../research/synthio-mri-vs-legacy-perf/')).toBe(
      'https://github.com/FractiAI/synthio-mri-vs-legacy-perf/',
    );
    expect(standaloneGithubHrefForResearch('../research/synthio-mri-cloud-antenna/')).toBe(
      'https://github.com/FractiAI/synthio-mri-cloud-antenna/',
    );
  });

  it('rewrites nested research paths to tree URLs', () => {
    expect(standaloneGithubHrefForResearch('../research/synthio-mri-vs-legacy-perf/src/bloch_cpu.mjs')).toBe(
      'https://github.com/FractiAI/synthio-mri-vs-legacy-perf/tree/main/src/bloch_cpu.mjs',
    );
  });
});

describe('normalizeRepoLinksInHtml · standalone Synthio suites', () => {
  it('maps research suite hrefs to FractiAI standalone repos', () => {
    const html =
      '<a href="../research/synthio-mri-vs-legacy-perf/">perf</a>' +
      '<a href="../research/synthio-mri-cloud-antenna/data/empirical_report.json">data</a>';
    const out = normalizeRepoLinksInHtml(html);
    expect(out).toContain('href="https://github.com/FractiAI/synthio-mri-vs-legacy-perf/"');
    expect(out).toContain(
      'href="https://github.com/FractiAI/synthio-mri-cloud-antenna/tree/main/data/empirical_report.json"',
    );
  });
});
