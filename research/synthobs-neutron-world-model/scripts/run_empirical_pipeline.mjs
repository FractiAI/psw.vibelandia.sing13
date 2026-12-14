#!/usr/bin/env node
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { runAllBoards } from '../src/experiments.mjs';
import {
  DOC_ID,
  REGISTRY_ID,
  ENGINE_SHELF_SLOT,
  EXPEDITION,
  HONESTY,
  STUDY_TITLE,
} from '../src/constants.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const dataDir = join(__dirname, '..', 'data');
mkdirSync(dataDir, { recursive: true });

const results = runAllBoards();
const receipt = {
  expedition: EXPEDITION,
  title: STUDY_TITLE,
  engine_shelf: ENGINE_SHELF_SLOT,
  docId: DOC_ID,
  registryId: REGISTRY_ID,
  ranAt: new Date().toISOString(),
  honesty: HONESTY,
  results,
  verdict: results.scoreboard,
};

const out = join(dataDir, 'empirical_receipt.json');
writeFileSync(out, JSON.stringify(receipt, null, 2));
console.log(JSON.stringify(receipt.verdict, null, 2));
console.log('wrote', out);
