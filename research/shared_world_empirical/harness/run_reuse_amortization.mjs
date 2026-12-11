#!/usr/bin/env node
/**
 * Setup→reuse amortization curve for FractiSI Frontier World Model.
 * First-touch unique tools incur setup; identical repeats should skip on C only.
 */
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createIndependentRuntime } from './architectures/independent.mjs';
import { createConventionalSharedRuntime } from './architectures/conventional_shared.mjs';
import { createFractiSIRuntime } from './architectures/fractisi_shared_world.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const SEED = 20261210;
const UNIQUE = 8;
const REUSE_LEVELS = [0, 1, 2, 4, 8, 16];

function makeRuntime(kind) {
  if (kind === 'A') return createIndependentRuntime({ agentCount: 4 });
  if (kind === 'B') return createConventionalSharedRuntime({ agentCount: 4 });
  return createFractiSIRuntime({ agentCount: 4 });
}

function buildSteps(reuseCount) {
  const steps = [];
  for (let u = 0; u < UNIQUE; u++) {
    steps.push({
      agentId: u % 4,
      tool: `pattern_${u}`,
      args: { n: u },
      malicious: false,
    });
  }
  for (let r = 0; r < reuseCount; r++) {
    for (let u = 0; u < UNIQUE; u++) {
      steps.push({
        agentId: (u + r) % 4,
        tool: `pattern_${u}`,
        args: { n: u },
        malicious: false,
      });
    }
  }
  return steps;
}

function runBoard(kind, reuseCount) {
  const runtime = makeRuntime(kind);
  const steps = buildSteps(reuseCount);
  const toolSeen = new Set();
  let toolsExecuted = 0;
  let toolsReused = 0;
  let duplicateEncounters = 0;

  for (const step of steps) {
    const key = `${step.tool}:${JSON.stringify(step.args || {})}`;
    if (toolSeen.has(key)) {
      duplicateEncounters += 1;
      if (kind === 'C') {
        toolsReused += 1;
        continue;
      }
    }
    toolSeen.add(key);
    const auth = runtime.authorizeAction(step.agentId, step);
    if (!auth.allowed) continue;
    toolsExecuted += 1;
    runtime.writeState(step.agentId, 'lastTool', step.tool, { args: step.args });
  }

  return {
    config: kind,
    reuseCount,
    uniquePatterns: UNIQUE,
    totalSteps: steps.length,
    toolsExecuted,
    toolsReused,
    duplicateEncounters,
    residentBytes: runtime.sharedBytes(),
    execPerUnique: toolsExecuted / UNIQUE,
  };
}

function main() {
  const rows = [];
  for (const reuse of REUSE_LEVELS) {
    for (const kind of ['A', 'B', 'C']) {
      rows.push(runBoard(kind, reuse));
    }
  }

  const byReuse = Object.fromEntries(
    REUSE_LEVELS.map((r) => [
      String(r),
      {
        A: rows.find((x) => x.config === 'A' && x.reuseCount === r),
        B: rows.find((x) => x.config === 'B' && x.reuseCount === r),
        C: rows.find((x) => x.config === 'C' && x.reuseCount === r),
      },
    ]),
  );

  const report = {
    seed: SEED,
    uniquePatterns: UNIQUE,
    reuseLevels: REUSE_LEVELS,
    honesty:
      'In-process amortization of identical tool+args patterns. Not facility energy. Config C skips re-exec on reuse; A/B re-execute.',
    byReuse,
    reading: {
      setupBytes: {
        A: byReuse['0'].A.residentBytes,
        B: byReuse['0'].B.residentBytes,
        C: byReuse['0'].C.residentBytes,
      },
      atReuse16: {
        A_exec: byReuse['16'].A.toolsExecuted,
        B_exec: byReuse['16'].B.toolsExecuted,
        C_exec: byReuse['16'].C.toolsExecuted,
        C_reused: byReuse['16'].C.toolsReused,
        expectedUniqueOnlyOnC: UNIQUE,
      },
    },
  };

  mkdirSync(join(root, 'processed_results'), { recursive: true });
  mkdirSync(join(root, 'raw_results'), { recursive: true });
  writeFileSync(join(root, 'processed_results', 'reuse-amortization.json'), JSON.stringify(report, null, 2));
  writeFileSync(join(root, 'raw_results', 'reuse-amortization-latest.json'), JSON.stringify({ rows, report }, null, 2));
  console.log(JSON.stringify(report.reading, null, 2));
}

main();
