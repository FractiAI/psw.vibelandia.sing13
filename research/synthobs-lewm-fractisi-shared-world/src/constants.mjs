/** LeWM × FractiSI shared-world experiment constants. Application companion — not ENGINE_SHELF. */

export const SEED = 20261213;
export const RUNS = 5;
export const AGENT_COUNT = 3;
export const PLAN_HORIZON = 8;

export const DOC_ID = 'WP-SYNTHOBS-LEWM-FRACTISI-SHARED-WORLD-2026-12-13';
export const REGISTRY_ID = 'synthobs-lewm-fractisi-shared-world-2026-12';

export const EXTERNAL = {
  lewmPaper: 'https://arxiv.org/abs/2603.19312',
  lewmCode: 'https://github.com/lucas-maes/le-wm',
  lewmSite: 'https://le-wm.github.io/',
  vjepa2: 'https://github.com/facebookresearch/vjepa2',
  hemac: 'https://github.com/uoe-agents/HeMAC',
  lecunTalk: 'https://youtu.be/72Xj8k5WQX4?si=bNdamMch__a-Vmnc',
};

/** Honesty: default predictor is LeWM-shaped fixture, not Meta/AMI checkpoints. */
export const PREDICTOR_MODE = {
  fixture: 'lewm_shaped_fixture_v1',
  pythonBridge: 'lewm_python_bridge', // optional; not required for CI
};
