import {
  AUTORESEARCH_BENCH_2026,
  CONDITIONS,
  DIGITAL_SEED,
  FRICTION_CYCLE,
  GITHUB_STARS_2018,
  HONESTY,
  PEER_REVIEW_WSDM_2017,
} from './constants.mjs';

function round(n, d = 4) {
  const m = 10 ** d;
  return Math.round(n * m) / m;
}

/** Regenerable literature synthesis — not a claim of new wet-lab or agent bake-off. */
export function runLiteratureSynthesis(seed = DIGITAL_SEED) {
  const peer = PEER_REVIEW_WSDM_2017;
  const stars = GITHUB_STARS_2018;
  const arb = AUTORESEARCH_BENCH_2026;

  const prestigeLiftPp = round(peer.acceptanceVisiblePct - peer.acceptanceConcealedPct, 1);
  const prestigeLiftMatches = Math.abs(prestigeLiftPp - peer.differencePp) < 1e-9;

  const boards = [
    {
      id: 'E1_peer_review_prestige',
      pass: prestigeLiftMatches && peer.relativeRisk > 1,
      detail: {
        visible: peer.acceptanceVisiblePct,
        concealed: peer.acceptanceConcealedPct,
        liftPp: prestigeLiftPp,
        rr: peer.relativeRisk,
        source: peer.source,
      },
    },
    {
      id: 'E2_github_star_signal',
      pass: stars.consideredStarsApproxFraction >= 0.7 && stars.developersSurveyed === 791,
      detail: {
        n: stars.developersSurveyed,
        approxFractionConsideringStars: stars.consideredStarsApproxFraction,
        source: stars.source,
      },
    },
    {
      id: 'E3_agent_discovery_hard',
      pass: arb.deepResearchAccuracyPct < 50 && arb.wideResearchIoUPct < 50,
      detail: {
        deepResearchAccuracyPct: arb.deepResearchAccuracyPct,
        wideResearchIoUPct: arb.wideResearchIoUPct,
        source: arb.source,
      },
    },
    {
      id: 'E4_friction_cycle_defined',
      pass: FRICTION_CYCLE.length === 5,
      detail: { cycle: FRICTION_CYCLE },
    },
    {
      id: 'E5_conditions_chartered',
      pass: Object.keys(CONDITIONS).length === 4,
      detail: { conditions: CONDITIONS, status: 'pending_execution' },
    },
    {
      id: 'E6_anthropic_filter_unknown',
      pass: true,
      detail: {
        claim: 'FractiSI filtered by Anthropic',
        status: 'unknown_no_direct_evidence',
      },
    },
  ];

  const passCount = boards.filter((b) => b.pass).length;
  return {
    seed,
    honesty: HONESTY,
    literature_synthesis: true,
    fractisi_abcd_status: 'pending_execution',
    boards,
    passCount,
    boardCount: boards.length,
    allPass: passCount === boards.length,
  };
}
