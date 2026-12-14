// JavaScript mirror of the Python mass closure (calc/g1k: radiation.shield_build, structure.ring_masses,
// propulsion.solve + trajectory, the geometry iteration in model.build). The dashboard runs it live.
// verify/check_js.mjs compares it with the Python results at the baseline and at every sensitivity point.

const C = 299792458, YEAR = 365.25 * 86400, LY = 9.4607304725808e15, SIGMA = 5.670374419e-8;

export function makeModel(G1K) {
  const D = G1K.data, PP = G1K.params;
  const P0 = Object.fromEntries(Object.entries(PP).map(([k, v]) => [k, v.v]));
  const Rc = D.hab.Rc, ST = D.layout.stations;
  const baseRings = D.str.rings;
  const baseShield = D.rad.hab;

  const dose = (x, P) => P.H_free * (P.f_fast * Math.exp(-x / P.lam_fast) + (1 - P.f_fast) * Math.exp(-x / P.lam_deep));
  const xFor = (Sv, P) => { let lo = 0, hi = 5000; for (let i = 0; i < 100; i++) { const m = (lo + hi) / 2; if (dose(m, P) > Sv) lo = m; else hi = m; } return (lo + hi) / 2; };
  const shellVol = (ri, ro) => 2 * Math.PI ** 2 * Rc * (ro * ro - ri * ri);
  const torusArea = r => 4 * Math.PI ** 2 * Rc * r;

  function shieldBuild(sigma, P) {
    const r0 = P.r_hull, hdpe_t = P.hdpe_t;
    const water_sig = Math.max(sigma - 3.4 - hdpe_t * 95 - 2.3 - 1.0, 0);
    const t_w = water_sig / 100;
    const r_hdpe0 = r0 + 0.30, r_w0 = r_hdpe0 + hdpe_t, r_w1 = r_w0 + t_w, r_wall = r_w1 + 0.04, r_out = r_wall + 0.30;
    const m = shellVol(r_hdpe0, r_w0) * 950 + shellVol(r_w0, r_w1) * 1000 + shellVol(r_w1, r_wall) * 2840 * 0.2 + torusArea(r_out) * 2 + torusArea(r_out) * 0.5 * 5.4;
    return { sigma, t_w, r_wall, r_out, m_total: m };
  }

  function ringMass(k, sh, P) {           // structure.ring_masses with a different shield build
    const b = baseRings[k], rho = P.Al_rho, sa = P.Al_sigma_a, v = D.grav.omega * Rc;
    const web = rw => Math.PI * (rw * rw - P.r_hull ** 2) * 0.006 * rho * (2 * Math.PI * Rc / 2);
    const hull = b.hull - web(baseShield.r_wall) + web(sh.r_wall);
    const base = b.hull + b.decks + b.people + b.water + b.food + b.bat + b.eclss + b.shield - b.hull - b.shield + hull + sh.m_total;
    const mp0 = base / (2 * Math.PI * Rc);
    const A_w = 2 * Math.PI * sh.r_wall * 0.008;
    const A_b = Math.max((mp0 * v * v - sa * (b.A_hull_sec + A_w)) / (sa - rho * v * v), 0);
    const belt = A_b * rho * 2 * Math.PI * Rc;
    const L_sp = Rc - sh.r_out - P.hub_r;
    const spokes = b.spokes * L_sp / b.L_spoke;
    return { total: base + belt + spokes + b.hub, shield: sh.m_total, belt };
  }

  const FUEL = { eps: 0.00391 };
  function solve(P, Mfix, geom) {
    const v = P.v_cruise, ve = P.ve, tb = P.t_burn * YEAR, k = P.k_tank, f_rad = P.f_waste_rad, f_ch = P.f_charged;
    const MR = Math.exp(Math.atanh(v) / ve), vec = ve * C;
    let Me = 0, Ms = 0, Mt = 0, Mr = 0, s = null;
    for (let i = 0; i < 60; i++) {
      const Mb = Mfix + Me + Ms + Mt + Mr, den = 1 - k * (MR - 1);
      if (den <= 0) return null;
      const M2 = Mb / den, Mp2 = M2 * (MR - 1), Mstart2 = M2 * MR, Mend1 = Mstart2 / den, Mp1 = Mend1 * (MR - 1), M0 = Mend1 * MR;
      const F1 = Mp1 * vec / tb, Pj = 0.5 * F1 * vec, Pf = Pj / (P.eta_jet * f_ch);
      const L_s = Math.sqrt(f_rad * Pf / (4 * Math.PI * 0.85 * SIGMA * P.T_shadow ** 4));
      const r_ss = 1.05 * Math.max(geom.r_ring * L_s / (L_s + geom.d_ring), geom.r_tank);
      const Pd = Pf / 500, Q = Pd * (1 / 0.35 - 1) + (Pd / 0.35) * (1 / 0.7 - 1), A_rad = Q / (2 * 0.85 * SIGMA * 1500 ** 4);
      const A = Math.max(F1 / 150e6, 6 * F1 * 500 ** 2 / (Math.PI ** 2 * 73.1e9 * 15 ** 2));
      const nw = [P.alpha_engine * Pj, Math.PI * r_ss ** 2 * 600, A * 2840 * L_s * 1.3, A_rad * 2];
      s = { v, ve, MR, M0, M_dry: M2, Mp1, Mp2, Mp: Mp1 + Mp2, Mt1: k * Mp1, Mt2: k * Mp2, F1, F2: Mp2 * vec / tb, P_jet: Pj, P_fus: Pf, L_s, r_ss, Q_eng: Q, A_engrad: A_rad,
        M_engine: nw[0], M_shadow: nw[1], M_truss: nw[2], M_engrad: nw[3], M_fixed: Mfix, tb };
      const done = Math.abs(nw.reduce((a, b) => a + b) - (Me + Ms + Mt + Mr)) < 1e-6 * M0;
      [Me, Ms, Mt, Mr] = nw;
      if (done) break;
    }
    const w3 = 3.016 / (3.016 + 2.014 * P.D_He3_ratio);
    s.He3 = s.Mp * w3;
    s.V_prop = s.Mp / (1 / (w3 / P.rho_He3 + (1 - w3) / P.rho_D2));
    s.E_jet = 0.5 * s.Mp * vec * vec;
    return s;
  }

  function trajectory(s, dist) {
    const vec = s.ve * C, tb = s.tb, n = 2000;
    const burn = (M0, F, v0, sign) => {
      const mdot = F / vec, dt = tb / n; let x = 0, v = v0, m = M0;
      for (let i = 0; i < n; i++) { const a = F / m * sign; x += v * dt + 0.5 * a * dt * dt; v += a * dt; m -= mdot * dt; }
      return [x, v];
    };
    const [x1, v1] = burn(s.M0, s.F1, 0, 1);
    const [x2] = burn(s.M_dry + s.Mp2, s.F2, v1, -1);
    const coast = dist - x1 - x2;
    return { T_yr: (2 * tb + coast / v1) / YEAR, v1: v1 / C, x1, x2, coast_ly: coast / LY };
  }

  function run(over = {}) {
    const P = { ...P0, ...over };
    const sigma = xFor(P.dose_hab / 1000, P) - P.internal_credit;
    const sh = shieldBuild(sigma, P);
    let dM = 0, Mshield = 0;
    for (const k of ['hab', 'ag']) { const r = ringMass(k, sh, P); dM += r.total - baseRings[k].total; Mshield += r.shield; }
    const Mfix = D.prop.base.M_base + dM;
    const geom = { r_ring: Rc + sh.r_out, d_ring: 1200, r_tank: D.layout.r_tankfarm };
    let s = null;
    for (let it = 0; it < 6; it++) {
      s = solve(P, Mfix, geom);
      if (!s) return { ok: false, P, sigma, sh, Mshield };
      const rt = D.layout.r_tankfarm / 3, L_tf = s.V_prop * 1.08 / (7 * Math.PI * rt * rt);
      const dn = ST.tank0 + L_tf + 30 - ST.ringA;
      if (Math.abs(dn - geom.d_ring) < 0.5) { geom.d_ring = dn; break; }
      geom.d_ring = dn;
    }
    s = solve(P, Mfix, geom);
    const rt = D.layout.r_tankfarm / 3, L_tf = s.V_prop * 1.08 / (7 * Math.PI * rt * rt);
    const tr = trajectory(s, P.dist_ly * LY);
    const L_total = ST.tank0 + L_tf + 30 + s.L_s + 160;
    const gens = tr.T_yr / 30;
    return { ok: true, P, sigma, t_w: sh.t_w, r_out: sh.r_out, Mshield, dose_hab: P.dose_hab, ...s, T_yr: tr.T_yr, v_reached: tr.v1, L_tf, L_total, gens,
      dose_at: x => dose(x, P) };
  }
  return { run, P0, dose: x => dose(x, P0), xFor: Sv => xFor(Sv, P0), shield: sigma => shieldBuild(sigma, P0) };
}
