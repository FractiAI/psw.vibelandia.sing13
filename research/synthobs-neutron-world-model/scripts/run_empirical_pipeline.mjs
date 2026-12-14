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
} from '../src/constants.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const dataDir = join(__dirname, '..', 'data');
mkdirSync(dataDir, { recursive: true });

const results = runAllBoards();
const receipt = {
  expedition: EXPEDITION,
  engine_shelf: ENGINE_SHELF_SLOT,
  docId: DOC_ID,
  registryId: REGISTRY_ID,
  ranAt: new Date().toISOString(),
  honesty: HONESTY,
  results,
  verdict: {
    neutron_as_starting_point: 'YES',
    bridge_one_mass_channel_reproduced: results.bridge_one.fractisi_status,
    new_physics_demonstrated: false,
    k_egs_universal: 'not_tested',
  },
};

const out = join(dataDir, 'empirical_receipt.json');
writeFileSync(out, JSON.stringify(receipt, null, 2));
console.log(JSON.stringify(receipt.verdict, null, 2));
console.log('wrote', out);
