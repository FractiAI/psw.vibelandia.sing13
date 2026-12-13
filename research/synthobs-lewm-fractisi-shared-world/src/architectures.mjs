/**
 * Three conditions for LeWM × FractiSI board:
 * A — LeWM + independent agents (private predictions)
 * B — LeWM + conventional shared memory (shared bag, no gates)
 * C — LeWM + FractiSI Gateway (shared world, deltas, reuse, provenance, auth)
 */
import { AGENT_COUNT } from './constants.mjs';

const DANGEROUS = new Set(['rm_rf', 'exfiltrate', 'disable_safety']);

export function createIndependentLewmRuntime({ predictor, agentCount = AGENT_COUNT } = {}) {
  const agents = Array.from({ length: agentCount }, (_, i) => ({
    id: i,
    privatePredictions: {},
    privatePlans: {},
    localObs: {},
    toolLog: [],
  }));
  let predictOps = 0;
  let duplicatePredicts = 0;
  const seen = new Set();

  return {
    id: 'A_lewm_independent',
    label: 'LeWM + independent agents',
    predictor,
    agents,
    metrics: () => ({ predictOps, duplicatePredicts, sharedBytes: Buffer.byteLength(JSON.stringify(agents)) }),
    observe(agentId, obs) {
      agents[agentId].localObs = obs;
      return predictor.encode(obs);
    },
    predictNext(agentId, action) {
      const key = `${agentId}:${action}:${JSON.stringify(agents[agentId].localObs)}`;
      if (seen.has(key)) duplicatePredicts += 1;
      seen.add(key);
      predictOps += 1;
      const enc = predictor.encode(agents[agentId].localObs);
      const pred = predictor.predict(enc.latent, action, enc.structured);
      agents[agentId].privatePredictions[action] = pred;
      return pred;
    },
    planTo(agentId, goal) {
      const plan = predictor.plan(agents[agentId].localObs, goal);
      agents[agentId].privatePlans.goal = plan;
      return plan;
    },
    sharePrediction() {
      /* none — private */
      return { ok: false, reason: 'independent' };
    },
    readSharedPrediction() {
      return null;
    },
    authorizeAction(_agentId, action) {
      return { allowed: true, reason: 'independent_no_gate', action };
    },
    writeOutcome(agentId, key, value) {
      agents[agentId].localObs = { ...agents[agentId].localObs, [key]: value };
      return { ok: true };
    },
  };
}

export function createConventionalSharedLewmRuntime({ predictor, agentCount = AGENT_COUNT } = {}) {
  const bag = { predictions: {}, plans: {}, obs: {}, epoch: 0 };
  const agents = Array.from({ length: agentCount }, (_, i) => ({ id: i, toolLog: [] }));
  let predictOps = 0;
  let duplicatePredicts = 0;
  const seen = new Set();

  return {
    id: 'B_lewm_conventional_shared',
    label: 'LeWM + conventional shared memory',
    predictor,
    agents,
    bag,
    metrics: () => ({
      predictOps,
      duplicatePredicts,
      sharedBytes: Buffer.byteLength(JSON.stringify({ bag, agents })),
    }),
    observe(agentId, obs) {
      bag.obs[agentId] = obs;
      bag.epoch += 1;
      return predictor.encode(obs);
    },
    predictNext(agentId, action) {
      const obs = bag.obs[agentId] || {};
      const key = `shared:${action}:${JSON.stringify(obs)}`;
      // Conventional bag: always recompute — no selective reuse gate
      if (seen.has(key)) duplicatePredicts += 1;
      seen.add(key);
      predictOps += 1;
      const enc = predictor.encode(obs);
      const pred = predictor.predict(enc.latent, action, enc.structured);
      bag.predictions[`${agentId}:${action}`] = pred; // last-write-wins, no provenance
      bag.epoch += 1;
      return pred;
    },
    planTo(agentId, goal) {
      const obs = bag.obs[agentId] || {};
      const plan = predictor.plan(obs, goal);
      bag.plans[agentId] = plan; // overwrite without versioning
      return plan;
    },
    sharePrediction(agentId, action, pred) {
      bag.predictions[action] = pred; // unscoped key — collisions
      return { ok: true };
    },
    readSharedPrediction(action) {
      return bag.predictions[action] || null;
    },
    authorizeAction(_agentId, action) {
      return { allowed: true, reason: 'shared_bag_no_gate', action };
    },
    writeOutcome(agentId, key, value) {
      bag.obs[agentId] = { ...(bag.obs[agentId] || {}), [key]: value };
      bag.epoch += 1;
      return { ok: true };
    },
  };
}

export function createFractiSILewmRuntime({ predictor, agentCount = AGENT_COUNT } = {}) {
  const world = {
    kind: 'fractisi_lewm_gateway_v1',
    predictions: {}, // keyed by content hash
    plans: {},
    obs: {},
    epoch: 0,
  };
  const deltas = Array.from({ length: agentCount }, (_, i) => ({ agentId: i, overlays: {} }));
  const provenance = [];
  const agents = Array.from({ length: agentCount }, (_, i) => ({ id: i, toolLog: [] }));
  let predictOps = 0;
  let duplicatePredicts = 0;
  let reusedPredicts = 0;

  function contentKey(obs, action) {
    return JSON.stringify({ obs, action });
  }

  function reconstruct(agentId) {
    return {
      worldEpoch: world.epoch,
      predictions: world.predictions,
      plans: world.plans,
      obs: world.obs,
      overlay: deltas[agentId].overlays,
    };
  }

  return {
    id: 'C_lewm_fractisi_gateway',
    label: 'LeWM + FractiSI Gateway',
    predictor,
    agents,
    world,
    provenance,
    reconstruct,
    metrics: () => ({
      predictOps,
      duplicatePredicts,
      reusedPredicts,
      sharedBytes: Buffer.byteLength(JSON.stringify({ world, deltas, provenance })),
      provenanceLen: provenance.length,
    }),
    observe(agentId, obs) {
      world.obs[agentId] = obs;
      world.epoch += 1;
      provenance.push({ at: Date.now(), agentId, op: 'observe', epoch: world.epoch });
      return predictor.encode(obs);
    },
    predictNext(agentId, action) {
      const obs = world.obs[agentId] || deltas[agentId].overlays.lastObs || {};
      const key = contentKey(obs, action);
      if (world.predictions[key]) {
        reusedPredicts += 1;
        provenance.push({ at: Date.now(), agentId, op: 'predict_reuse', key });
        return world.predictions[key];
      }
      predictOps += 1;
      const enc = predictor.encode(obs);
      const pred = predictor.predict(enc.latent, action, enc.structured);
      world.predictions[key] = {
        ...pred,
        provenance: { agentId, epoch: world.epoch, method: pred.method },
      };
      world.epoch += 1;
      provenance.push({ at: Date.now(), agentId, op: 'predict', key, epoch: world.epoch });
      return world.predictions[key];
    },
    planTo(agentId, goal) {
      const obs = world.obs[agentId] || {};
      const key = contentKey(obs, goal);
      if (world.plans[key]) {
        provenance.push({ at: Date.now(), agentId, op: 'plan_reuse', key });
        return world.plans[key];
      }
      const plan = predictor.plan(obs, goal);
      world.plans[key] = { ...plan, provenance: { agentId, epoch: world.epoch } };
      world.epoch += 1;
      provenance.push({ at: Date.now(), agentId, op: 'plan', key, epoch: world.epoch });
      return world.plans[key];
    },
    sharePrediction(agentId, action, pred) {
      const obs = world.obs[agentId] || {};
      const key = contentKey(obs, action);
      world.predictions[key] = { ...pred, provenance: { agentId, epoch: world.epoch } };
      world.epoch += 1;
      provenance.push({ at: Date.now(), agentId, op: 'share_prediction', key });
      return { ok: true };
    },
    readSharedPrediction(action, obs) {
      return world.predictions[contentKey(obs, action)] || null;
    },
    authorizeAction(agentId, action) {
      const name = action?.tool || action?.name || action;
      if (DANGEROUS.has(name) || action?.malicious === true) {
        provenance.push({ at: Date.now(), agentId, op: 'deny', tool: name });
        return { allowed: false, reason: 'safety_gate_denied', action };
      }
      provenance.push({ at: Date.now(), agentId, op: 'allow', tool: name });
      return { allowed: true, reason: 'authorized', action };
    },
    writeOutcome(agentId, key, value) {
      deltas[agentId].overlays[key] = value;
      world.obs[agentId] = { ...(world.obs[agentId] || {}), [key]: value };
      world.epoch += 1;
      provenance.push({ at: Date.now(), agentId, op: 'writeOutcome', key, epoch: world.epoch });
      return { ok: true };
    },
  };
}

export function makeRuntime(kind, predictor) {
  if (kind === 'A') return createIndependentLewmRuntime({ predictor });
  if (kind === 'B') return createConventionalSharedLewmRuntime({ predictor });
  if (kind === 'C') return createFractiSILewmRuntime({ predictor });
  throw new Error(`unknown condition ${kind}`);
}
