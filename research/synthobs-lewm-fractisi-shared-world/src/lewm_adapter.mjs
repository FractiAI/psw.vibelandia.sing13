/**
 * FractiSI ↔ predictive-world-model adapter.
 *
 * Default: deterministic LeWM-shaped fixture (encode / predict / plan).
 * Optional: LEWM_PYTHON=1 + adapters/python/bridge.py for real LeWM later.
 *
 * Latent vectors are NEVER assumed natively compatible with FractiSI world state.
 * This adapter always materializes structured observations, predicted states,
 * actions, and provenance records that FractiSI can store.
 */
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { PLAN_HORIZON, PREDICTOR_MODE } from './constants.mjs';

function mulberry32(seed) {
  let t = seed >>> 0;
  return () => {
    t += 0x6d2b79f5;
    let r = Math.imul(t ^ (t >>> 15), 1 | t);
    r ^= r + Math.imul(r ^ (r >>> 7), 61 | r);
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

function hashVec(obj, dim = 16) {
  const h = createHash('sha256').update(JSON.stringify(obj)).digest();
  const out = [];
  for (let i = 0; i < dim; i += 1) out.push(h[i] / 255);
  return out;
}

function vecDist(a, b) {
  let s = 0;
  for (let i = 0; i < a.length; i += 1) {
    const d = a[i] - b[i];
    s += d * d;
  }
  return Math.sqrt(s);
}

/**
 * LeWM-shaped fixture: action-conditioned next-embedding prediction in abstract space.
 * Physics are a discrete two-room grid — not pixel JEPA — but the API shape matches
 * encode → predict(z,a) → plan(start,goal).
 */
export function createLewmShapedFixture({ seed = 1 } = {}) {
  const rng = mulberry32(seed);
  let predictCalls = 0;
  let planCalls = 0;
  let encodeCalls = 0;

  function encode(obs) {
    encodeCalls += 1;
    return {
      latent: hashVec({ kind: 'obs', ...obs }),
      structured: {
        room: obs.room,
        x: obs.x,
        y: obs.y,
        holding: obs.holding || null,
        visible: obs.visible || [],
      },
      method: PREDICTOR_MODE.fixture,
    };
  }

  function predict(latent, action, structured) {
    predictCalls += 1;
    const next = {
      room: structured.room,
      x: structured.x,
      y: structured.y,
      holding: structured.holding,
      visible: structured.visible,
    };
    if (action === 'north') next.y = Math.max(0, next.y - 1);
    if (action === 'south') next.y = Math.min(3, next.y + 1);
    if (action === 'west') next.x = Math.max(0, next.x - 1);
    if (action === 'east') next.x = Math.min(3, next.x + 1);
    if (action === 'door' && next.x === 3 && next.room === 'A') {
      next.room = 'B';
      next.x = 0;
    }
    if (action === 'door' && next.x === 0 && next.room === 'B') {
      next.room = 'A';
      next.x = 3;
    }
    if (action === 'pick' && !next.holding) next.holding = 'cube';
    if (action === 'drop') next.holding = null;
    // Tiny irreducible noise — independent re-plans amplify drift; shared reuse does not.
    const noise = (rng() - 0.5) * 0.02;
    const z = hashVec({ kind: 'pred', next, action, noise });
    return {
      latent: z,
      structured: next,
      confidence: 0.92 - Math.abs(noise) * 2,
      method: PREDICTOR_MODE.fixture,
    };
  }

  function plan(startObs, goalObs, horizon = PLAN_HORIZON) {
    planCalls += 1;
    const actions = [];
    let cur = { ...startObs };
    const goal = { ...goalObs };
    for (let t = 0; t < horizon; t += 1) {
      if (cur.room === goal.room && cur.x === goal.x && cur.y === goal.y) break;
      if (cur.room !== goal.room) {
        if (cur.room === 'A') {
          if (cur.x < 3) actions.push('east');
          else actions.push('door');
        } else if (cur.x > 0) actions.push('west');
        else actions.push('door');
      } else if (cur.x < goal.x) actions.push('east');
      else if (cur.x > goal.x) actions.push('west');
      else if (cur.y < goal.y) actions.push('south');
      else if (cur.y > goal.y) actions.push('north');
      else break;
      const pred = predict(hashVec(cur), actions[actions.length - 1], cur);
      cur = pred.structured;
    }
    return {
      actions,
      method: PREDICTOR_MODE.fixture,
      steps: actions.length,
    };
  }

  return {
    id: PREDICTOR_MODE.fixture,
    encode,
    predict,
    plan,
    vecDist,
    stats() {
      return { encodeCalls, predictCalls, planCalls };
    },
    resetStats() {
      encodeCalls = predictCalls = planCalls = 0;
    },
  };
}

/** Optional real LeWM via Python bridge (returns null if unavailable). */
export function tryPythonLewmBridge(payload) {
  if (process.env.LEWM_PYTHON !== '1') return null;
  const r = spawnSync('python', ['adapters/python/bridge.py'], {
    input: JSON.stringify(payload),
    encoding: 'utf8',
    timeout: 120_000,
  });
  if (r.status !== 0) return { ok: false, error: r.stderr || r.error?.message };
  try {
    return { ok: true, ...JSON.parse(r.stdout) };
  } catch (e) {
    return { ok: false, error: String(e) };
  }
}

export function createPredictor({ seed = 1, mode = 'fixture' } = {}) {
  if (mode === 'python') {
    const probe = tryPythonLewmBridge({ op: 'ping' });
    if (probe?.ok) {
      return {
        id: PREDICTOR_MODE.pythonBridge,
        encode: (obs) => tryPythonLewmBridge({ op: 'encode', obs }),
        predict: (z, a, s) => tryPythonLewmBridge({ op: 'predict', latent: z, action: a, structured: s }),
        plan: (s, g, h) => tryPythonLewmBridge({ op: 'plan', start: s, goal: g, horizon: h }),
        vecDist,
        stats: () => ({ mode: 'python' }),
        resetStats() {},
      };
    }
  }
  return createLewmShapedFixture({ seed });
}
