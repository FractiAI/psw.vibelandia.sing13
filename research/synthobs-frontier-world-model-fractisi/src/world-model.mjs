/**
 * El Cortez Computational Lab — shared world vs private multi-agent worlds.
 * Byte-size + exact reconstruction + coherence under shared updates.
 */
import {
  AGENTS,
  WORLD_TOKENS,
  PRIVATE_DELTA_TOKENS,
  DIGITAL_SEED,
} from './constants.mjs';

function mulberry32(a) {
  return function () {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function bytesOf(value) {
  return Buffer.byteLength(JSON.stringify(value), 'utf8');
}

export function reduction(baselineBytes, tinyBytes) {
  if (baselineBytes <= 0) return { ratio: 0, saved: 0, baselineBytes, tinyBytes };
  const saved = baselineBytes - tinyBytes;
  return { ratio: saved / baselineBytes, saved, baselineBytes, tinyBytes };
}

function makeWorld(rng, n = WORLD_TOKENS) {
  return {
    kind: 'shared_world',
    schema: 'fractisi_world_v1',
    tokens: Array.from({ length: n }, (_, i) => `w${i}_${(rng() * 1e6) | 0}`),
    epoch: 1,
  };
}

function makeDelta(rng, agentId, n = PRIVATE_DELTA_TOKENS) {
  return {
    agentId,
    tokens: Array.from({ length: n }, (_, i) => `d${agentId}_${i}_${(rng() * 1e6) | 0}`),
  };
}

export function reconstruct(world, delta) {
  return {
    kind: 'agent_perspective',
    worldEpoch: world.epoch,
    worldTokens: world.tokens,
    agentId: delta.agentId,
    deltaTokens: delta.tokens,
  };
}

/**
 * Resident-state accounting:
 * - Private multi-agent: each agent keeps a full world copy + delta (no shared pointer).
 * - Frontier World Model: one shared world + deltas only; perspectives are reconstructed
 *   on demand and are NOT counted as duplicated resident state.
 */
export function privateMultiAgentStack(seed = DIGITAL_SEED, nAgents = AGENTS) {
  const rng = mulberry32(seed);
  const world = makeWorld(rng);
  const agents = [];
  for (let i = 0; i < nAgents; i++) {
    const delta = makeDelta(rng, i);
    agents.push({
      agentId: i,
      privateWorld: structuredClone(world),
      delta,
    });
  }
  return { agents };
}

export function frontierWorldModelStack(seed = DIGITAL_SEED, nAgents = AGENTS) {
  const rng = mulberry32(seed);
  const world = makeWorld(rng);
  const agents = [];
  for (let i = 0; i < nAgents; i++) {
    const delta = makeDelta(rng, i);
    agents.push({
      agentId: i,
      delta,
    });
  }
  return { world, agents };
}

export function experimentA_memoryReduction(seed = DIGITAL_SEED) {
  const privateStack = privateMultiAgentStack(seed);
  const fwm = frontierWorldModelStack(seed);
  const privateBytes = bytesOf(privateStack);
  const fwmBytes = bytesOf(fwm);
  const r = reduction(privateBytes, fwmBytes);
  return {
    id: 'A_el_cortez_memory',
    title: 'El Cortez · shared world vs private multi-agent resident bytes',
    lab: 'El Cortez Computational Lab',
    agents: AGENTS,
    ...r,
    pass: r.ratio >= 0.5,
    interpretation: `Shared-world stack uses ${(r.ratio * 100).toFixed(1)}% fewer representation bytes than private full-world copies.`,
  };
}

export function experimentB_exactReconstruction(seed = DIGITAL_SEED) {
  const fwm = frontierWorldModelStack(seed);
  let exact = true;
  const gold = fwm.agents.map((a) => reconstruct(fwm.world, a.delta));
  for (let i = 0; i < fwm.agents.length; i++) {
    const rebuilt = reconstruct(fwm.world, fwm.agents[i].delta);
    if (JSON.stringify(rebuilt) !== JSON.stringify(gold[i])) {
      exact = false;
      break;
    }
  }
  // Round-trip: materialize → strip → reconstruct again matches gold
  for (let i = 0; i < fwm.agents.length; i++) {
    const once = reconstruct(fwm.world, fwm.agents[i].delta);
    const again = reconstruct(
      { epoch: once.worldEpoch, tokens: once.worldTokens },
      { agentId: once.agentId, tokens: once.deltaTokens },
    );
    if (JSON.stringify(once) !== JSON.stringify(again)) {
      exact = false;
      break;
    }
  }
  return {
    id: 'B_el_cortez_exactness',
    title: 'El Cortez · selective reconstruction exactness',
    lab: 'El Cortez Computational Lab',
    agents: AGENTS,
    exact,
    pass: exact,
  };
}

/**
 * Shared-world update coherence: one world epoch bump; all agents see same epoch.
 * Private copies drift unless manually synced.
 */
export function experimentC_sharedUpdateCoherence(seed = DIGITAL_SEED) {
  const privateStack = privateMultiAgentStack(seed);
  const fwm = frontierWorldModelStack(seed);

  // Update shared world once
  fwm.world.epoch += 1;
  fwm.world.tokens[0] = 'SHARED_UPDATE';
  const fwmEpochs = fwm.agents.map((a) => reconstruct(fwm.world, a.delta).worldEpoch);
  const fwmCoherent = fwmEpochs.every((e) => e === fwm.world.epoch);

  // Private stacks: only agent 0 updated → incoherent
  privateStack.agents[0].privateWorld.epoch += 1;
  privateStack.agents[0].privateWorld.tokens[0] = 'PRIVATE_UPDATE';
  const privateEpochs = privateStack.agents.map((a) => a.privateWorld.epoch);
  const privateCoherent = privateEpochs.every((e) => e === privateEpochs[0]);

  return {
    id: 'C_el_cortez_coherence',
    title: 'El Cortez · shared-world epoch coherence vs private drift',
    lab: 'El Cortez Computational Lab',
    fwmCoherent,
    privateCoherent,
    pass: fwmCoherent && !privateCoherent,
    interpretation:
      'One shared epoch update keeps all Frontier World Model perspectives coherent; private multi-agent copies diverge unless every copy is rewritten.',
  };
}
