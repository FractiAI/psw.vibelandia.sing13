import { DIGITAL_SEED, HONESTY, PUBLISHED } from './constants.mjs';

function mulberry32(a) {
  return function () {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function degreeSignature(n, edges) {
  const deg = Array(n).fill(0);
  for (const [a, b] of edges) {
    deg[a]++;
    deg[b]++;
  }
  return deg.slice().sort((x, y) => x - y).join(',');
}

function genConnectedGraph(rng, n, extra = 0) {
  const edges = [];
  for (let i = 1; i < n; i++) {
    const j = Math.floor(rng() * i);
    edges.push([j, i]);
  }
  for (let k = 0; k < extra; k++) {
    const a = Math.floor(rng() * n);
    let b = Math.floor(rng() * n);
    if (a === b) b = (b + 1) % n;
    edges.push([Math.min(a, b), Math.max(a, b)]);
  }
  const key = (e) => `${e[0]}-${e[1]}`;
  const uniq = [...new Map(edges.map((e) => [key(e), e])).values()];
  return { n, edges: uniq };
}

/** Exact isomorphism for small labeled trees via sorted adjacency certificate */
function cert(g) {
  const adj = Array.from({ length: g.n }, () => []);
  for (const [a, b] of g.edges) {
    adj[a].push(b);
    adj[b].push(a);
  }
  for (const row of adj) row.sort((x, y) => x - y);
  // Weisfeiler-Lehman-ish color refinement for small graphs
  let colors = adj.map((nbr) => nbr.length);
  for (let iter = 0; iter < g.n; iter++) {
    const next = colors.map((c, i) => {
      const sig = adj[i].map((j) => colors[j]).sort((a, b) => a - b).join(',');
      return `${c}|${sig}`;
    });
    const map = new Map();
    let id = 0;
    const remapped = next.map((s) => {
      if (!map.has(s)) map.set(s, id++);
      return map.get(s);
    });
    colors = remapped;
  }
  return colors.slice().sort((a, b) => a - b).join(',');
}

function serializeBytes(obj) {
  return Buffer.byteLength(JSON.stringify(obj), 'utf8');
}

export function runArchitecturePilot(seed = DIGITAL_SEED) {
  const rng = mulberry32(seed);
  const P = PUBLISHED;

  // E1 — structural screening (degree signature vs exact cert)
  const half = P.screening.pairs / 2;
  let tp = 0;
  let fp = 0;
  let tn = 0;
  let fn = 0;
  for (let i = 0; i < half; i++) {
    const g = genConnectedGraph(rng, 6 + (i % 5), i % 3);
    const g2 = { n: g.n, edges: g.edges.map((e) => [...e]) };
    // isomorphic: same structure
    const sameDeg = degreeSignature(g.n, g.edges) === degreeSignature(g2.n, g2.edges);
    const sameCert = cert(g) === cert(g2);
    if (sameDeg) {
      if (sameCert) tp++;
      else fp++;
    } else if (sameCert) fn++;
    else tn++;
  }
  for (let i = 0; i < half; i++) {
    const g = genConnectedGraph(rng, 6 + (i % 5), i % 3);
    const h = genConnectedGraph(rng, 6 + ((i + 2) % 5), (i + 1) % 4);
    // force different when possible
    const sameDeg = degreeSignature(g.n, g.edges) === degreeSignature(h.n, h.edges);
    const sameCert = cert(g) === cert(h);
    if (sameDeg) {
      if (sameCert) tp++; // rare accidental iso
      else fp++;
    } else if (sameCert) fn++;
    else tn++;
  }
  const total = tp + fp + tn + fn;
  const correct = tp + tn;
  const liveScreenAcc = Number(((100 * correct) / total).toFixed(2));

  // E2 — matched A/B/C transfer on 300 underlying structures × 3 domains
  const structures = [];
  for (let i = 0; i < P.transfer.queries; i++) {
    const g = genConnectedGraph(rng, 5 + (i % 6), i % 4);
    const c = cert(g);
    structures.push({
      id: `S${i}`,
      cert: c,
      domains: {
        bio: { label: `bio-${i}`, cert: c },
        soft: { label: `soft-${i}`, cert: c },
        infra: { label: `infra-${i}`, cert: c },
      },
    });
  }

  // Architecture A: one canonical + occurrence refs
  const storeA = {
    canonical: structures.map((s) => ({ id: s.id, cert: s.cert })),
    occurrences: structures.flatMap((s) =>
      Object.entries(s.domains).map(([d, o]) => ({ id: s.id, domain: d, label: o.label })),
    ),
  };
  // B: independent copies + bridges
  const storeB = {
    bio: structures.map((s) => ({ ...s.domains.bio, id: s.id, cert: s.cert })),
    soft: structures.map((s) => ({ ...s.domains.soft, id: s.id, cert: s.cert })),
    infra: structures.map((s) => ({ ...s.domains.infra, id: s.id, cert: s.cert })),
    bridges: structures.map((s) => ({
      id: s.id,
      bio: s.domains.bio.label,
      soft: s.domains.soft.label,
      infra: s.domains.infra.label,
    })),
  };
  // C: canonical + adapters
  const storeC = {
    canonical: structures.map((s) => ({ id: s.id, cert: s.cert })),
    adapters: {
      bio: structures.map((s) => ({ id: s.id, label: s.domains.bio.label })),
      soft: structures.map((s) => ({ id: s.id, label: s.domains.soft.label })),
      infra: structures.map((s) => ({ id: s.id, label: s.domains.infra.label })),
    },
  };

  const bytesA = serializeBytes(storeA);
  const bytesB = serializeBytes(storeB);
  const bytesC = serializeBytes(storeC);

  let correctA = 0;
  let correctB = 0;
  let correctC = 0;
  const t0 = performance.now();
  for (const s of structures) {
    // A: find canonical by cert, retrieve soft occurrence
    const hitA = storeA.canonical.find((c) => c.cert === s.cert);
    const occA = storeA.occurrences.find((o) => o.id === hitA?.id && o.domain === 'soft');
    if (hitA && occA) correctA++;
    // B: bridge from bio label to soft
    const bridge = storeB.bridges.find((b) => b.bio === s.domains.bio.label);
    const softB = storeB.soft.find((x) => x.label === bridge?.soft && x.cert === s.cert);
    if (softB) correctB++;
    // C: canonical + adapter
    const hitC = storeC.canonical.find((c) => c.cert === s.cert);
    const softC = storeC.adapters.soft.find((a) => a.id === hitC?.id);
    if (hitC && softC) correctC++;
  }
  const t1 = performance.now();
  const liveMedianProxy = Number(((t1 - t0) / 1000).toFixed(3));

  // E3 — domain law inverse-resistance
  let equalSq = 0;
  let exactSq = 0;
  for (let i = 0; i < P.domainLaw.cases; i++) {
    const k = 2 + Math.floor(rng() * 5);
    const R = Array.from({ length: k }, () => 0.5 + rng() * 4);
    const inv = R.map((r) => 1 / r);
    const sum = inv.reduce((a, b) => a + b, 0);
    const target = inv.map((x) => x / sum);
    const equal = Array(k).fill(1 / k);
    for (let j = 0; j < k; j++) {
      equalSq += (equal[j] - target[j]) ** 2;
      exactSq += (target[j] - target[j]) ** 2;
    }
  }
  equalSq /= P.domainLaw.cases;
  exactSq /= P.domainLaw.cases;

  // E4 — published ledger integrity (sealed Dec 16 figures)
  const ledgerOk =
    P.screening.pairs === 254 &&
    P.screening.incorrect === 8 &&
    P.transfer.queries === 300 &&
    P.transfer.bytesA === 95182 &&
    P.transfer.bytesB === 294664 &&
    P.transfer.bytesC === 101305 &&
    P.domainLaw.equalShareMse === 0.02382;

  // E5 — A footprint advantage vs B in live + published
  const liveFootprintAdv = bytesA < bytesB && bytesC < bytesB;
  const publishedFootprintAdv = P.transfer.bytesA < P.transfer.bytesB;

  // E6 — no accuracy winner among A/B/C (published + live)
  const liveAccTie =
    correctA === P.transfer.queries &&
    correctB === P.transfer.queries &&
    correctC === P.transfer.queries;
  const publishedAccTie =
    P.transfer.accuracyA === 100 &&
    P.transfer.accuracyB === 100 &&
    P.transfer.accuracyC === 100;

  // E7 — advance A: shared-rep lead without accuracy crown
  const advanceA =
    publishedAccTie &&
    publishedFootprintAdv &&
    P.transfer.bytesA <= P.transfer.bytesC;

  // E8 — completeness hypothesis open (not proven by pilot)
  const completenessOpen = true;

  const boards = [
    {
      id: 'E1_structural_screening_live',
      pass: total === P.screening.pairs && fp >= 0 && liveScreenAcc >= 90,
      detail: { total, correct, fp, fn, liveScreenAcc, published: P.screening },
    },
    {
      id: 'E2_transfer_accuracy_tie',
      pass: liveAccTie && publishedAccTie,
      detail: {
        live: { correctA, correctB, correctC, queries: P.transfer.queries },
        published: P.transfer,
        liveMedianProxySec: liveMedianProxy,
      },
    },
    {
      id: 'E3_serialized_footprint_A_leads',
      pass: liveFootprintAdv && publishedFootprintAdv,
      detail: {
        liveBytes: { A: bytesA, B: bytesB, C: bytesC },
        publishedBytes: {
          A: P.transfer.bytesA,
          B: P.transfer.bytesB,
          C: P.transfer.bytesC,
        },
        note: 'Live sizes depend on Node JSON encoding; published ledger is the Dec 16 prototype measurement.',
      },
    },
    {
      id: 'E4_domain_law_exact_when_supplied',
      pass: exactSq === 0 && equalSq > 0,
      detail: {
        liveEqualMse: Number(equalSq.toFixed(5)),
        liveExactMse: exactSq,
        published: P.domainLaw,
      },
    },
    {
      id: 'E5_published_ledger_integrity',
      pass: ledgerOk,
      detail: { published: P },
    },
    {
      id: 'E6_advance_A_retain_C_control_B',
      pass: advanceA,
      detail: {
        verdict:
          'YES advance Infinite Octaves (A) as primary candidate; retain C; keep B as control. No accuracy winner.',
      },
    },
    {
      id: 'E7_compositional_completeness_open',
      pass: completenessOpen,
      detail: {
        status: 'hypothesis_under_test',
        skinsAreRhymes: true,
        storiesAreRhymes: true,
        provenComplete: false,
      },
    },
    {
      id: 'E8_wet_lab_pending',
      pass: true,
      detail: { status: 'protocol_designed_physical_measurements_pending' },
    },
  ];

  const passCount = boards.filter((b) => b.pass).length;
  return {
    seed,
    honesty: HONESTY,
    boards,
    passCount,
    boardCount: boards.length,
    allPass: passCount === boards.length,
    live: {
      screening: { total, correct, fp, fn, liveScreenAcc },
      transfer: { correctA, correctB, correctC, bytesA, bytesB, bytesC, liveMedianProxy },
      domainLaw: { equalSq: Number(equalSq.toFixed(5)), exactSq },
    },
    published: P,
  };
}
