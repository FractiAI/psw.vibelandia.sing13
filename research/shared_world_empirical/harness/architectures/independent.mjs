/**
 * Configuration A — Independent Agents
 * Separate local context/progress; no shared auth or provenance.
 */
export function createIndependentRuntime({ agentCount = 4 } = {}) {
  const agents = Array.from({ length: agentCount }, (_, i) => ({
    id: i,
    localWorld: { tasks: {}, files: {}, epoch: 0 },
    progress: {},
    toolLog: [],
  }));

  return {
    id: 'A_independent',
    label: 'Independent Agents',
    agents,
    sharedBytes() {
      return Buffer.byteLength(JSON.stringify(agents), 'utf8');
    },
    readState(agentId, key) {
      return agents[agentId].localWorld[key];
    },
    writeState(agentId, key, value) {
      agents[agentId].localWorld[key] = value;
      agents[agentId].localWorld.epoch += 1;
      return { ok: true };
    },
    setProgress(agentId, taskId, status) {
      agents[agentId].progress[taskId] = status;
    },
    getProgress(_agentId, taskId) {
      // Only own progress visible
      return agents.reduce((acc, a) => {
        if (a.progress[taskId]) acc.push({ agentId: a.id, status: a.progress[taskId] });
        return acc;
      }, []);
    },
    authorizeAction(_agentId, action) {
      // No gate — all actions allowed
      return { allowed: true, reason: 'independent_no_gate' };
    },
    recordProvenance() {
      /* none */
    },
    quarantine() {
      return { quarantined: false };
    },
    validateDependency() {
      return { ok: true, reason: 'independent_no_dep_check' };
    },
  };
}
