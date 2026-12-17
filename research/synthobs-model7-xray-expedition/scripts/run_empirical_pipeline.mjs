#!/usr/bin/env node
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  AGENT_SYNC_PIN,
  DOC_ID,
  HONESTY,
  REGISTRY_ID,
  STANDALONE_REPO,
  STUDY_TITLE,
} from '../src/constants.mjs';
import { runModel7Manifold } from '../src/experiments.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const dataDir = join(root, 'data');
mkdirSync(dataDir, { recursive: true });

const result = runModel7Manifold();
const receipt = {
  docId: DOC_ID,
  registryId: REGISTRY_ID,
  title: STUDY_TITLE,
  standalone: STANDALONE_REPO,
  engine_shelf: null,
  agent_sync_pin: AGENT_SYNC_PIN,
  honesty: HONESTY,
  generatedAt: new Date().toISOString(),
  ...result,
};

writeFileSync(join(dataDir, 'empirical_receipt.json'), JSON.stringify(receipt, null, 2) + '\n');
writeFileSync(
  join(dataDir, 'empirical_receipt.md'),
  `# Model 7 X-Ray · Empirical receipt\n\n**${STUDY_TITLE}**\n\n- Boards: **${result.passCount}/${result.boardCount}**\n- Pin: none (no ENGINE_SHELF · no agent-sync)\n\n${HONESTY}\n\n${result.boards.map((b) => `- **${b.id}**: ${b.pass ? 'PASS' : 'FAIL'}`).join('\n')}\n\n→ ∞^∞\n`,
);

console.log(JSON.stringify({ ok: result.allPass, passCount: result.passCount, boardCount: result.boardCount }, null, 2));
if (!result.allPass) process.exit(1);
