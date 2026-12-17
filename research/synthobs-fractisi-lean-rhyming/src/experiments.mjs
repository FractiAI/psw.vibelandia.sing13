import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  CONFIG_ID,
  DOC_ID,
  HONESTY,
  LEAN_PROJECT,
  LEAN_TOOLCHAIN,
  REGISTRY_ID,
  STUDY_TITLE,
} from './constants.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '../../..');
const LEAN_ROOT = path.join(REPO_ROOT, LEAN_PROJECT);

const THEOREM_NAMES = [
  'decompose_compound',
  'primitive_has_no_constituents',
  'compound_preserves_direct_constituents',
  'resolution_levels_ordered',
  'incompatible_composition_rejected',
  'unresolved_composition_rejected',
  'compatible_composition_constructed',
  'decompose_recovers_constituents',
  'compound_root_id',
  'compatible_recombine_decomposes',
];

function runLakeBuild() {
  const r = spawnSync('lake', ['build'], {
    cwd: LEAN_ROOT,
    encoding: 'utf8',
    shell: true,
  });
  const out = `${r.stdout || ''}${r.stderr || ''}`;
  return {
    exitCode: r.status ?? 1,
    ok: (r.status ?? 1) === 0 && /Build completed successfully/i.test(out),
    outputTail: out.split(/\r?\n/).slice(-20).join('\n'),
  };
}

function countTheoremsInSource() {
  const basic = fs.readFileSync(path.join(LEAN_ROOT, 'FractiSI/Basic.lean'), 'utf8');
  const found = THEOREM_NAMES.filter((name) => new RegExp(`theorem\\s+${name}\\b`).test(basic));
  return { expected: THEOREM_NAMES.length, found: found.length, names: found };
}

export function runAll() {
  const theorems = countTheoremsInSource();
  const build = runLakeBuild();
  const e1 = {
    id: 'E1',
    name: 'Lean toolchain project present',
    pass: fs.existsSync(path.join(LEAN_ROOT, 'lakefile.lean')),
  };
  const e2 = {
    id: 'E2',
    name: 'FRAC-TISI-LEAN-001 Basic.lean present',
    pass: fs.existsSync(path.join(LEAN_ROOT, 'FractiSI/Basic.lean')),
  };
  const e3 = {
    id: 'E3',
    name: `Theorem stubs declared (${theorems.found}/${theorems.expected})`,
    pass: theorems.found === theorems.expected,
    detail: theorems,
  };
  const e4 = {
    id: 'E4',
    name: 'lake build succeeds (compiler-checked)',
    pass: build.ok,
    detail: { exitCode: build.exitCode, outputTail: build.outputTail },
  };
  const e5 = {
    id: 'E5',
    name: 'Incompatible recombination rejected theorem present',
    pass: theorems.names.includes('incompatible_composition_rejected'),
  };
  const e6 = {
    id: 'E6',
    name: 'Compatible recombine decomposes parents theorem present',
    pass: theorems.names.includes('compatible_recombine_decomposes'),
  };
  const e7 = {
    id: 'E7',
    name: 'No Mathlib dependency (lean package self-contained)',
    pass: !/require mathlib/i.test(fs.readFileSync(path.join(LEAN_ROOT, 'lakefile.lean'), 'utf8')),
  };
  const e8 = {
    id: 'E8',
    name: 'Honesty: open obligations documented in README',
    pass: /Still open/i.test(fs.readFileSync(path.join(LEAN_ROOT, 'README.md'), 'utf8')),
  };

  const experiments = [e1, e2, e3, e4, e5, e6, e7, e8];
  const passed = experiments.filter((e) => e.pass).length;
  return {
    configId: CONFIG_ID,
    registryId: REGISTRY_ID,
    docId: DOC_ID,
    title: STUDY_TITLE,
    leanToolchain: LEAN_TOOLCHAIN,
    leanProject: LEAN_PROJECT,
    honesty: HONESTY,
    score: `${passed}/${experiments.length}`,
    allPass: passed === experiments.length,
    verdict:
      build.ok
        ? 'YES — initial Lean 4 formalization compiler-checks; deeper Gateway/registry proofs remain open'
        : 'NO — lake build failed',
    experiments,
    build,
    generatedAt: new Date().toISOString(),
  };
}
