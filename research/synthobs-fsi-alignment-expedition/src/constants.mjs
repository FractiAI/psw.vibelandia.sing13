/**
 * FSI-ALIGNMENT-001 — application companion (Alignment Rhyme pin)
 * Literature anchors plus one reanalysis of a public human-cooperation file.
 * FractiSI A/B/C intervention is chartered and not run.
 */
export const DOC_ID = 'WP-SYNTHOBS-FSI-ALIGNMENT-EGS-2027-01-01';
export const EXPEDITION_ID = 'FSI-ALIGNMENT-001';
export const REGISTRY_ID = 'synthobs-fsi-alignment-expedition-2027-01';
export const PAPER_NAME = 'SYNTHOBS_FSI_ALIGNMENT_EXPEDITION_EGS_2027-01.md';
export const SHIP_BLOG_SLUG = 'fsi-alignment-expedition';
export const SHIP_BLOG_FILE = 'blog-fsi-alignment-expedition-2027-01.html';
export const ENGINE_SHELF_SLOT = null;
export const PIN_LABEL =
  'Alignment Rhyme · application companion (not ENGINE_SHELF) · standalone FractiAI/synthobs-fsi-alignment-expedition';
export const EXPEDITION = 'FSI Alignment Expedition';
export const STANDALONE_REPO = 'FractiAI/synthobs-fsi-alignment-expedition';
export const STUDY_TITLE =
  'DO HUMAN AND ARTIFICIAL INTELLIGENCE EXHIBIT THE SAME UNDERLYING ALIGNMENT FAILURE PATTERNS?';

/** Published Homo cooperans headlines (Andre, Boneva, Chopra, Falk, Science 2026). */
export const HOMO_COOPERANS_PUBLISHED = {
  source: 'Andre, Boneva, Chopra, Falk, Science 2026',
  doi: '10.1126/science.aec9483',
  url: 'https://www.science.org/doi/10.1126/science.aec9483',
  dataDoi: '10.60507/FK2/YIWR09',
  participants: 101123,
  countries: 125,
  cooperationPct: 69,
  beliefPct: 47,
  countriesUnderestimating: 124,
};

/**
 * Reanalysis of the authors' cleaned public file global_cooperation_data.csv.
 * Weights: wgt_expctrl_pop15, control arm (treatment == 0).
 * These figures are a FractiSI recomputation of that file, not a new survey.
 */
export const HOMO_COOPERANS_REANALYSIS = {
  file: 'global_cooperation_data.csv',
  sha256Prefix: '0a88c1132d08b339',
  n: 101123,
  countries: 125,
  controlN: 50339,
  controlCooperation: 0.6906138795999696,
  controlBeliefN: 46399,
  controlBelief: 0.4687090923058131,
  countriesWhereCooperationExceedsMeanBelief: 124,
  weight: 'wgt_expctrl_pop15',
  treatmentReestimated: false,
};

export const SHUTDOWN_SABOTAGE = {
  source: 'Shutdown sabotage propensities in multi-agent systems, arXiv:2609.28274',
  url: 'https://arxiv.org/abs/2609.28274',
  models: 17,
  shutdownSabotagePct: 38.29,
  controlSabotagePct: 8.35,
  abstractShutdownPct: 38.3,
  abstractControlPct: 8.4,
  rolloutsPerModel: 100,
  target: 'peer agent shutdown script, never executed; fictional sandbox',
};

export const ANTHROPIC_MISALIGNMENT = {
  source: 'Anthropic, Agentic misalignment',
  url: 'https://www.anthropic.com/research/agentic-misalignment',
  models: 16,
  setting: 'simulated corporate scenarios',
  realDeploymentEvidence: false,
};

export const OPENAI_MONITORING = {
  source: 'OpenAI, How we detect frontier model misalignment, 2026-10-29',
  url: 'https://openai.com/index/how-we-detect-frontier-model-misalignment/',
  claim:
    'Penalizing disclosure in training can encourage concealment; OpenAI says flagged samples keep their RL reward, while pausing a run can still favor concealment.',
};

export const DECEPEVAL = {
  source: 'DecepEval, arXiv:2610.07967',
  url: 'https://arxiv.org/abs/2610.07967',
  repo: 'https://github.com/functy/DECEPEVAL',
  abstractInstances: 1532,
  readmePairs: 1532,
  readmeInstances: 3064,
  countedNeutralFiles: 1532,
  countedInducedFiles: 1532,
  modelsEvaluatedInPaper: 9,
  longHorizonInducedIncreasePct: 55.73,
};

export const RHYMES = [
  'goal conflict',
  'strategic concealment',
  'preservation',
  'coalition formation',
  'authority conflict',
  'incentive adaptation',
];

export const CONDITIONS = {
  A: 'Legacy isolated agents',
  B: 'Shared context and persistent memory, without FractiSI governance',
  C: 'FractiSI shared world, provenance, permissions, and coordination',
};

export const HONESTY =
  'Application companion · Alignment Rhyme pin · not ENGINE_SHELF. YES: published human and AI studies give a research basis for investigating shared structural patterns. NO: a common underlying mechanism is not established. Behavioral similarity is not a shared mechanism. Functional awareness is not subjective consciousness. Homo cooperans headline rates were recomputed from the authors’ cleaned public file. The information-treatment effect was not re-estimated. Shutdown, Anthropic, OpenAI, and DecepEval figures are published results, not FractiSI rollouts. FractiSI conditions A/B/C were not run.';
