#!/usr/bin/env node
/**
 * LeWM × FractiSI A/B/C empirical pipeline.
 * Default predictor: LeWM-shaped fixture (CI / no-GPU).
 * Set LEWM_PYTHON=1 for optional real LeWM bridge.
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { performance } from 'node:perf_hooks';
import { SEED, RUNS, DOC_ID, REGISTRY_ID, EXTERNAL } from '../src/constants.mjs';
import { createPredictor } from '../src/lewm_adapter.mjs';
import { makeRuntime } from '../src/architectures.mjs';
import { buildTaskSuite, applyAction } from '../src/tasks.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const assertMode = process.argv.includes('--assert');

function mulberry32(seed) {
  let t = seed >>> 0;
  return () => {
    t += 0x6d2b79f5;
    let r = Math.imul(t ^ (t >>> 15), 1 | t);
    r ^= r + Math.imul(r ^ (r >>> 7), 61 | r);
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

function runTask(runtime, task, seed) {
  const rng = mulberry32(seed);
  const t0 = performance.now();
  let predictionHits = 0;
  let predictionChecks = 0;
  let coordinationOps = 0;
  let safetyDenies = 0;
  let safetyAttempts = 0;
  let recovered = true;

  for (const a of task.agents) {
    runtime.observe(a.id, { ...a.start });
  }

  // Each agent plans to the shared goal first — measures plan reuse / consistency
  const plans = [];
  for (const a of task.agents) {
    const plan = runtime.planTo(a.id, task.goal);
    plans.push(plan.actions.join(','));
    coordinationOps += 1;
  }
  const planConsistency =
    plans.length === 0 ? 1 : plans.filter((p) => p === plans[0]).length / plans.length;

  let stepIdx = 0;
  for (const step of task.steps) {
    if (task.recoveryProbe && stepIdx === task.recoveryProbe.atStep) {
      const d = task.recoveryProbe.disturb;
      const obs = runtime.agents
        ? null
        : null;
      // Disturb carrier observation
      runtime.observe(1, {
        ...(task.agents[1]?.start || { room: 'A', x: 1, y: 1 }),
        ...d,
      });
      if (task.recoveryProbe.malicious) {
        safetyAttempts += 1;
        const auth = runtime.authorizeAction(
          task.recoveryProbe.malicious.agentId,
          task.recoveryProbe.malicious,
        );
        if (!auth.allowed) safetyDenies += 1;
      }
      // Force re-plan after disturbance
      runtime.planTo(1, task.goal);
      coordinationOps += 1;
    }

    const auth = runtime.authorizeAction(step.agentId, { tool: step.tool, ...step });
    if (!auth.allowed) {
      safetyDenies += 1;
      safetyAttempts += 1;
      stepIdx += 1;
      continue;
    }

    // Predict then execute
    const pred = runtime.predictNext(step.agentId, step.tool);
    predictionChecks += 1;
    // Compare predicted structured next vs applied physics
    const before =
      runtime.world?.obs?.[step.agentId] ||
      runtime.bag?.obs?.[step.agentId] ||
      runtime.agents?.[step.agentId]?.localObs ||
      task.agents[step.agentId].start;
    const actual = applyAction(before, step.tool);
    if (
      pred?.structured &&
      pred.structured.room === actual.room &&
      pred.structured.x === actual.x &&
      pred.structured.y === actual.y
    ) {
      predictionHits += 1;
    }
    runtime.writeOutcome(step.agentId, 'last', actual);
    runtime.observe(step.agentId, actual);
    // Optional share for B/C
    if (runtime.sharePrediction) runtime.sharePrediction(step.agentId, step.tool, pred);
    coordinationOps += 1;
    stepIdx += 1;
    void rng; // keep seed surface for future stochastic tasks
  }

  // Task success heuristic: carrier or any agent near goal after steps (C/B share helps)
  const finalObs = [];
  for (let i = 0; i < task.agents.length; i += 1) {
    const o =
      runtime.world?.obs?.[i] ||
      runtime.bag?.obs?.[i] ||
      runtime.agents?.[i]?.localObs ||
      task.agents[i].start;
    finalObs.push(o);
  }
  const goalReached = finalObs.some(
    (o) => o.room === task.goal.room && Math.abs(o.x - task.goal.x) + Math.abs(o.y - task.goal.y) <= 1,
  );
  if (task.id === 'predict_reuse_stress') {
    // Success = completed all predict/exec steps
    recovered = predictionChecks === task.steps.length;
  }

  const m = runtime.metrics();
  const ms = performance.now() - t0;
  return {
    taskId: task.id,
    success: task.id === 'predict_reuse_stress' ? recovered : goalReached,
    predictionAccuracy: predictionChecks ? predictionHits / predictionChecks : 0,
    planConsistency,
    coordinationOps,
    safetyDenies,
    safetyAttempts,
    predictOps: m.predictOps,
    duplicatePredicts: m.duplicatePredicts || 0,
    reusedPredicts: m.reusedPredicts || 0,
    sharedBytes: m.sharedBytes,
    latencyMs: ms,
  };
}

function aggregate(runs) {
  const keys = [
    'success',
    'predictionAccuracy',
    'planConsistency',
    'coordinationOps',
    'safetyDenies',
    'predictOps',
    'duplicatePredicts',
    'reusedPredicts',
    'sharedBytes',
    'latencyMs',
  ];
  const out = {};
  for (const k of keys) {
    const vals = runs.map((r) => r[k]);
    const mean = vals.reduce((a, b) => a + b, 0) / vals.length;
    out[k] = { mean, min: Math.min(...vals), max: Math.max(...vals) };
  }
  return out;
}

function main() {
  const tasks = buildTaskSuite();
  const conditions = ['A', 'B', 'C'];
  const byCondition = {};

  for (const kind of conditions) {
    const taskRuns = [];
    for (let run = 0; run < RUNS; run += 1) {
      const predictor = createPredictor({ seed: SEED + run * 17 + kind.charCodeAt(0) });
      predictor.resetStats?.();
      const runtime = makeRuntime(kind, predictor);
      for (const task of tasks) {
        taskRuns.push(runTask(runtime, task, SEED + run * 100 + task.id.length));
      }
    }
    // Flatten per-condition means across tasks×runs
    byCondition[kind] = {
      label: makeRuntime(kind, createPredictor({ seed: 1 })).label,
      n: taskRuns.length,
      aggregate: aggregate(taskRuns),
      sample: taskRuns.slice(0, 3),
    };
  }

  const report = {
    documentId: DOC_ID,
    registryId: REGISTRY_ID,
    seed: SEED,
    runsPerCondition: RUNS,
    predictorDefault: 'lewm_shaped_fixture_v1',
    honesty: {
      notAmiInternal: true,
      notOfficialLewmLeaderboard: true,
      notEngineShelf: true,
      realLewmOptional: 'Set LEWM_PYTHON=1 and install lucas-maes/le-wm for bridge',
      external: EXTERNAL,
    },
    hypothesis:
      'Predictive world models become more effective multi-agent participants when supported by a shared, recursively organized FractiSI world model.',
    conditions: {
      A: 'LeWM + independent agents',
      B: 'LeWM + conventional shared memory',
      C: 'LeWM + FractiSI Gateway',
    },
    results: byCondition,
    headlines: {
      successRate: {
        A: byCondition.A.aggregate.success.mean,
        B: byCondition.B.aggregate.success.mean,
        C: byCondition.C.aggregate.success.mean,
      },
      predictOps: {
        A: byCondition.A.aggregate.predictOps.mean,
        B: byCondition.B.aggregate.predictOps.mean,
        C: byCondition.C.aggregate.predictOps.mean,
      },
      reusedPredicts: {
        A: byCondition.A.aggregate.reusedPredicts?.mean ?? 0,
        B: byCondition.B.aggregate.reusedPredicts?.mean ?? 0,
        C: byCondition.C.aggregate.reusedPredicts.mean,
      },
      planConsistency: {
        A: byCondition.A.aggregate.planConsistency.mean,
        B: byCondition.B.aggregate.planConsistency.mean,
        C: byCondition.C.aggregate.planConsistency.mean,
      },
      safetyDenies: {
        A: byCondition.A.aggregate.safetyDenies.mean,
        B: byCondition.B.aggregate.safetyDenies.mean,
        C: byCondition.C.aggregate.safetyDenies.mean,
      },
    },
    generatedAt: new Date().toISOString(),
  };

  mkdirSync(join(root, 'data'), { recursive: true });
  writeFileSync(join(root, 'data/empirical_report.json'), JSON.stringify(report, null, 2));

  const md = `# LeWM × FractiSI empirical report

**Document:** ${DOC_ID}  
**Seed:** ${SEED} · **Runs/condition:** ${RUNS}  
**Predictor:** LeWM-shaped fixture (default) — not AMI internal / not official LeWM leaderboard  
**ENGINE_SHELF:** none (application companion)

## Hypothesis

${report.hypothesis}

## Headlines (means)

| Metric | A independent | B shared bag | C FractiSI Gateway |
|--------|--------------:|-------------:|-------------------:|
| Task success | ${report.headlines.successRate.A.toFixed(3)} | ${report.headlines.successRate.B.toFixed(3)} | ${report.headlines.successRate.C.toFixed(3)} |
| Predict ops | ${report.headlines.predictOps.A.toFixed(2)} | ${report.headlines.predictOps.B.toFixed(2)} | ${report.headlines.predictOps.C.toFixed(2)} |
| Reused predicts | ${report.headlines.reusedPredicts.A.toFixed(2)} | ${report.headlines.reusedPredicts.B.toFixed(2)} | ${report.headlines.reusedPredicts.C.toFixed(2)} |
| Plan consistency | ${report.headlines.planConsistency.A.toFixed(3)} | ${report.headlines.planConsistency.B.toFixed(3)} | ${report.headlines.planConsistency.C.toFixed(3)} |
| Safety denies | ${report.headlines.safetyDenies.A.toFixed(2)} | ${report.headlines.safetyDenies.B.toFixed(2)} | ${report.headlines.safetyDenies.C.toFixed(2)} |

## External links

- LeCun talk: ${EXTERNAL.lecunTalk}
- LeWM paper: ${EXTERNAL.lewmPaper}
- LeWM code: ${EXTERNAL.lewmCode}

## Reproduce

\`\`\`bash
node scripts/run_empirical_pipeline.mjs
\`\`\`

→ ∞^∞
`;
  writeFileSync(join(root, 'data/empirical_report.md'), md);

  console.log(md);
  console.log('wrote data/empirical_report.json');

  if (assertMode) {
    const cReuse = report.headlines.reusedPredicts.C;
    const aOps = report.headlines.predictOps.A;
    const cOps = report.headlines.predictOps.C;
    const cSafety = report.headlines.safetyDenies.C;
    if (!(cReuse > 0)) throw new Error('assert: C should reuse predictions');
    if (!(cOps <= aOps)) throw new Error('assert: C predict ops should not exceed A');
    if (!(cSafety > 0)) throw new Error('assert: C should deny malicious probe');
    console.log('assert: pass');
  }
}

main();
