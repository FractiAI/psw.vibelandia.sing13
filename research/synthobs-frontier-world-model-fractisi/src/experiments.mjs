import {
  DOC_ID,
  REGISTRY_ID,
  ENGINE_SHELF_SLOT,
  PRIMARY_HYPOTHESIS,
  HONESTY,
  PHI_EGS,
  DIGITAL_SEED,
  EXPEDITION,
  STUDY_TITLE,
} from './constants.mjs';
import {
  experimentA_memoryReduction,
  experimentB_exactReconstruction,
  experimentC_sharedUpdateCoherence,
} from './world-model.mjs';
import {
  experimentD_mensClubSharedWorldRecognition,
  experimentE_mensClubContinuity,
} from './wired-field-lab.mjs';

export function runAll(seed = DIGITAL_SEED) {
  const A = experimentA_memoryReduction(seed);
  const B = experimentB_exactReconstruction(seed);
  const C = experimentC_sharedUpdateCoherence(seed);
  const D = experimentD_mensClubSharedWorldRecognition(seed);
  const E = experimentE_mensClubContinuity(seed);
  const experiments = [A, B, C, D, E];
  const passed = experiments.filter((e) => e.pass).length;
  const allPass = passed === experiments.length;

  return {
    docId: DOC_ID,
    registryId: REGISTRY_ID,
    engineShelfSlot: ENGINE_SHELF_SLOT,
    expedition: EXPEDITION,
    studyTitle: STUDY_TITLE,
    phiEgs: PHI_EGS,
    seed,
    primaryHypothesis: PRIMARY_HYPOTHESIS,
    honesty: HONESTY,
    experiments,
    summary: {
      passed,
      total: experiments.length,
      allPass,
      elCortez: [A, B, C].every((e) => e.pass),
      mensClub: [D, E].every((e) => e.pass),
      memoryReductionRatio: A.ratio,
      sharedRecognitionRate: D.sharedRate,
      privateRecognitionRate: D.privateRate,
    },
    generatedAt: new Date().toISOString(),
  };
}
