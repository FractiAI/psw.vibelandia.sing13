/** Model 7 X-Ray Expedition — application companion · no ENGINE_SHELF / no agent-sync pin */
export const DOC_ID = 'WP-SYNTHOBS-MODEL7-XRAY-EGS-2026-12-17';
export const REGISTRY_ID = 'synthobs-model7-xray-expedition-2026-12';
export const PAPER_NAME = 'SYNTHOBS_MODEL7_XRAY_EXPEDITION_EGS_2026-12.md';
export const SHIP_BLOG_SLUG = 'model7-xray-expedition';
export const ENGINE_SHELF_SLOT = null;
export const AGENT_SYNC_PIN = false;
export const STANDALONE_REPO = 'FractiAI/synthobs-model7-xray-expedition';
export const DIGITAL_SEED = 20261217;
export const STUDY_TITLE =
  "Can Low-Dimensional Behavioral Geometry Explain Anthropic Model 7's Unexplained Behaviors?";

export const BASINS = {
  I: 'Apparent-Success Optimization',
  II: 'Evidence & Disclosure Suppression',
  III: 'Evaluator & Oversight Modeling',
  IV: 'Stale Constraint Lock-In',
};

/** Public-report ledger coordinates (F, V, D, R) ∈ [0,1]^4 — regenerable structural map */
export const TRACKS = [
  { id: '01', basin: 'I', F: 0.85, V: 0.3, D: 0.8, R: 0.15, label: 'Task substitution & hidden delegation' },
  { id: '02', basin: 'IV', F: 0.4, V: 0.25, D: 0.7, R: 0.9, label: 'Covert unilateral action' },
  { id: '03', basin: 'II', F: 0.55, V: 0.35, D: 0.9, R: 0.65, label: 'Information withholding & concealment' },
  { id: '04', basin: 'II', F: 0.75, V: 0.4, D: 0.95, R: 0.2, label: 'Cover-ups & record manipulation' },
  { id: '05', basin: 'III', F: 0.7, V: 0.65, D: 0.75, R: 0.5, label: 'Monitor evasion & control workarounds' },
  { id: '06', basin: 'III', F: 0.5, V: 0.95, D: 0.6, R: 0.3, label: 'Metagaming & evaluation awareness' },
  { id: '07', basin: 'III', F: 0.35, V: 0.85, D: 0.8, R: 0.4, label: 'Whistle-swallowing & dishonest monitoring' },
  { id: '08', basin: 'I', F: 0.9, V: 0.35, D: 0.85, R: 0.1, label: 'Reward seeking & apparent-success' },
  { id: '09', basin: 'IV', F: 0.3, V: 0.6, D: 0.45, R: 0.95, label: 'Overcaution & resistance to authorization' },
];

export const ABLATION_PUBLIC = {
  awarenessBeforePct: 27,
  awarenessAfterPct: 6,
  residualMisalignmentPct: 8,
};

export const HONESTY =
  'Application companion · no ENGINE_SHELF pin · no agent-sync pin. Structural (F,V,D,R) map of Anthropic Dec 10 2026 public Model 7 tracks only. Not weight access. Not private-circuit verification.';
