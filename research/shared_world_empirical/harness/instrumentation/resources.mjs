export function startResourceSample() {
  const t0 = process.hrtime.bigint();
  const m0 = process.memoryUsage();
  return { t0, m0 };
}

export function endResourceSample(sample) {
  const t1 = process.hrtime.bigint();
  const m1 = process.memoryUsage();
  const wallMs = Number(t1 - sample.t0) / 1e6;
  return {
    wallMs,
    rssBytesPeakProxy: Math.max(sample.m0.rss, m1.rss),
    heapUsedDelta: m1.heapUsed - sample.m0.heapUsed,
    externalDelta: m1.external - sample.m0.external,
    note: 'Node process.memoryUsage / hrtime — not MLCommons Power or facility energy.',
  };
}
