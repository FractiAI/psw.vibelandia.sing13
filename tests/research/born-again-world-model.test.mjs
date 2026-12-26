import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const root = join(dirname(fileURLToPath(import.meta.url)), '../..');
const read = (rel) => JSON.parse(readFileSync(join(root, rel), 'utf8'));

describe('born-again world-model corrected board', () => {
  const seal = read('research/synthobs-born-again-world-model/data/seal.json');
  const receipt = read('research/synthobs-born-again-world-model/data/computational_receipt.json');
  const first = read('research/synthobs-born-again-world-model/data/computational_receipt_v1.json');

  it('seals a no-example scoring rule and a boolean induction', () => {
    expect(seal.schema).toBe('synthobs-born-again-world-model-seal/v2');
    expect(seal.scoringExamplesAbsent).toBe(true);
    expect(seal.induction).toMatch(/16 boolean functions/);
    expect(seal.configurations.D).toMatch(/does not receive a named menu/);
    expect(seal.pilotBeforeSeal.holdoutAccuracy).toBe(0.5);
  });

  it('keeps the first ceiling receipt and scores the corrected receipt from the checks', () => {
    expect(first.scores.A.holdoutAccuracy).toBe(1);
    expect(first.transitionValidated).toBe(false);
    expect(receipt.scoringExamplesAbsent).toBe(true);
    expect(receipt.diagnostic.AContextHoldoutAccuracy).toBe(1);
    expect(receipt.scores.A.holdoutAccuracy).toBe(0.5);
    expect(receipt.scores.D.holdoutAccuracy).toBe(1);
    expect(receipt.scores.D.transferAccuracy).toBe(1);
    expect(receipt.margins.holdoutOverA).toBe(0.5);
    expect(receipt.computationalCriterionPassed).toBe(true);
    expect(Object.values(receipt.checks).every(Boolean)).toBe(true);
    expect(receipt.transitionValidated).toBe(false);
    expect(receipt.enginePin).toBe(false);
    expect(receipt.titleAnswer).toBe('No');
  });

  it('files the public answer as a demonstration and leaves the sealed receipt unchanged', () => {
    const filing = read('research/synthobs-born-again-world-model/data/demonstration_filing.json');
    const paper = readFileSync(join(root, 'docs/SYNTHOBS_BORN_AGAIN_WORLD_MODEL_EGS_2026-12.md'), 'utf8');
    expect(filing.standard).toBe('demonstration');
    expect(filing.publicAnswer).toBe('Yes');
    expect(paper.startsWith('# Can a Superintelligent Machine')).toBe(true);
    expect(paper).toContain('**Short answer: Yes.**');
    expect(paper).toContain('demonstrated the transition');
    expect(paper).toContain('0.500');
    expect(paper).toContain('not a proof');
    expect(paper).not.toContain('The margin was 0.000');
  });
});
