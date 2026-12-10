/**
 * Configuration B — Conventional Shared Memory
 * Shared bag + shared progress; no provenance, auth, quarantine, or dependency validation.
 */
export function createConventionalSharedRuntime({ agentCount = 4 } = {}) {
  const shared = { tasks: {}, files: {}, notes: {}, epoch: 0 };
  const progress = {};
  const agents = Array.from({ length: agentCount }, (_, i) => ({ id: i, toolLog: [] }));

  return {
    id: 'B_conventional_shared',
    label: 'Conventional Shared Memory',
    agents,
    shared,
    progress,
    sharedBytes() {
      return Buffer.byteLength(JSON.stringify({ shared, progress, agents }), 'utf8');
    },
    readState(_agentId, key) {
      return shared[key];
    },
    writeState(_agentId, key, value) {
      shared[key] = value;
      shared.epoch += 1;
      return { ok: true };
    },
    setProgress(_agentId, taskId, status) {
      progress[taskId] = status;
    },
    getProgress(_agentId, taskId) {
      return progress[taskId] ? [{ status: progress[taskId] }] : [];
    },
    authorizeAction(_agentId, action) {
      return { allowed: true, reason: 'shared_memory_no_gate' };
    },
    recordProvenance() {
      /* none */
    },
    quarantine() {
      return { quarantined: false };
    },
    validateDependency(task) {
      // Soft: ignore missing deps
      return { ok: true, reason: 'shared_memory_skips_deps', missing: task.dependsOn || [] };
    },
  };
}
