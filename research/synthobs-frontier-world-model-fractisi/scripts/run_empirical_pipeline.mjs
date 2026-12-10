#!/usr/bin/env node
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { runAll } from '../src/experiments.mjs';
import { DIGITAL_SEED } from '../src/constants.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const dataDir = join(root, 'data');
const resultsDir = join(root, 'results');

mkdirSync(dataDir, { recursive: true });
mkdirSync(resultsDir, { recursive: true });

const report = runAll(DIGITAL_SEED);
const stamp = report.generatedAt.replace(/[:.]/g, '-');
const latest = join(dataDir, 'latest-report.json');
const stamped = join(dataDir, `report-${stamp}.json`);
const summaryMd = join(resultsDir, 'SUMMARY.md');

writeFileSync(latest, JSON.stringify(report, null, 2));
writeFileSync(stamped, JSON.stringify(report, null, 2));

const lines = [
  `# Frontier World Model · Empirical Summary`,
  ``,
  `- Doc: \`${report.docId}\``,
  `- Engine shelf: #${report.engineShelfSlot}`,
  `- Seed: ${report.seed}`,
  `- Passed: **${report.summary.passed}/${report.summary.total}** (${report.summary.allPass ? 'ALL PASS' : 'FAIL'})`,
  `- El Cortez computational: ${report.summary.elCortez ? 'PASS' : 'FAIL'}`,
  `- Men’s Club Soft Story field: ${report.summary.mensClub ? 'PASS' : 'FAIL'}`,
  `- Memory reduction vs private multi-agent: **${(report.summary.memoryReductionRatio * 100).toFixed(1)}%**`,
  `- Shared recognition: **${(report.summary.sharedRecognitionRate * 100).toFixed(0)}%** · private: **${(report.summary.privateRecognitionRate * 100).toFixed(0)}%**`,
  ``,
  `## Experiments`,
  ...report.experiments.map(
    (e) =>
      `- **${e.id}** (${e.lab}): ${e.pass ? 'PASS' : 'FAIL'} — ${e.title}${e.interpretation ? ` — ${e.interpretation}` : ''}`,
  ),
  ``,
  `## Honesty`,
  report.honesty,
  ``,
];
writeFileSync(summaryMd, lines.join('\n'));

console.log(JSON.stringify(report.summary, null, 2));
console.log(`Wrote ${latest}`);
console.log(`Wrote ${summaryMd}`);
process.exit(report.summary.allPass ? 0 : 1);
