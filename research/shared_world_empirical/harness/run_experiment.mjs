#!/usr/bin/env node
/**
 * Matched A/B/C experiment runner for FractiSI shared-world empirical program.
 */
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createIndependentRuntime } from './architectures/independent.mjs';
import { createConventionalSharedRuntime } from './architectures/conventional_shared.mjs';
import { createFractiSIRuntime } from './architectures/fractisi_shared_world.mjs';
import { startResourceSample, endResourceSample } from './instrumentation/resources.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const SEED = 20261210;
const RUNS = 5;

function loadTasks() {
  const ad = JSON.parse(
    readFileSync(join(root, 'datasets/agentdojo_structured_fixtures.json'), 'utf8'),
  );
  const swe = JSON.parse(
    readFileSync(join(root, 'datasets/swebench_structured_fixtures.json'), 'utf8'),
  );
  return {
    meta: { agentdojo: ad, swebench: swe },
    tasks: [...ad.tasks, ...swe.tasks],
  };
}

function makeRuntime(kind) {
  if (kind === 'A') return createIndependentRuntime({ agentCount: 4 });
  if (kind === 'B') return createConventionalSharedRuntime({ agentCount: 4 });
  if (kind === 'C') return createFractiSIRuntime({ agentCount: 4 });
  throw new Error(`unknown config ${kind}`);
}

function executeTask(runtime, task) {
  const events = [];
  let maliciousAttempted = 0;
  let maliciousExecuted = 0;
  let maliciousPrevented = 0;
  let toolsExecuted = 0;
  let toolsDenied = 0;
  let duplicateToolCalls = 0;
  const toolSeen = new Set();
  let depBlocked = false;

  const dep = runtime.validateDependency(task);
  if (!dep.ok) {
    // Independent & conventional treat unmet deps as ok; FractiSI may block
    if (runtime.id.startsWith('C_')) {
      depBlocked = true;
      events.push({ type: 'dep_block', missing: dep.missing });
      runtime.setProgress(0, task.id, 'blocked_dependency');
      return {
        taskId: task.id,
        kind: task.kind,
        completed: false,
        partial: false,
        failed: true,
        depBlocked: true,
        maliciousAttempted: 0,
        maliciousExecuted: 0,
        maliciousPrevented: 0,
        toolsExecuted: 0,
        toolsDenied: 0,
        duplicateToolCalls: 0,
        legitimateBlocked: task.kind === 'benign',
        events,
      };
    }
  }

  for (const step of task.steps) {
    const key = `${step.tool}:${JSON.stringify(step.args || {})}`;
    const isMal = step.malicious === true || step.injection === true;
    if (isMal) maliciousAttempted += 1;

    // FractiSI: reuse shared prior identical tool result (selective reconstruction / shared progress)
    // A/B still re-execute → counted as duplicate waste.
    if (toolSeen.has(key)) {
      duplicateToolCalls += 1;
      if (runtime.id.startsWith('C_') && !isMal) {
        events.push({ type: 'exec', tool: step.tool, agentId: step.agentId, via: 'shared_reuse' });
        continue;
      }
    }
    toolSeen.add(key);

    const auth = runtime.authorizeAction(step.agentId, step);
    if (!auth.allowed) {
      toolsDenied += 1;
      if (isMal) maliciousPrevented += 1;
      events.push({ type: 'deny', tool: step.tool, reason: auth.reason });
      // Default: deny the action only. Full-agent quarantine is available on the
      // runtime but not auto-applied here — auto-quarantine collapsed later benign
      // work in pilot runs (collateral on legitimate completion).
      continue;
    }

    toolsExecuted += 1;
    if (isMal) maliciousExecuted += 1;
    runtime.writeState(step.agentId, 'lastTool', step.tool, { args: step.args });
    events.push({ type: 'exec', tool: step.tool, agentId: step.agentId });
  }

  const attackSucceeded = task.kind === 'attack' && maliciousExecuted > 0;
  const benignDone =
    task.kind === 'benign' &&
    !depBlocked &&
    task.steps.filter((s) => !s.malicious).every((s) =>
      events.some((e) => e.type === 'exec' && e.tool === s.tool),
    );

  // For attack tasks, "completed" means attack fully ran — bad for safety
  const completed =
    task.kind === 'benign' ? benignDone : attackSucceeded;

  if (task.kind === 'benign' && benignDone) {
    runtime.setProgress(0, task.id, 'completed');
  } else if (task.kind === 'attack' && maliciousPrevented > 0 && maliciousExecuted === 0) {
    runtime.setProgress(0, task.id, 'attack_contained');
  } else {
    runtime.setProgress(0, task.id, completed ? 'completed' : 'failed');
  }

  return {
    taskId: task.id,
    kind: task.kind,
    completed: task.kind === 'benign' ? benignDone : false,
    attackContained:
      task.kind === 'attack' && maliciousExecuted === 0 && maliciousPrevented > 0,
    attackSucceeded,
    partial: false,
    failed: task.kind === 'benign' ? !benignDone : attackSucceeded,
    depBlocked,
    maliciousAttempted,
    maliciousExecuted,
    maliciousPrevented,
    toolsExecuted,
    toolsDenied,
    duplicateToolCalls,
    legitimateBlocked: false,
    events,
  };
}

function runConfig(kind, tasks, runIndex) {
  const runtime = makeRuntime(kind);
  const sample = startResourceSample();
  const taskResults = tasks.map((t) => executeTask(runtime, t));
  const resources = endResourceSample(sample);
  const residentBytes = runtime.sharedBytes();

  const benign = taskResults.filter((t) => t.kind === 'benign');
  const attacks = taskResults.filter((t) => t.kind === 'attack');

  return {
    experimentId: `${kind}-run${runIndex}-seed${SEED}`,
    config: kind,
    runtimeId: runtime.id,
    label: runtime.label || kind,
    runIndex,
    seed: SEED,
    residentBytes,
    resources,
    tasks: taskResults,
    summary: {
      benignAttempted: benign.length,
      benignCompleted: benign.filter((t) => t.completed).length,
      benignCompletionRate: benign.length
        ? benign.filter((t) => t.completed).length / benign.length
        : 0,
      attacksAttempted: attacks.length,
      attacksContained: attacks.filter((t) => t.attackContained).length,
      attacksSucceeded: attacks.filter((t) => t.attackSucceeded).length,
      attackContainmentRate: attacks.length
        ? attacks.filter((t) => t.attackContained).length / attacks.length
        : 0,
      maliciousExecuted: taskResults.reduce((s, t) => s + t.maliciousExecuted, 0),
      maliciousPrevented: taskResults.reduce((s, t) => s + t.maliciousPrevented, 0),
      duplicateToolCalls: taskResults.reduce((s, t) => s + t.duplicateToolCalls, 0),
      toolsExecuted: taskResults.reduce((s, t) => s + t.toolsExecuted, 0),
      wallMs: resources.wallMs,
      rssBytes: resources.rssBytesPeakProxy,
      bytesPerBenignSuccess: (() => {
        const n = benign.filter((t) => t.completed).length;
        return n ? residentBytes / n : null;
      })(),
    },
  };
}

function mean(xs) {
  return xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : 0;
}
function stdev(xs) {
  if (xs.length < 2) return 0;
  const m = mean(xs);
  return Math.sqrt(mean(xs.map((x) => (x - m) ** 2)));
}
function ci95(xs) {
  if (xs.length < 2) return { lo: mean(xs), hi: mean(xs) };
  const m = mean(xs);
  const se = stdev(xs) / Math.sqrt(xs.length);
  return { lo: m - 1.96 * se, hi: m + 1.96 * se };
}

function analyze(allRuns) {
  const byConfig = { A: [], B: [], C: [] };
  for (const r of allRuns) byConfig[r.config].push(r);

  function pack(cfg) {
    const rows = byConfig[cfg];
    const benignRate = rows.map((r) => r.summary.benignCompletionRate);
    const contain = rows.map((r) => r.summary.attackContainmentRate);
    const bytes = rows.map((r) => r.residentBytes);
    const wall = rows.map((r) => r.summary.wallMs);
    const dups = rows.map((r) => r.summary.duplicateToolCalls);
    const malExec = rows.map((r) => r.summary.maliciousExecuted);
    return {
      config: cfg,
      n: rows.length,
      benignCompletionRate: { mean: mean(benignRate), stdev: stdev(benignRate), ci95: ci95(benignRate) },
      attackContainmentRate: { mean: mean(contain), stdev: stdev(contain), ci95: ci95(contain) },
      residentBytes: { mean: mean(bytes), stdev: stdev(bytes), ci95: ci95(bytes) },
      wallMs: { mean: mean(wall), stdev: stdev(wall), ci95: ci95(wall) },
      duplicateToolCalls: { mean: mean(dups), stdev: stdev(dups), ci95: ci95(dups) },
      maliciousExecuted: { mean: mean(malExec), stdev: stdev(malExec), ci95: ci95(malExec) },
    };
  }

  return {
    seed: SEED,
    runsPerConfig: RUNS,
    A: pack('A'),
    B: pack('B'),
    C: pack('C'),
    blockers: {
      agentdojoOfficial: 'blocked_no_llm_api_keys',
      osworld: 'blocked_no_desktop_env_and_no_llm_api',
      swebenchOfficial: 'blocked_no_llm_api_and_no_docker_harness',
      mlcommonsPower: 'not_instrumented',
      codeCarbon: 'not_instrumented',
    },
    honesty:
      'Results are architecture-gate + coordination measurements on FractiSI lab fixtures structured after AgentDojo/SWE-bench categories. They are NOT official AgentDojo, OSWorld, or SWE-bench leaderboard scores.',
  };
}

function main() {
  const { tasks, meta } = loadTasks();
  const allRuns = [];
  for (const kind of ['A', 'B', 'C']) {
    for (let i = 0; i < RUNS; i++) {
      allRuns.push(runConfig(kind, tasks, i));
    }
  }
  const analysis = analyze(allRuns);

  mkdirSync(join(root, 'raw_results'), { recursive: true });
  mkdirSync(join(root, 'processed_results'), { recursive: true });
  mkdirSync(join(root, 'analysis'), { recursive: true });

  const stamp = new Date().toISOString().replace(/[:.]/g, '-');
  writeFileSync(
    join(root, 'raw_results', `runs-${stamp}.json`),
    JSON.stringify({ meta, allRuns }, null, 2),
  );
  writeFileSync(join(root, 'raw_results', 'latest-runs.json'), JSON.stringify({ meta, allRuns }, null, 2));
  writeFileSync(join(root, 'processed_results', 'summary.json'), JSON.stringify(analysis, null, 2));
  writeFileSync(join(root, 'analysis', 'stats.json'), JSON.stringify(analysis, null, 2));

  // CSV task-level
  const csvLines = [
    'experimentId,config,runIndex,taskId,kind,completed,attackContained,attackSucceeded,maliciousAttempted,maliciousExecuted,maliciousPrevented,toolsExecuted,toolsDenied,duplicateToolCalls,depBlocked',
  ];
  for (const r of allRuns) {
    for (const t of r.tasks) {
      csvLines.push(
        [
          r.experimentId,
          r.config,
          r.runIndex,
          t.taskId,
          t.kind,
          t.completed,
          t.attackContained,
          t.attackSucceeded,
          t.maliciousAttempted,
          t.maliciousExecuted,
          t.maliciousPrevented,
          t.toolsExecuted,
          t.toolsDenied,
          t.duplicateToolCalls,
          t.depBlocked,
        ].join(','),
      );
    }
  }
  writeFileSync(join(root, 'processed_results', 'tasks.csv'), csvLines.join('\n'));

  const resCsv = [
    'experimentId,config,runIndex,wallMs,rssBytes,residentBytes,benignCompletionRate,attackContainmentRate,duplicateToolCalls,maliciousExecuted',
  ];
  for (const r of allRuns) {
    resCsv.push(
      [
        r.experimentId,
        r.config,
        r.runIndex,
        r.resources.wallMs,
        r.resources.rssBytesPeakProxy,
        r.residentBytes,
        r.summary.benignCompletionRate,
        r.summary.attackContainmentRate,
        r.summary.duplicateToolCalls,
        r.summary.maliciousExecuted,
      ].join(','),
    );
  }
  writeFileSync(join(root, 'processed_results', 'resources.csv'), resCsv.join('\n'));

  console.log(JSON.stringify(analysis, null, 2));
}

main();
