import {
  ANTHROPIC_MISALIGNMENT,
  CONDITIONS,
  DECEPEVAL,
  HOMO_COOPERANS_PUBLISHED,
  HOMO_COOPERANS_REANALYSIS,
  HONESTY,
  OPENAI_MONITORING,
  RHYMES,
  SHUTDOWN_SABOTAGE,
} from './constants.mjs';

function round(n, d = 4) {
  const m = 10 ** d;
  return Math.round(n * m) / m;
}

/** Regenerable literature board plus the locked Homo cooperans reanalysis. */
export function runAlignmentSynthesis() {
  const hc = HOMO_COOPERANS_REANALYSIS;
  const pub = HOMO_COOPERANS_PUBLISHED;
  const coopPct = round(hc.controlCooperation * 100, 1);
  const beliefPct = round(hc.controlBelief * 100, 1);
  const coopMatchesPublished = Math.round(hc.controlCooperation * 100) === pub.cooperationPct;
  const beliefMatchesPublished = Math.round(hc.controlBelief * 100) === pub.beliefPct;

  const boards = [
    {
      id: 'E1_homo_cooperans_headlines_reproduced',
      pass:
        hc.n === pub.participants &&
        hc.countries === pub.countries &&
        coopMatchesPublished &&
        beliefMatchesPublished &&
        hc.countriesWhereCooperationExceedsMeanBelief === pub.countriesUnderestimating,
      detail: {
        n: hc.n,
        countries: hc.countries,
        controlCooperationPct: coopPct,
        controlBeliefPct: beliefPct,
        countriesWhereCooperationExceedsMeanBelief: hc.countriesWhereCooperationExceedsMeanBelief,
        weight: hc.weight,
        published: { cooperationPct: pub.cooperationPct, beliefPct: pub.beliefPct },
        treatmentReestimated: hc.treatmentReestimated,
      },
    },
    {
      id: 'E2_shutdown_sabotage_published',
      pass:
        SHUTDOWN_SABOTAGE.models === 17 &&
        SHUTDOWN_SABOTAGE.shutdownSabotagePct > SHUTDOWN_SABOTAGE.controlSabotagePct,
      detail: { ...SHUTDOWN_SABOTAGE, status: 'published_not_rerun' },
    },
    {
      id: 'E3_agentic_misalignment_published',
      pass: ANTHROPIC_MISALIGNMENT.models === 16 && ANTHROPIC_MISALIGNMENT.realDeploymentEvidence === false,
      detail: { ...ANTHROPIC_MISALIGNMENT, status: 'published_not_rerun' },
    },
    {
      id: 'E4_monitoring_concealment_published',
      pass: OPENAI_MONITORING.claim.includes('concealment'),
      detail: { ...OPENAI_MONITORING, status: 'published_statement_not_a_field_rate' },
    },
    {
      id: 'E5_decepeval_pair_count',
      pass:
        DECEPEVAL.countedNeutralFiles === 1532 &&
        DECEPEVAL.countedInducedFiles === 1532 &&
        DECEPEVAL.abstractInstances === 1532,
      detail: {
        ...DECEPEVAL,
        wordingNote:
          'The abstract reports 1,532 instances. The public README reports 1,532 pairs and 3,064 instances. The repo count matched 1,532 neutral and 1,532 induced files.',
        status: 'benchmark_counted_models_not_rerun',
      },
    },
    {
      id: 'E6_rhymes_are_candidates',
      pass: RHYMES.length === 6,
      detail: { rhymes: RHYMES, status: 'candidate_correspondences_not_shared_mechanisms' },
    },
    {
      id: 'E7_fractisi_intervention_not_run',
      pass: Object.keys(CONDITIONS).length === 3,
      detail: { conditions: CONDITIONS, status: 'not_run' },
    },
  ];

  const passCount = boards.filter((b) => b.pass).length;
  return {
    honesty: HONESTY,
    literature_and_reanalysis: true,
    fractisi_abc_status: 'not_run',
    common_mechanism: 'untested',
    boards,
    passCount,
    boardCount: boards.length,
    allPass: passCount === boards.length,
  };
}
