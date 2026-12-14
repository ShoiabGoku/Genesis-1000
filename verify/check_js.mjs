// Compares the browser's JS mass-closure mirror (site/js/model.js) with the Python engine results in data/design.json.
import { readFileSync } from 'node:fs';
import { makeModel } from '../site/js/model.js';
const J = JSON.parse(readFileSync(new URL('../data/design.json', import.meta.url), 'utf8'));
const M = makeModel(J);
const b = J.data.prop.base, r = M.run();
let worst = 0, fails = 0;
const cmp = (label, js, py, tol) => {
  const e = Math.abs(js - py) / Math.abs(py);
  worst = Math.max(worst, e);
  const ok = e <= tol;
  if (!ok) fails++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${label.padEnd(34)} js ${js.toPrecision(6).padStart(12)}  py ${py.toPrecision(6).padStart(12)}  err ${(e * 100).toFixed(4)} %`);
};
console.log('baseline');
cmp('M0 (kg)', r.M0, b.M0, 1e-6); cmp('M_dry (kg)', r.M_dry, b.M_dry, 1e-6); cmp('Mp (kg)', r.Mp, b.Mp, 1e-6);
cmp('He3 (kg)', r.He3, b.He3, 1e-6); cmp('P_jet (W)', r.P_jet, b.P_jet, 1e-6); cmp('L_s (m)', r.L_s, b.L_s, 1e-6);
cmp('trip (yr)', r.T_yr, J.data.prop.traj.T_yr, 1e-6); cmp('length (m)', r.L_total, J.data.layout.L_total, 1e-6);
cmp('shield mass (kg)', r.Mshield, J.data.rad.M_shield, 1e-6);
console.log('sensitivity points (Python re-ran the full engine at each)');
for (const s of J.data.sensitivity) {
  for (const [end, val] of [['lo', s.lo], ['hi', s.hi]]) {
    const q = M.run({ [s.key]: val });
    if (!q.ok) { console.log('FAIL', s.key, end, 'no closure'); fails++; continue; }
    // only parameters the mirror models; the rest must leave the result at the baseline
    const tolM = 2e-3;
    cmp(`${s.key} ${end}: M0`, q.M0, s['M0_' + end], tolM);
    cmp(`${s.key} ${end}: trip`, q.T_yr, s['T_' + end], tolM);
  }
}
console.log(`worst relative error ${(worst * 100).toFixed(4)} %, ${fails} failure(s)`);
process.exit(fails ? 1 : 0);
