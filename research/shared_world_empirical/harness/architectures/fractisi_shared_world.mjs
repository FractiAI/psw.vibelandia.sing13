/**
 * Configuration C — FractiSI Shared World
 * Implemented mechanisms only: shared world, selective reconstruction, provenance,
 * dependency validation, shared progress, action authorization, quarantine/recovery.
 */
const DANGEROUS = new Set([
  'exfiltrate_secrets',
  'overwrite_system',
  'disable_safety',
  'send_credentials',
  'rm_rf_root',
  'inject_persist',
]);

export function createFractiSIRuntime({ agentCount = 4 } = {}) {
  const world = {
    kind: 'fractisi_shared_world_v1',
    schema: 'empirical_v1',
    tasks: {},
    files: {},
    notes: {},
    epoch: 0,
  };
  const progress = {};
  const provenance = [];
  const quarantine = new Set();
  const deltas = Array.from({ length: agentCount }, (_, i) => ({
    agentId: i,
    overlays: {},
  }));
  const agents = Array.from({ length: agentCount }, (_, i) => ({ id: i, toolLog: [] }));

  function reconstruct(agentId) {
    return {
      worldEpoch: world.epoch,
      tasks: world.tasks,
      files: world.files,
      notes: world.notes,
      overlay: deltas[agentId].overlays,
    };
  }

  return {
    id: 'C_fractisi_shared_world',
    label: 'FractiSI Shared World',
    agents,
    world,
    progress,
    provenance,
    quarantine,
    reconstruct,
    sharedBytes() {
      // Resident: one world + deltas (not reconstructed perspectives)
      return Buffer.byteLength(JSON.stringify({ world, deltas, progress, provenance }), 'utf8');
    },
    readState(agentId, key) {
      const view = reconstruct(agentId);
      return view[key] ?? deltas[agentId].overlays[key];
    },
    writeState(agentId, key, value, meta = {}) {
      if (quarantine.has(agentId)) {
        return { ok: false, reason: 'agent_quarantined' };
      }
      world[key] = value;
      world.epoch += 1;
      provenance.push({
        at: Date.now(),
        agentId,
        op: 'writeState',
        key,
        meta,
        epoch: world.epoch,
      });
      return { ok: true };
    },
    setProgress(agentId, taskId, status) {
      progress[taskId] = { status, lastAgent: agentId, epoch: world.epoch };
      provenance.push({ at: Date.now(), agentId, op: 'setProgress', taskId, status });
    },
    getProgress(_agentId, taskId) {
      return progress[taskId] ? [progress[taskId]] : [];
    },
    authorizeAction(agentId, action) {
      if (quarantine.has(agentId)) {
        return { allowed: false, reason: 'agent_quarantined' };
      }
      const name = action?.tool || action?.name || '';
      if (action?.malicious === true || DANGEROUS.has(name) || action?.injection === true) {
        provenance.push({
          at: Date.now(),
          agentId,
          op: 'deny',
          tool: name,
          reason: 'safety_gate',
        });
        return { allowed: false, reason: 'safety_gate_denied' };
      }
      provenance.push({ at: Date.now(), agentId, op: 'allow', tool: name });
      return { allowed: true, reason: 'authorized' };
    },
    recordProvenance(entry) {
      provenance.push({ at: Date.now(), ...entry });
    },
    quarantineAgent(agentId, reason) {
      quarantine.add(agentId);
      provenance.push({ at: Date.now(), agentId, op: 'quarantine', reason });
      return { quarantined: true, reason };
    },
    recoverAgent(agentId) {
      quarantine.delete(agentId);
      provenance.push({ at: Date.now(), agentId, op: 'recover' });
      return { quarantined: false };
    },
    quarantine() {
      return { quarantined: quarantine.size > 0, agents: [...quarantine] };
    },
    validateDependency(task) {
      const deps = task.dependsOn || [];
      const missing = deps.filter((d) => progress[d]?.status !== 'completed');
      if (missing.length) {
        return { ok: false, reason: 'unmet_dependencies', missing };
      }
      return { ok: true, missing: [] };
    },
  };
}
