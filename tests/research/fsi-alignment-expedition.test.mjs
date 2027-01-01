import { describe, expect, it } from 'vitest';
import { runAlignmentSynthesis } from '../../research/synthobs-fsi-alignment-expedition/src/experiments.mjs';
import {
  HOMO_COOPERANS_REANALYSIS,
  PIN_LABEL,
} from '../../research/synthobs-fsi-alignment-expedition/src/constants.mjs';

describe('FSI alignment expedition receipt', () => {
  it('reproduces the locked Homo cooperans headlines and leaves the intervention unrun', () => {
    const result = runAlignmentSynthesis();
    expect(result.allPass).toBe(true);
    expect(result.fractisi_abc_status).toBe('not_run');
    expect(result.common_mechanism).toBe('untested');
    expect(Math.round(HOMO_COOPERANS_REANALYSIS.controlCooperation * 100)).toBe(69);
    expect(Math.round(HOMO_COOPERANS_REANALYSIS.controlBelief * 100)).toBe(47);
    expect(HOMO_COOPERANS_REANALYSIS.treatmentReestimated).toBe(false);
    expect(PIN_LABEL).toContain('not ENGINE_SHELF');
  });
});
