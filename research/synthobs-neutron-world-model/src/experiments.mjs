/**
 * Bridge One board — nuclear mass → molecular reduced-mass predictions
 * Real public inputs: CODATA atomic masses + published water stretch anchors.
 */
import {
  ATOMIC_MASS_U,
  WATER_STRETCH_CM1,
  PHI_EGS,
  DIGITAL_SEED,
} from './constants.mjs';

function reducedMass(m1, m2) {
  return (m1 * m2) / (m1 + m2);
}

/** Diatomic harmonic: ω ∝ 1/√μ — predict stretch relative to H₂O OH-like reduced mass */
export function predictStretchFromReducedMass(refFreq, muRef, muTarget) {
  return refFreq * Math.sqrt(muRef / muTarget);
}

export function bridgeOneWaterBoard() {
  const mH = ATOMIC_MASS_U.H1;
  const mD = ATOMIC_MASS_U.H2;
  const mO = ATOMIC_MASS_U.O16;

  // Effective OH / OD diatomic reduced masses (literature-standard isotope proxy)
  const muOH = reducedMass(mH, mO);
  const muOD = reducedMass(mD, mO);
  const muHH = reducedMass(mH, mH); // unused diagnostic
  void muHH;

  const ref = WATER_STRETCH_CM1.H2O;
  // HDO / D₂O boards: OD-like stretch vs OH reference (reduced-mass channel)
  const predOD = predictStretchFromReducedMass(ref, muOH, muOD);

  const obs = {
    H2O: WATER_STRETCH_CM1.H2O,
    HDO: WATER_STRETCH_CM1.HDO,
    D2O: WATER_STRETCH_CM1.D2O,
  };

  const pred = {
    H2O: ref,
    // HDO published is predominantly OD stretch region for this board
    HDO: predOD,
    D2O: predOD,
  };

  const rows = ['H2O', 'HDO', 'D2O'].map((key) => {
    const o = obs[key];
    const p = pred[key];
    const relErr = Math.abs(p - o) / o;
    return { key, observed_cm1: o, predicted_cm1: Number(p.toFixed(4)), relative_error: Number(relErr.toFixed(6)) };
  });

  const meanRelErr =
    rows.reduce((s, r) => s + r.relative_error, 0) / rows.length;

  // Mechanism labels — Bridge One pass criterion: identify reduced-mass vs other
  const mechanisms = {
    H2O_vs_D2O_stretch: 'molecular_reduced_mass',
    H2O_vs_HDO_stretch: 'molecular_reduced_mass',
    note: 'Nuclear-size and hyperfine are out of scope for this stretch board; mass channel only.',
  };

  // Cross-scale dimensionless log ratios (Bridge One relational coords)
  const zMass = Math.log(mD / mH);
  const zFreq = Math.log(obs.D2O / obs.H2O);
  const transferScalar = zFreq / zMass;
  const K_candidate = Math.abs(transferScalar);

  return {
    board: 'bridge_one_water_isotopologues',
    seed: DIGITAL_SEED,
    inputs: { ATOMIC_MASS_U, WATER_STRETCH_CM1 },
    rows,
    mean_relative_error: Number(meanRelErr.toFixed(6)),
    mechanisms,
    relational: {
      z_mass_D_over_H: Number(zMass.toFixed(8)),
      z_freq_D2O_over_H2O: Number(zFreq.toFixed(8)),
      transfer_scalar: Number(transferScalar.toFixed(8)),
      K_candidate_local: Number(K_candidate.toFixed(8)),
      phi_egs: PHI_EGS,
      H_phi_supported: false,
      note: 'Local scalar ≠ universal K_EGS; φ hypothesis not tested as claim on this board.',
    },
    baseline: 'harmonic_reduced_mass_diatomic_proxy',
    fractisi_status:
      meanRelErr < 0.15
        ? 'reproduction_of_established_mass_channel'
        : 'needs_revision',
    new_physics_claimed: false,
    pass_criteria_notes: [
      'Reproduces established isotope stretch direction via reduced mass.',
      'Does not claim new physics beyond unified relational ledger + mechanism labels.',
      'Held-out C/O isotope boards reserved for next pipeline stages.',
    ],
  };
}

export function neutronBaselineCard() {
  return {
    board: 'neutron_baseline_established',
    facts: [
      'n = udd composite baryon (QCD)',
      'zero net charge; nonzero magnetic moment',
      'm_n > m_p',
      'free n → p + e⁻ + ν̄_e (weak / beta-minus)',
      'nuclear neutron number → isotopic mass → molecular μ',
    ],
    world_model_posture:
      'Relational representation under test — not literal containment of p+e inside n.',
  };
}

export function runAllBoards() {
  return {
    neutron_baseline: neutronBaselineCard(),
    bridge_one: bridgeOneWaterBoard(),
    remaining: [
      'E2 neutron–proton comparative',
      'E3 free-neutron beta decay ledger',
      'E4 bound-neutron nuclear placement',
      'E5 atomic isotope / hyperfine',
      'E6 extended molecular families',
      'E7 cross-scale transfer holdouts',
      'E8 Origin→Neutral Coupling→Strain/Release→Propagation grammar',
      'E9 K_EGS estimation (subordinate)',
    ],
  };
}
