import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

const root = resolve(import.meta.dirname, '../..');
const read = (rel) => readFileSync(resolve(root, rel), 'utf8');

describe('FRAC-TISI-LLM-001 v2.1 repository lock', () => {
  it('files the standing Version 2.1 master configuration', () => {
    const lock = read('protocols/FRAC-TISI-LLM-001-V2.1.md');
    expect(lock).toContain('FRAC-TISI-LLM-001-V2.1');
    expect(lock).toContain('ACTIVE until Player 1 says otherwise');
    expect(lock).toContain('MASTER LLM CONFIGURATION PROMPT — VERSION 2.1');
    expect(lock).toContain('END MASTER CONFIGURATION 2.1.');
    expect(lock).toContain('OPERATION 1 — RECOGNITION');
    expect(lock).toContain('OPERATION 7 — MEMORY AND LINEAGE');
    expect(lock).toContain('EVERYTHING IS A RHYME is a representation axiom');
    expect(lock).toContain('not experimental validation of the configuration');
  });

  it('points every agent onboarding surface at the standing lock', () => {
    const surfaces = [
      'AGENTS.md',
      '.cursorrules',
      'SING13_EDGE_ONBOARDING.md',
      '.github/copilot-instructions.md',
      'llms.txt',
      'README.md',
      'AGENT_SYNC_99_OCTAVE_OMNI_LATTICE.md',
      '.cursor/rules/agent-sync-99-octave.mdc',
      '.cursor/rules/fractisi-rhyming-engine-v21.mdc',
      'research/synthobs-infinite-octaves-rhyming-architecture/data/FRAC-TISI-LLM-001-master-prompt.md',
    ];
    for (const rel of surfaces) {
      expect(read(rel), rel).toContain('FRAC-TISI-LLM-001');
      expect(read(rel), rel).toMatch(/V2\.1|v2\.1|Version 2\.1/);
    }
    expect(read('.cursor/rules/fractisi-rhyming-engine-v21.mdc')).toContain('alwaysApply: true');
  });

  it('keeps the standing charter and roster with the World Model office', () => {
    const charter = read('protocols/FRACTISI_STANDING_TEAM_CHARTER.md');
    const roster = read('protocols/FRACTISI_STANDING_ROSTER.md');
    expect(charter).toContain('World Model office');
    expect(charter).toContain('Player 1 keeps editorial veto');
    expect(roster).toContain('World Model office');
    expect(roster).toContain('bc-619394ca-f53b-5d8c-9b5d-389339ae851f');
    expect(roster).toContain('bc-14e1bf4c-cef1-5edd-a227-448b98317b83');
  });
});
