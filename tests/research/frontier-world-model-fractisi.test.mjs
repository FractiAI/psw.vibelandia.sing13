import { describe, expect, it } from 'vitest';
import { runAll } from '../../research/synthobs-frontier-world-model-fractisi/src/experiments.mjs';
import { ENGINE_SHELF_SLOT, REGISTRY_ID } from '../../research/synthobs-frontier-world-model-fractisi/src/constants.mjs';
import { ENGINE_SHELF } from '../../lib/infinite-octave-engine-shelf.mjs';

describe('frontier-world-model-fractisi', () => {
  it('passes dual-lab suite A–E and pins ENGINE_SHELF #56', () => {
    const report = runAll();
    expect(report.summary.allPass).toBe(true);
    expect(report.summary.passed).toBe(5);
    expect(report.summary.memoryReductionRatio).toBeGreaterThanOrEqual(0.5);
    expect(ENGINE_SHELF_SLOT).toBe(56);
    const pin = ENGINE_SHELF.find((e) => e.order === 56);
    expect(pin?.registryId).toBe(REGISTRY_ID);
  });
});
