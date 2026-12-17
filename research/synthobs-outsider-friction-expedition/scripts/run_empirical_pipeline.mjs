#!/usr/bin/env node
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  DOC_ID,
  EXPEDITION,
  EXPEDITION_ID,
  HONESTY,
  PIN_LABEL,
  REGISTRY_ID,
  STANDALONE_REPO,
  STUDY_TITLE,
} from '../src/constants.mjs';
import { runLiteratureSynthesis } from '../src/experiments.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const dataDir = join(root, 'data');
mkdirSync(dataDir, { recursive: true });

const result = runLiteratureSynthesis();
const receipt = {
  docId: DOC_ID,
  expeditionId: EXPEDITION_ID,
  registryId: REGISTRY_ID,
  expedition: EXPEDITION,
  title: STUDY_TITLE,
  pin: PIN_LABEL,
  standalone: STANDALONE_REPO,
  honesty: HONESTY,
  engine_shelf: null,
  generatedAt: new Date().toISOString(),
  ...result,
};

const jsonPath = join(dataDir, 'empirical_receipt.json');
writeFileSync(jsonPath, JSON.stringify(receipt, null, 2) + '\n');

const md = `# Outsider Friction Expedition · Empirical receipt

**${STUDY_TITLE}**

- Doc: \`${DOC_ID}\` · \`${EXPEDITION_ID}\`
- Pin: ${PIN_LABEL}
- Literature boards: **${result.passCount}/${result.boardCount}** pass
- FractiSI A–D controlled discovery/filtering: **${result.fractisi_abcd_status}**

## Honesty

${HONESTY}

## Boards

${result.boards
  .map((b) => `- **${b.id}**: ${b.pass ? 'PASS' : 'FAIL'} — \`${JSON.stringify(b.detail)}\``)
  .join('\n')}

→ ∞^∞
`;
writeFileSync(join(dataDir, 'empirical_receipt.md'), md);

console.log(
  JSON.stringify(
    {
      ok: result.allPass,
      passCount: result.passCount,
      boardCount: result.boardCount,
      fractisi_abcd_status: result.fractisi_abcd_status,
      jsonPath,
    },
    null,
    2,
  ),
);

if (!result.allPass) process.exit(1);
