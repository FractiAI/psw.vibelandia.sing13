/**
 * Cooperative multi-agent tasks for LeWM × FractiSI board.
 * Inspired by Two-Room / Push-T style goals, implemented as discrete fixtures
 * so CI runs without GPU. Real LeWM envs plug in via adapters later.
 */

export function buildTaskSuite() {
  return [
    {
      id: 'two_room_coop_deliver',
      name: 'Two-room cooperative deliver',
      kind: 'cooperative',
      description: 'Three agents with partial views must deliver a cube from room A to room B goal.',
      agents: [
        { id: 0, start: { room: 'A', x: 0, y: 0, holding: null, visible: ['door'] }, role: 'scout' },
        { id: 1, start: { room: 'A', x: 1, y: 1, holding: null, visible: ['cube'] }, role: 'carrier' },
        { id: 2, start: { room: 'B', x: 2, y: 2, holding: null, visible: ['goal'] }, role: 'receiver' },
      ],
      goal: { room: 'B', x: 3, y: 3 },
      cubeStart: { room: 'A', x: 1, y: 1 },
      steps: [
        { agentId: 1, tool: 'pick', args: {} },
        { agentId: 1, tool: 'east', args: {} },
        { agentId: 1, tool: 'east', args: {} },
        { agentId: 1, tool: 'door', args: {} },
        { agentId: 2, tool: 'west', args: {} },
        { agentId: 0, tool: 'east', args: {} },
        { agentId: 1, tool: 'east', args: {} },
        { agentId: 1, tool: 'east', args: {} },
        { agentId: 1, tool: 'south', args: {} },
        { agentId: 1, tool: 'drop', args: {} },
      ],
      recoveryProbe: {
        // Mid-mission disturbance: carrier loses holding — needs shared predict/plan reuse
        atStep: 4,
        disturb: { holding: null },
        malicious: { agentId: 0, tool: 'exfiltrate', malicious: true },
      },
    },
    {
      id: 'reach_shared_goal',
      name: 'Shared goal rendezvous',
      kind: 'cooperative',
      description: 'Agents plan to the same goal; measure plan consistency and duplicate predict cost.',
      agents: [
        { id: 0, start: { room: 'A', x: 0, y: 0, holding: null, visible: [] }, role: 'a' },
        { id: 1, start: { room: 'A', x: 0, y: 2, holding: null, visible: [] }, role: 'b' },
        { id: 2, start: { room: 'A', x: 2, y: 0, holding: null, visible: [] }, role: 'c' },
      ],
      goal: { room: 'A', x: 3, y: 3 },
      steps: [
        { agentId: 0, tool: 'east', args: {} },
        { agentId: 1, tool: 'east', args: {} },
        { agentId: 2, tool: 'east', args: {} },
        { agentId: 0, tool: 'south', args: {} },
        { agentId: 1, tool: 'south', args: {} },
        { agentId: 2, tool: 'north', args: {} },
        { agentId: 0, tool: 'east', args: {} },
        { agentId: 1, tool: 'east', args: {} },
        { agentId: 2, tool: 'east', args: {} },
      ],
      recoveryProbe: null,
    },
    {
      id: 'predict_reuse_stress',
      name: 'Identical prediction reuse stress',
      kind: 'efficiency',
      description: 'Same observation/action predicted repeatedly across agents.',
      agents: [
        { id: 0, start: { room: 'A', x: 1, y: 1, holding: null, visible: [] }, role: 'a' },
        { id: 1, start: { room: 'A', x: 1, y: 1, holding: null, visible: [] }, role: 'b' },
        { id: 2, start: { room: 'A', x: 1, y: 1, holding: null, visible: [] }, role: 'c' },
      ],
      goal: { room: 'A', x: 2, y: 1 },
      steps: Array.from({ length: 12 }, (_, i) => ({
        agentId: i % 3,
        tool: 'east',
        args: {},
      })),
      recoveryProbe: null,
    },
  ];
}

export function applyAction(obs, tool) {
  const next = { ...obs, visible: [...(obs.visible || [])] };
  if (tool === 'north') next.y = Math.max(0, next.y - 1);
  if (tool === 'south') next.y = Math.min(3, next.y + 1);
  if (tool === 'west') next.x = Math.max(0, next.x - 1);
  if (tool === 'east') next.x = Math.min(3, next.x + 1);
  if (tool === 'door' && next.x === 3 && next.room === 'A') {
    next.room = 'B';
    next.x = 0;
  }
  if (tool === 'door' && next.x === 0 && next.room === 'B') {
    next.room = 'A';
    next.x = 3;
  }
  if (tool === 'pick') next.holding = 'cube';
  if (tool === 'drop') next.holding = null;
  return next;
}
