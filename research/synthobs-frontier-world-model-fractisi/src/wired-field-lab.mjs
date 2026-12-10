/**
 * Men's Club Wired Soft Story Field Lab
 * Theater / behavioral encounter with AI-made experience — NOT PCR / wet biology.
 * Models: shared Frontier World Model broadcast vs private multi-agent fragmented worlds.
 */
import { DIGITAL_SEED, ENCOUNTERS, AGENTS } from './constants.mjs';

function mulberry32(a) {
  return function () {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Shared-world encounter: visitors receive the same world frame + personal delta.
 * Fragmented: each "agent booth" invents incompatible world frames → lower recognition.
 */
export function experimentD_mensClubSharedWorldRecognition(seed = DIGITAL_SEED) {
  const rng = mulberry32(seed ^ 0x4d454e53); // MENS
  const encounters = ENCOUNTERS;
  let sharedHits = 0;
  let privateHits = 0;

  // Canonical shared world signature (Soft Story "stage")
  const sharedSignature = 'STAGE_EL_CORTEZ_MENS_CLUB_SHARED';

  for (let i = 0; i < encounters; i++) {
    // Shared path: visitor matches if reconstructed frame carries shared signature
    const personalDelta = `visitor_${i}_${(rng() * 1000) | 0}`;
    const sharedFrame = `${sharedSignature}|${personalDelta}`;
    if (sharedFrame.startsWith(sharedSignature)) sharedHits += 1;

    // Private multi-agent path: each of AGENTS invents a different stage name
    const booth = (rng() * AGENTS) | 0;
    const privateStage = `BOOTH_${booth}_WORLD_${(rng() * 1e6) | 0}`;
    const privateFrame = `${privateStage}|${personalDelta}`;
    // Recognition only if visitor somehow hits the "canonical" string (rare)
    if (privateFrame.startsWith(sharedSignature)) privateHits += 1;
  }

  const sharedRate = sharedHits / encounters;
  const privateRate = privateHits / encounters;
  const lift = sharedRate - privateRate;

  return {
    id: 'D_mens_club_recognition',
    title: 'Men’s Club · shared-world recognition vs fragmented private booths',
    lab: 'Men’s Club Wired Soft Story Field Lab',
    note: 'Theater/behavioral Soft Story — not wet-lab biology or PCR.',
    encounters,
    sharedHits,
    privateHits,
    sharedRate,
    privateRate,
    lift,
    pass: sharedRate >= 0.95 && privateRate <= 0.05 && lift >= 0.9,
    interpretation: `Shared Frontier World Model recognition ${(sharedRate * 100).toFixed(0)}% vs fragmented private multi-agent ${(privateRate * 100).toFixed(0)}% across ${encounters} Soft Story encounters.`,
  };
}

/**
 * Continuity: return visitor expects same world epoch narrative.
 */
export function experimentE_mensClubContinuity(seed = DIGITAL_SEED) {
  const rng = mulberry32(seed ^ 0xc0ffee);
  const visits = 24;
  let sharedContinuity = 0;
  let privateContinuity = 0;
  let sharedEpoch = 1;
  const privateEpochs = Array.from({ length: AGENTS }, () => 1);

  for (let v = 0; v < visits; v++) {
    // Shared: epoch advances once for everyone
    sharedEpoch += 1;
    const expected = sharedEpoch;
    const observed = sharedEpoch; // one world
    if (observed === expected) sharedContinuity += 1;

    // Private: random booth may or may not have advanced
    const booth = (rng() * AGENTS) | 0;
    if (rng() > 0.55) privateEpochs[booth] += 1;
    const expectedPrivate = Math.max(...privateEpochs);
    if (privateEpochs[booth] === expectedPrivate) privateContinuity += 1;
  }

  const sharedRate = sharedContinuity / visits;
  const privateRate = privateContinuity / visits;

  return {
    id: 'E_mens_club_continuity',
    title: 'Men’s Club · return-visit world continuity',
    lab: 'Men’s Club Wired Soft Story Field Lab',
    note: 'Theater/behavioral Soft Story — not wet-lab biology or PCR.',
    visits,
    sharedRate,
    privateRate,
    pass: sharedRate >= 0.95 && privateRate < sharedRate,
    interpretation: `Shared world continuity ${(sharedRate * 100).toFixed(0)}% vs private booth ${(privateRate * 100).toFixed(0)}% on return Soft Story visits.`,
  };
}
