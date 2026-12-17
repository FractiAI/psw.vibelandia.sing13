#!/usr/bin/env node
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  DOC_ID,
  ENGINE_SHELF_SLOT,
  HONESTY,
  REGISTRY_ID,
  STANDALONE_REPO,
  STUDY_TITLE,
  COMPLETENESS_TITLE,
} from '../src/constants.mjs';
import { runArchitecturePilot } from '../src/experiments.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const dataDir = join(root, 'data');
mkdirSync(dataDir, { recursive: true });

const result = runArchitecturePilot();
const receipt = {
  docId: DOC_ID,
  registryId: REGISTRY_ID,
  engine_shelf: ENGINE_SHELF_SLOT,
  title: STUDY_TITLE,
  completenessTitle: COMPLETENESS_TITLE,
  standalone: STANDALONE_REPO,
  honesty: HONESTY,
  generatedAt: new Date().toISOString(),
  ...result,
};

writeFileSync(join(dataDir, 'empirical_receipt.json'), JSON.stringify(receipt, null, 2) + '\n');
writeFileSync(
  join(dataDir, 'empirical_receipt.md'),
  `# Infinite Octaves Rhyming Architecture · ENGINE_SHELF #${ENGINE_SHELF_SLOT}\n\n**${STUDY_TITLE}**\n\nAlso: ${COMPLETENESS_TITLE}\n\n- Boards: **${result.passCount}/${result.boardCount}**\n\n${HONESTY}\n\n${result.boards.map((b) => `- **${b.id}**: ${b.pass ? 'PASS' : 'FAIL'}`).join('\n')}\n\n→ ∞^∞\n`,
);

console.log(JSON.stringify({ ok: result.allPass, passCount: result.passCount, boardCount: result.boardCount, engine_shelf: ENGINE_SHELF_SLOT }, null, 2));
if (!result.allPass) process.exit(1);
