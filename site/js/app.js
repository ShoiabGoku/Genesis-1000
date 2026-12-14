// GENESIS-1000 site. Everything shown is read from window.G1K (data/design.js, written by calc/run_all.py).
import { makeModel } from './model.js';

const G = window.G1K, D = G.data, S = D.summary;
const SHEETS = Object.fromEntries(G.sheets.map(s => [s.id, s]));
const MODEL = makeModel(G);
const $ = (q, r = document) => r.querySelector(q), $$ = (q, r = document) => [...r.querySelectorAll(q)];
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const nf = (x, d = 0) => Number(x).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
const SUP = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
const sci = (x, d = 1) => { if (!x) return '0'; const e = Math.floor(Math.log10(Math.abs(x))), m = x / 10 ** e; return `${m.toFixed(d)} × 10${String(e).replace(/./g, c => SUP[c])}`; };
const num = x => {                         // general number for tables
  if (typeof x !== 'number' || !isFinite(x)) return esc(x);
  const a = Math.abs(x);
  if (a === 0) return '0';
  if (a >= 1e7 || a < 1e-3) return sci(x, 2);
  if (Number.isInteger(x)) return nf(x);
  const d = a >= 1000 ? 0 : a >= 100 ? 1 : a >= 10 ? 2 : a >= 1 ? 3 : 4;
  return nf(x, d).replace(/(\.\d*?)0+$/, '$1').replace(/\.$/, '');
};
const Mt = kg => `${(kg / 1e9).toFixed(2)} Mt`, kt = kg => `${nf(kg / 1e6)} kt`;
const tip = $('#tip');
const showTip = (e, html) => { tip.innerHTML = html; tip.hidden = false; const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8); tip.style.left = x + 'px'; tip.style.top = (e.clientY + 16) + 'px'; };
const hideTip = () => { tip.hidden = true; };

// ------------------------------------------------------------------ numbers quoted in the page text
const P = D.prop.base;
const K = {
  M0: Mt(S.M0), Mp: Mt(S.Mp), He3: Mt(S.He3), trip: `${Math.round(S.T_trip)} years`, gens: nf(S.gens), L: `${(S.L / 1000).toFixed(2)} km`,
  sigma: `${Math.round(S.sigma)} g/cm²`, dose: `${S.dose} mSv a year`, tw: `${D.rad.hab.t_w.toFixed(1)} m`, shieldPct: `${Math.round(S.M_shield / S.M_dry * 100)} %`,
  mrNeed: `${(S.Mp / S.M_dry).toFixed(1)} t`, Ejet: `${sci(P.E_jet)} J`, Ne: nf(S.Ne), Acrop: `${nf(D.ag.A)} m²`, Plight: `${(D.ag.P_light / 1e6).toFixed(1)} MW`,
  Pavg: `${(S.P_avg / 1e6).toFixed(1)} MWe`, Ppeak: `${(D.power.P_peak / 1e6).toFixed(1)} MWe`, unit: `${D.power.unit.toFixed(0)} MWe`, O2pl: `${nf(D.ecl.O2_pl)} kg`,
  tb: `${S.t_burn} years`, v: `${S.v} c`, ve: `${S.ve} c`, dist: `${D.dest.d_ly} light years`, instel: `${Math.round(D.dest.S * 100)} %`,
  Ls: `${(S.L_s / 1000).toFixed(2)} km`, cfgPenalty: `${((D.rad.M_shield - D.cfg.M[1]) / 1e9).toFixed(2)} Mt`,
  ringMass: Mt(D.str.rings.hab.total), vtube: `${D.str.rings.hab.v.toFixed(0)} m/s`, hoop: `${(D.str.rings.hab.T_hoop / 1e9).toFixed(2)} GN`,
  feEls: nf(D.fe.B.n_el), Rreq: `${D.grav.R_req.toFixed(1)} m`, R: `${D.grav.R} m`, rpm: `${D.grav.rpm.toFixed(2)} rpm`, period: `${D.grav.period.toFixed(0)} s`,
  netArea: `${nf(D.hab.net)} m²`, perPerson: `${Math.round(D.hab.net / S.pop)} m²`, popMin: nf(D.pop.mc_min), popMax: nf(D.pop.mc_max), NeRand: nf(D.pop.Ne_poisson),
  agFill: `${Math.round(D.hab.ag_fill * 100)} %`, kcal: `${nf(D.food.E_pc)} kcal`, t5000: `${D.ecl.t_5000.toFixed(1)} days`, tO2: `${Math.round(D.ecl.t_O2)} days`,
  pShort: sci(D.ecl.p_short), waterProc: `${nf((D.water.Q_dom + D.water.Q_vap + D.water.Q_tr + D.water.Q_urine) / 1000)} t`,
  waterLoss: `${(D.water.loss / 1000).toFixed(2)} t a day`, shieldWater: Mt(D.rad.water), buf: `${Math.round(D.thermal.hab.buf)} days`,
  Prad: `${Math.round(P.f_rad * P.P_fus / 1e12)} TW`, Qeng: `${(P.Q_eng / 1e12).toFixed(1)} TW`, Aengrad: `${(P.A_engrad / 1e6).toFixed(1)} km²`,
};
for (const el of $$('[data-k]')) el.textContent = K[el.dataset.k] ?? '—';
$('#gen').textContent = G.generated;

// ------------------------------------------------------------------ small renderers
const table = (cols, rows, numCols = []) => `<thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows.map(r =>
  `<tr>${r.map((v, i) => `<td${typeof v === 'number' || numCols.includes(i) ? ' class="num"' : ''}>${typeof v === 'number' ? num(v) : esc(v)}</td>`).join('')}</tr>`).join('')}</tbody>`;
const bars = (rows, max) => rows.map(r => `<div class="bar${r.hl ? ' hl' : ''}"><span class="n">${esc(r.n)}${r.sub ? `<br><small>${esc(r.sub)}</small>` : ''}</span>` +
  `<span class="tr"><span class="f" style="width:${Math.max(0.4, Math.min(100, r.v / max * 100)).toFixed(2)}%;--c:${r.c || 'var(--hull)'}"></span></span><span class="val">${esc(r.val)}</span></div>`).join('');
const stats = rows => rows.map(([v, u, l, chg]) => `<div><div class="v">${esc(v)}<small>${esc(u || '')}</small></div><div class="l">${esc(l)}</div>${chg || ''}</div>`).join('');
const human = s => s.replace(/_/g, ' ').replace(/^./, c => c.toUpperCase());

// calculation sheets: summary now, body when first opened
function sheetBody(s) {
  let h = `<p>${esc(s.purpose)}</p>`;
  if (s.inputs.length) h += `<h4>Inputs</h4><div class="scroll"><table class="data stack"><thead><tr><th>Input</th><th>Value</th><th>Unit</th><th>Status</th><th>Source or basis</th></tr></thead><tbody>${s.inputs.map(i =>
    `<tr><td>${esc(i.label)}</td><td class="num">${num(i.value)}${i.lo != null ? `<br><span class="kind">range ${num(i.lo)} to ${num(i.hi)}</span>` : ''}</td><td>${esc(i.unit)}</td><td><span class="kind">${esc(i.kind)}</span></td><td>${esc(i.src)}</td></tr>`).join('')}</tbody></table></div>`;
  if (s.equations.length) h += `<h4>Equations</h4>${s.equations.map(e => `<div class="eq"><i>${esc(e.label)}</i>${esc(e.expr)}</div>`).join('')}`;
  if (s.assumptions.length) h += `<h4>Assumptions</h4><ul>${s.assumptions.map(a => `<li>${esc(a)}</li>`).join('')}</ul>`;
  if (s.results.length) h += `<h4>Results</h4><div class="scroll"><table class="data stack"><thead><tr><th>Result</th><th>Value</th><th>Unit</th><th>Note</th></tr></thead><tbody>${s.results.map(r =>
    `<tr><td>${esc(r.label)}</td><td class="num">${num(r.value)}</td><td>${esc(r.unit)}</td><td>${esc(r.note)}</td></tr>`).join('')}</tbody></table></div>`;
  if (s.interpretation.length) h += `<h4>Interpretation</h4><ul>${s.interpretation.map(a => `<li>${esc(a)}</li>`).join('')}</ul>`;
  for (const t of s.tables) h += `<h4>${esc(human(t.name))}</h4><div class="scroll"><table class="data">${table(t.columns, t.rows)}</table></div>`;
  if (s.uncertainty.length) h += `<h4>Uncertainty</h4><ul>${s.uncertainty.map(a => `<li>${esc(a)}</li>`).join('')}</ul>`;
  if (s.refs.length) h += `<h4>References</h4><ul>${s.refs.map(a => `<li>${esc(a)}</li>`).join('')}</ul>`;
  return h;
}
const sheetCard = s => `<details class="sheet" data-id="${esc(s.id)}"><summary><b>${esc(s.id)}</b><span>${esc(s.title)}</span><em>${esc(s.system)}</em></summary><div class="sbody"></div></details>`;
document.addEventListener('toggle', e => {
  const d = e.target;
  if (d.matches?.('details.sheet') && d.open && !d.querySelector('.sbody').childElementCount) d.querySelector('.sbody').innerHTML = sheetBody(SHEETS[d.dataset.id]);
}, true);
for (const el of $$('[data-sheets]')) {
  const ids = el.dataset.sheets.split(' ').filter(id => SHEETS[id]);
  el.innerHTML = `<h2>Calculation sheets</h2>${ids.map(id => sheetCard(SHEETS[id])).join('')}`;
}

// ------------------------------------------------------------------ SVG charts drawn at their own width
function chart(el, build) {
  el._build = build;
  const draw = () => { const W = el.clientWidth, H = el.clientHeight; if (W > 0) el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img">${el._build(W, H)}</svg>`; };
  if (!el._ro) { el._ro = new ResizeObserver(draw); el._ro.observe(el); }
  draw();
}
function axisScale(ax, a, b) {
  if (ax.log) { const l0 = Math.log10(ax.min), l1 = Math.log10(ax.max); return v => a + (Math.log10(Math.max(v, ax.min * 1e-3)) - l0) / (l1 - l0) * (b - a); }
  return v => a + (v - ax.min) / (ax.max - ax.min) * (b - a);
}
function ticks(ax, n = 5) {
  if (ax.ticks) return ax.ticks;
  if (ax.log) { const t = []; for (let e = Math.ceil(Math.log10(ax.min) - 1e-9); e <= Math.floor(Math.log10(ax.max) + 1e-9); e++) t.push(10 ** e); return t; }
  const raw = (ax.max - ax.min) / n, p = 10 ** Math.floor(Math.log10(raw)), st = [1, 2, 2.5, 5, 10].map(k => k * p).find(k => k >= raw);
  const t = []; for (let v = Math.ceil(ax.min / st - 1e-9) * st; v <= ax.max + st * 1e-6; v += st) t.push(+v.toPrecision(10)); return t;
}
function lineChart(el, c) {
  chart(el, (W, H) => {
    const m = { l: 58, r: c.y2 ? 58 : 18, t: 14, b: 40 };
    const X = axisScale(c.x, m.l, W - m.r), Y = axisScale(c.y, H - m.b, m.t), Y2 = c.y2 ? axisScale(c.y2, H - m.b, m.t) : null;
    const fx = c.x.fmt || num, fy = c.y.fmt || num;
    let s = '';
    for (const t of ticks(c.y)) s += `<line class="gr" x1="${m.l}" x2="${W - m.r}" y1="${Y(t)}" y2="${Y(t)}"/><text x="${m.l - 7}" y="${Y(t) + 4}" text-anchor="end">${esc(fy(t))}</text>`;
    if (Y2) for (const t of ticks(c.y2)) s += `<text x="${W - m.r + 7}" y="${Y2(t) + 4}">${esc((c.y2.fmt || num)(t))}</text>`;
    const xt = ticks(c.x, Math.max(2, Math.floor((W - m.l - m.r) / 90)));
    for (const t of xt) s += `<line class="ax" x1="${X(t)}" x2="${X(t)}" y1="${H - m.b}" y2="${H - m.b + 5}"/><text x="${X(t)}" y="${H - m.b + 19}" text-anchor="middle">${esc(fx(t))}</text>`;
    s += `<line class="ax" x1="${m.l}" x2="${W - m.r}" y1="${H - m.b}" y2="${H - m.b}"/>`;
    s += `<text x="${(m.l + W - m.r) / 2}" y="${H - 4}" text-anchor="middle">${esc(c.x.label)}</text>`;
    s += `<text transform="translate(13 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle">${esc(c.y.label)}</text>`;
    if (Y2) s += `<text transform="translate(${W - 8} ${(m.t + H - m.b) / 2}) rotate(90)" text-anchor="middle">${esc(c.y2.label)}</text>`;
    for (const z of c.zones || []) s += `<rect x="${X(z.x0)}" width="${Math.max(0, X(z.x1) - X(z.x0))}" y="${m.t}" height="${H - m.b - m.t}" fill="${z.c}"/>` + (z.label ? `<text x="${(X(z.x0) + X(z.x1)) / 2}" y="${m.t + 14}" text-anchor="middle" class="t" style="fill:${z.tc || '#cfd3d8'}">${esc(z.label)}</text>` : '');
    for (const b of c.bands || []) s += `<path d="M${b.pts.map(p => `${X(p[0]).toFixed(1)},${Y(p[2]).toFixed(1)}`).join('L')}L${b.pts.slice().reverse().map(p => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('L')}Z" fill="${b.c}"/>`;
    for (const h of c.hlines || []) s += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(h.y)}" y2="${Y(h.y)}" stroke="${h.c}" stroke-dasharray="5 4"/><text x="${W - m.r - 4}" y="${Y(h.y) - 5}" text-anchor="end" class="t">${esc(h.label)}</text>`;
    for (const v of c.vlines || []) s += `<line x1="${X(v.x)}" x2="${X(v.x)}" y1="${m.t}" y2="${H - m.b}" stroke="${v.c}" stroke-dasharray="5 4"/><text x="${X(v.x) + 5}" y="${m.t + 12}" class="t">${esc(v.label)}</text>`;
    for (const sr of c.series) {
      const Ys = sr.y2 ? Y2 : Y;
      s += `<path d="M${sr.pts.map(p => `${X(p[0]).toFixed(1)},${Ys(p[1]).toFixed(1)}`).join('L')}" fill="none" stroke="${sr.c}" stroke-width="${sr.w || 2}"${sr.dash ? ` stroke-dasharray="${sr.dash}"` : ''}/>`;
      if (sr.label) { const p = sr.pts[sr.at ?? sr.pts.length - 1]; s += `<text x="${X(p[0]) + (sr.dx ?? 6)}" y="${Ys(p[1]) + (sr.dy ?? -6)}" class="t" text-anchor="${sr.anchor || 'start'}" style="fill:${sr.c}">${esc(sr.label)}</text>`; }
    }
    for (const p of c.points || []) {
      const Ys = p.y2 ? Y2 : Y;
      s += `<circle cx="${X(p.x)}" cy="${Ys(p.y)}" r="${p.r || 5}" fill="${p.c}" stroke="#0f1114" stroke-width="2"/>`;
      if (p.label) s += `<text x="${X(p.x) + (p.dx ?? 9)}" y="${Ys(p.y) + (p.dy ?? 4)}" class="t" text-anchor="${p.anchor || 'start'}">${esc(p.label)}</text>`;
    }
    return s;
  });
}

// ------------------------------------------------------------------ ship side elevation, to scale
const GEO = D.geometry, CO = Object.fromEntries(GEO.comps.map(c => [c.id, c])), [RH, RA] = GEO.rings, ST = GEO.stations;
const MATCH = {
  ringH: /^Residential ring/, ringA: /^Agricultural ring/, spine: /^Central spine|^Two despun hub|^Attitude control/,
  core: /^Core module hull|^Core crewed|^Spares|^Strategic food|^LOX reserve|^Settlement cargo/, fwd_shield: /^Forward erosion/,
  fwd: /^Forward section|^Arrival fleet/, power: /^Power section/, shadow: /^Shadow shield/, truss: /^Standoff truss/,
  engrad: /^Engine liquid-droplet/, engine: /^Fusion engine/, tanks2: /^Deceleration-phase tanks/,
};
const MOD = {
  fwd_shield: ['Forward erosion shield', 'structure'], fwd: ['Forward section: command and arrival fleet', 'destination'], spine: ['Central spine (does not spin)', 'architecture'],
  ringH: ['Residential ring H', 'habitation'], core: ['Core module: workshops, vault, stores', 'manufacturing'], ringA: ['Agricultural ring A', 'agriculture'],
  power: ['Fission power section', 'energy'], tanks2: ['Tank farm, braking fuel (kept)', 'propulsion'], tanks1: ['Tank farm, acceleration fuel (dropped)', 'propulsion'],
  shadow: ['Shadow shield', 'propulsion'], truss: ['Standoff truss', 'structure'], engrad: ['Engine waste-heat radiators', 'thermal'], engine: ['Fusion engine and magnetic nozzle', 'propulsion'],
};
for (const id in MOD) {
  const items = D.mass.items.filter(i => MATCH[id] && MATCH[id].test(i.name));
  MOD[id].mass = id === 'tanks1' ? P.Mt1 : items.reduce((a, i) => a + i.m, 0);
  if (id === 'tanks2') MOD[id].fuel = P.Mp2;
  if (id === 'tanks1') MOD[id].fuel = P.Mp1;
}

function shipFigure(el, opt = {}) {
  const x0 = -30, x1 = ST.end + 30, ymax = 645;
  chart(el, W => {
    const showLab = W >= 520, bandT = showLab ? 66 : 8, bandB = showLab ? 66 : 8, dimH = 26;
    const sx = (W - 24) / (x1 - x0), Hd = 2 * ymax * sx, H = Hd + bandT + bandB + dimH;
    el.style.height = H + 'px';
    const X = x => 12 + (x - x0) * sx, Y = y => bandT + Hd / 2 - y * sx, L = v => v * sx;
    const rect = (a, b, r, rx = 0) => `<rect x="${X(a)}" y="${Y(r)}" width="${L(b - a)}" height="${L(2 * r)}" rx="${L(rx)}"/>`;
    const poly = pts => `<polygon points="${pts.map(([x, y]) => `${X(x).toFixed(1)},${Y(y).toFixed(1)}`).join(' ')}"/>`;
    const mirror = pts => [...pts, ...pts.slice().reverse().map(([x, y]) => [x, -y])];
    const g = (id, fill, stroke, body) => `<g class="m" data-id="${id}" fill="${fill}" stroke="${stroke}" stroke-width="1">${body}</g>`;
    const ringSide = R => rect(R.x - R.r_out, R.x + R.r_out, R.Rc + R.r_out, R.r_out) + `<rect x="${X(R.x - R.hub_len / 2)}" y="${Y(R.hub_r)}" width="${L(R.hub_len)}" height="${L(2 * R.hub_r)}" fill="#7d8894"/>`;
    const t = CO.tankfarm, caps = (a, b) => [0, 100, -100].map(yc => `<rect x="${X(a + 3)}" y="${Y(yc + t.r_tank)}" width="${L(b - a - 6)}" height="${L(2 * t.r_tank)}" rx="${L(t.r_tank)}"/>`).join('');
    const e = CO.engine, eg = CO.engrad, f = CO.reactor_rad, pw = CO.power, tr = CO.truss;
    let s = '';
    let drops = ''; for (let r = tr.r + 60; r < tr.r + eg.w; r += 60) drops += `M${X(eg.x0)},${Y(r)}H${X(eg.x1)}M${X(eg.x0)},${Y(-r)}H${X(eg.x1)}`;
    s += g('engrad', 'rgba(255,91,58,.13)', '#ff5b3a', `<rect x="${X(eg.x0)}" y="${Y(tr.r + eg.w)}" width="${L(eg.x1 - eg.x0)}" height="${L(eg.w)}"/><rect x="${X(eg.x0)}" y="${Y(-tr.r)}" width="${L(eg.x1 - eg.x0)}" height="${L(eg.w)}"/><path d="${drops}" stroke-opacity=".35" stroke-width=".6"/>`);
    let lat = ''; for (let x = tr.x0; x < tr.x1 - 1; x += 80) lat += `M${X(x)},${Y(tr.r)}L${X(Math.min(x + 40, tr.x1))},${Y(-tr.r)}L${X(Math.min(x + 80, tr.x1))},${Y(tr.r)}`;
    s += g('truss', 'none', '#aab3be', `<rect x="${X(tr.x0)}" y="${Y(tr.r)}" width="${L(tr.x1 - tr.x0)}" height="${L(2 * tr.r)}"/><path d="${lat}" stroke-width=".7"/>`);
    s += g('spine', '#59626d', '#8e99a6', rect(CO.spine.x0 - 140, CO.spine.x1, CO.spine.r));
    s += g('fwd_shield', '#8f99a5', '#c7ced6', rect(CO.fwd_shield.x0, CO.fwd_shield.x1, CO.fwd_shield.r));
    s += g('fwd', '#a9b3be', '#dfe4ea', poly(mirror([[CO.fwd.x0, CO.fwd.r * 0.6], [CO.fwd.x0 + 10, CO.fwd.r], [CO.fwd.x1, CO.fwd.r]])));
    s += g('core', '#9aa5b1', '#dfe4ea', rect(CO.core.x0, CO.core.x1, CO.core.r));
    s += g('power', '#c9a48e', '#ead2c4', rect(pw.x0, pw.x1, pw.r) + rect(f.x0, f.x1, (pw.r + f.w) * 0.7071).replace('/>', ' fill="#6c7a89" fill-opacity=".55"/>'));
    s += g('tanks2', '#c7cfd8', '#eef1f4', caps(t.x0, t.split));
    s += g('tanks1', '#8796a6', '#c7cfd8', caps(t.split, t.x1));
    s += g('ringH', '#7f9fbf', '#c9d8e6', ringSide(RH));
    s += g('ringA', '#7fa392', '#cfe0d6', ringSide(RA));
    s += g('shadow', '#3c434c', '#ff8a4f', `<path d="M${X(CO.shadow.x0 - 6)},${Y(0)}L${X(CO.shadow.x0)},${Y(CO.shadow.r)}L${X(CO.shadow.x1)},${Y(CO.shadow.r)}L${X(CO.shadow.x1 + 4)},${Y(0)}L${X(CO.shadow.x1)},${Y(-CO.shadow.r)}L${X(CO.shadow.x0)},${Y(-CO.shadow.r)}Z"/>`);
    s += g('engine', '#d7dbe0', '#ffffff', poly(mirror([[e.x0, 30], [e.x0 + 40, 38], [e.x0 + 70, e.r * 0.55], [e.x1, e.r]])));
    // overall length, in its own row under the drawing
    const yd = H - 12, tw = 110;
    s += `<g stroke="#7d8590" fill="none"><path d="M${X(0)},${yd}H${X(ST.end / 2) - tw / 2}M${X(ST.end / 2) + tw / 2},${yd}H${X(ST.end)}M${X(0)},${yd - 5}v10M${X(ST.end)},${yd - 5}v10"/></g><text x="${X(ST.end / 2)}" y="${yd + 4}" text-anchor="middle">${esc(K.L)} overall</text>`;
    // labels in bands above and below the drawing, leaders down or up to the part
    if (showLab) {
      const lab = [
        ['fwd', 'Command, hangar', 90, CO.fwd.r, 1], ['ringH', 'Residential ring H', 300, RH.Rc + RH.r_out, 1], ['core', 'Core module', 480, CO.core.r, 1],
        ['tanks2', 'Tank farm (D + ³He)', 1170, CO.tankfarm.r, 1], ['shadow', 'Shadow shield', 2292, CO.shadow.r, 1], ['engrad', 'Engine radiators (burns only)', 3500, tr.r + eg.w, 1],
        ['ringA', 'Agricultural ring A', 640, -(RA.Rc + RA.r_out), -1], ['fwd_shield', 'Erosion shield', 2, -CO.fwd_shield.r, -1], ['spine', 'Fixed spine', 560, -CO.spine.r, -1],
        ['power', 'Fission power', 830, -pw.r, -1], ['tanks1', 'Tanks dropped after burn 1', 1800, -CO.tankfarm.r, -1],
        ['engine', 'Fusion engine', e.x1 - 40, -e.r, -1], ['truss', `Standoff truss, ${K.Ls}`, 2420, -tr.r - eg.w, -1]];
      const boxes = [];
      for (const [id, txt, ax, ay, side] of lab) {
        const w = txt.length * 6.7 + 8, px = X(ax), an = px + w > W - 4 ? 'end' : 'start', bx = an === 'end' ? px - w : px;
        for (let row = 0; row < 3; row++) {
          const ty = side > 0 ? 16 + row * 19 : H - dimH - bandB + 22 + row * 19, b = [bx - 3, ty - 13, bx + w + 3, ty + 5];
          if (boxes.some(q => b[0] < q[2] && q[0] < b[2] && b[1] < q[3] && q[1] < b[3])) continue;
          boxes.push(b);
          const lx = an === 'end' ? px - 1 : px + 1;
          s += `<path class="ld" d="M${lx},${side > 0 ? ty + 4 : ty - 13}L${X(ax)},${Y(ay)}"/><circle cx="${X(ax)}" cy="${Y(ay)}" r="2" fill="#c9ced5"/>`;
          s += `<text x="${an === 'end' ? px : px + 3}" y="${ty}" text-anchor="${an}" data-id="${id}">${esc(txt)}</text>`;
          break;
        }
      }
    }
    return s;
  });
  el.onpointermove = e => { const m = e.target.closest?.('[data-id]'); if (!m) return hideTip(); const d = MOD[m.dataset.id]; showTip(e, `<b>${esc(d[0])}</b><br>${esc(kt(d.mass))}${d.fuel ? ` + ${esc(Mt(d.fuel))} fuel` : ''}`); };
  el.onpointerleave = hideTip;
  el.onclick = e => { const m = e.target.closest?.('[data-id]'); if (m) { hideTip(); location.hash = MOD[m.dataset.id][1]; } };
}

// ------------------------------------------------------------------ ring plans (schematic: decks spread radially)
function ringPlan(el, bays, panel, legend, kind) {
  const R0 = 44, dR = 11, rad = a => (a - 90) * Math.PI / 180;
  const pt = (r, a) => `${(r * Math.cos(rad(a))).toFixed(2)},${(r * Math.sin(rad(a))).toFixed(2)}`;
  const sector = (r0, r1, a0, a1) => `M${pt(r1, a0)}A${r1},${r1} 0 0 1 ${pt(r1, a1)}L${pt(r0, a1)}A${r0},${r0} 0 0 0 ${pt(r0, a0)}Z`;
  let s = `<circle class="hub" r="${R0 - 8}"/><text text-anchor="middle" y="4">Hub</text>`;
  for (let k = 0; k < 6; k++) s += `<path d="M${pt(R0 - 8, k * 60)}L${pt(R0, k * 60)}" stroke="#4a525d" stroke-width="2.5"/>`;
  bays.forEach((b, i) => {
    const r0 = R0 + (5 - b.deck) * dR + 0.5, r1 = r0 + dR - 1;
    let a = b.index * 30 + 0.4;
    for (const p of b.parts) { const da = (30 - 0.8) * p.share; if (da > 0.01) s += `<path d="${sector(r0, r1, a, a + da)}" fill="${esc(p.color)}" data-b="${i}"><title>${esc(b.sector)} deck ${b.deck}: ${esc(p.name)}</title></path>`; a += da; }
  });
  const seen = new Set();
  for (const b of bays) if (!seen.has(b.index)) { seen.add(b.index); s += `<text x="${pt(R0 + 5 * dR + 8, b.index * 30 + 15).split(',')[0]}" y="${+pt(R0 + 5 * dR + 8, b.index * 30 + 15).split(',')[1] + 4}" text-anchor="middle">${esc(b.sector)}</text>`; }
  el.innerHTML = `<svg viewBox="-124 -124 248 248" role="img" aria-label="${kind === 'H' ? 'Residential' : 'Agricultural'} ring plan by sector and deck">${s}</svg>` +
    `<p class="cap">Deck 1 outermost, deck 5 innermost; radial spacing exaggerated. Select a bay.</p>`;
  const pick = i => {
    $$('path.sel', el).forEach(p => p.classList.remove('sel'));
    $$(`path[data-b="${i}"]`, el).forEach(p => p.classList.add('sel'));
    const b = bays[i], dk = D.grav.decks[b.deck - 1];
    panel.innerHTML = `<h3>${esc(b.sector)}, deck ${b.deck}</h3>${b.title ? `<p>${esc(b.title)}</p>` : ''}<p>${esc(nf(b.area))} m² of floor at ${esc(dk.g.toFixed(2))} g</p>` +
      `<ul>${b.parts.map(p => `<li><span class="sw" style="background:${esc(p.color)}"></span>${esc(p.name)}<b>${esc(nf(p.area))} m²</b></li>`).join('')}</ul>` +
      (kind === 'A' ? `<p><a class="btn" href="#model" data-view="D">Open the greenhouse deck in 3D</a></p>` : `<p><a class="btn" href="#model" data-view="L">Open the residential decks in 3D</a></p>`);
  };
  el.onclick = e => { const p = e.target.closest('path[data-b]'); if (p) pick(+p.dataset.b); };
  if (legend) {
    const m = new Map();
    for (const b of bays) for (const p of b.parts) { const k = kind === 'H' ? p.fn : p.name; if (!m.has(k)) m.set(k, [p.color, kind === 'H' ? p.name.split(' (')[0].split(',')[0] : p.name.split(' (')[0]]); }
    legend.innerHTML = [...m.values()].map(([c, n]) => `<span><span class="sw" style="background:${esc(c)}"></span>${esc(n)}</span>`).join('');
  }
  pick(kind === 'H' ? bays.findIndex(b => b.parts.some(p => p.fn === 'med')) : bays.findIndex(b => b.parts.some(p => /Wheat/.test(p.name))));
}

// ------------------------------------------------------------------ sections
const inits = {};

inits.overview = () => {
  shipFigure($('#ov-ship'));
  $('#ov-stats').innerHTML = stats([
    [nf(S.pop), '', `people at departure, ${nf(G.params.pop_capacity.v)} capacity`], [(S.M0 / 1e9).toFixed(2), 'Mt', 'departure mass'],
    [(S.M_dry / 1e9).toFixed(2), 'Mt', 'arrives at Proxima'], [Math.round(S.T_trip), 'yr', `in flight, about ${nf(S.gens)} generations`],
    [S.v, 'c', `cruise, after ${S.t_burn} years of thrust`], [(S.L / 1000).toFixed(2), 'km', 'long; rings 467 m across'],
    ['1.00', 'g', `on deck 1 at ${D.grav.rpm.toFixed(2)} rpm`], [(S.P_avg / 1e6).toFixed(1), 'MWe', 'average electrical power'],
    [Math.round(S.sigma), 'g/cm²', `shield for ${S.dose} mSv a year`]]);
  const grp = { demo: [], dev: [], spec: [] };
  for (const t of D.trl) grp[t.cat.startsWith('Demonstrated') ? 'demo' : t.cat === 'Speculative' ? 'spec' : 'dev'].push(t);
  const col = (k, title) => `<div class="panel k-${k}"><h3>${title}<span>${grp[k].length}</span></h3><ul>${grp[k].map(t => `<li>${esc(t.tech)} <span class="tag">TRL ${t.trl}</span><i>${esc(t.cat)}. ${esc(t.gap)}</i></li>`).join('')}</ul></div>`;
  $('#ov-trl').innerHTML = col('demo', 'Demonstrated') + col('dev', 'Needs major development') + col('spec', 'Speculative');
  const tr = D.prop.traj.series;
  lineChart($('#ov-profile'), { x: { min: 0, max: Math.ceil(D.prop.traj.T_yr / 10) * 10, label: 'Years after departure' }, y: { min: 0, max: 0.025, label: 'Speed (fraction of c)', fmt: v => v.toFixed(3) },
    series: [{ pts: tr.map(p => [p[0], p[2]]), c: '#ff5b3a', w: 2.5 }],
    points: [{ x: D.prop.traj.T_yr, y: 0, c: '#4f8fcf', label: `Arrival, year ${Math.round(D.prop.traj.T_yr)}`, anchor: 'end', dx: -10, dy: -10 }] });
};

// --- dashboard
const CTL = [
  { k: 'v_cruise', l: 'Cruise speed', u: 'c', min: 0.01, max: 0.04, step: 0.001, d: 3 },
  { k: 've', l: 'Exhaust speed', u: 'c', min: 0.015, max: 0.045, step: 0.001, d: 3 },
  { k: 't_burn', l: 'Length of each burn', u: 'years', min: 10, max: 60, step: 1, d: 0 },
  { k: 'dose_hab', l: 'Residential dose limit', u: 'mSv/yr', min: 2, max: 20, step: 0.5, d: 1 },
  { k: 'lam_deep', l: 'Deep attenuation length', u: 'g/cm²', min: 100, max: 180, step: 5, d: 0 },
  { k: 'H_free', l: 'Unshielded cosmic-ray dose', u: 'Sv/yr', min: 0.6, max: 1.4, step: 0.05, d: 2 },
  { k: 'k_tank', l: 'Tank mass per kg of fuel', u: '', min: 0.02, max: 0.08, step: 0.005, d: 3 },
  { k: 'alpha_engine', l: 'Engine mass per jet power', u: 'kg/MW', min: 0.05, max: 0.5, step: 0.01, d: 2, mul: 1e-6 },
];
const dash = { v: {} };
inits.dashboard = () => {
  const base = MODEL.P0;
  for (const c of CTL) dash.v[c.k] = base[c.k] / (c.mul || 1);
  const sc = D.prop.scenarios.filter(s => s.sol.fuel === 'D-3He');
  $('#db-ctrls').innerHTML = `<h3>Design parameters</h3><div class="presets">${sc.map(s => `<button class="btn" data-sc="${esc(s.id)}">${esc(s.name)}</button>`).join('')}</div>` +
    CTL.map(c => `<label class="slider"><span>${esc(c.l)} <b id="dbv-${c.k}"></b></span><input type="range" id="db-${c.k}" min="${c.min}" max="${c.max}" step="${c.step}" value="${dash.v[c.k]}"><span><i>${num(c.min)}</i><i>baseline ${num(base[c.k] / (c.mul || 1))} ${esc(c.u)}</i><i>${num(c.max)}</i></span></label>`).join('');
  $('#db-ctrls').addEventListener('input', e => { const c = CTL.find(c => e.target.id === 'db-' + c.k); if (c) { dash.v[c.k] = +e.target.value; schedule(); } });
  $('#db-ctrls').addEventListener('click', e => {
    const b = e.target.closest('[data-sc]'); if (!b) return;
    const s = sc.find(x => x.id === b.dataset.sc);
    for (const c of CTL) dash.v[c.k] = base[c.k] / (c.mul || 1);
    dash.v.v_cruise = s.sol.v; dash.v.ve = s.sol.ve; dash.v.t_burn = s.sol.tb_yr;
    for (const c of CTL) $('#db-' + c.k).value = dash.v[c.k];
    run();
  });
  let raf = 0; const schedule = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(run); };
  const ref = MODEL.run();
  const chg = (x, x0) => { const p = (x / x0 - 1) * 100; return Math.abs(p) < 0.05 ? '<div class="chg">baseline</div>' : `<div class="chg ${p > 0 ? 'up' : 'dn'}">${p > 0 ? '+' : ''}${p.toFixed(1)} % vs baseline</div>`; };
  function run() {
    for (const c of CTL) $('#dbv-' + c.k).textContent = `${nf(dash.v[c.k], c.d)} ${c.u}`;
    const over = Object.fromEntries(CTL.map(c => [c.k, dash.v[c.k] * (c.mul || 1)]));
    const r = MODEL.run(over);
    if (!r.ok || !isFinite(r.M0)) {
      $('#db-out').innerHTML = `<div style="grid-column:1/-1"><div class="v">No solution</div><div class="l">The tanks would weigh more than the fuel they hold: the mass ratio is too high for this tankage fraction. Raise the exhaust speed or lower the cruise speed.</div></div>`;
      $('#db-stack').innerHTML = ''; return;
    }
    $('#db-out').innerHTML = stats([
      [(r.M0 / 1e9).toFixed(2), 'Mt', 'departure mass', chg(r.M0, ref.M0)], [(r.M_dry / 1e9).toFixed(2), 'Mt', 'dry mass at arrival', chg(r.M_dry, ref.M_dry)],
      [(r.Mp / 1e9).toFixed(2), 'Mt', 'fusion fuel burned', chg(r.Mp, ref.Mp)], [(r.He3 / 1e9).toFixed(2), 'Mt', 'helium-3 to mine', chg(r.He3, ref.He3)],
      [Math.round(r.T_yr), 'yr', `trip, about ${nf(r.T_yr / 30)} generations`, chg(r.T_yr, ref.T_yr)], [(r.L_total / 1000).toFixed(2), 'km', 'ship length', chg(r.L_total, ref.L_total)],
      [(r.P_jet / 1e12).toFixed(0), 'TW', 'jet power in burn 1', chg(r.P_jet, ref.P_jet)], [(r.Mshield / 1e9).toFixed(2), 'Mt', `shield, ${Math.round(r.sigma)} g/cm²`, chg(r.Mshield, ref.Mshield)]]);
    const cat = D.mass.cats;
    const parts = [
      ['Radiation shield', r.Mshield, '#4f8fcf'], ['Ring structure', cat['Ring structure'] + (r.M_fixed - D.prop.base.M_base) - (r.Mshield - D.rad.M_shield), '#8e99a6'],
      ['Ring interiors and contents', cat['Ring interiors and contents'], '#d9a066'], ['Life-support plants', cat['Life-support plants'], '#b4bdc8'],
      ['Spine and core', cat['Spine and core'], '#9aa5b1'], ['Forward section and fleet', cat['Forward section and arrival fleet'], '#dfe4ea'], ['Power', cat['Power'], '#c9a48e'],
      ['Propulsion hardware', r.M_engine + r.M_shadow + r.M_truss + r.M_engrad, '#ffb199'], ['Tanks kept for braking', r.Mt2, '#6c7a89'],
      ['Fuel for braking', r.Mp2, '#c2412a'], ['Fuel for acceleration', r.Mp1, '#ff5b3a'], ['Tanks dropped after burn 1', r.Mt1, '#4d5967']];
    const tot = parts.reduce((a, p) => a + p[1], 0);
    $('#db-stack').innerHTML = `<div class="stack-bar">${parts.map(p => `<div style="--c:${p[2]};flex:${p[1] / tot}" title="${esc(p[0])}"></div>`).join('')}</div><div class="stack-key">${parts.map(p =>
      `<span><span class="sw" style="background:${p[2]}"></span>${esc(p[0])} <b>${(p[1] / 1e9).toFixed(p[1] < 1e8 ? 3 : 2)} Mt</b></span>`).join('')}</div><p class="cap">Sum ${(tot / 1e9).toFixed(2)} Mt = departure mass. Dry mass is everything above the fuel and dropped tanks.</p>`;
    const pts = [];
    for (let v = 0.006; v <= 0.0401; v += 0.001) { const q = MODEL.run({ ...over, v_cruise: v }); if (q.ok && isFinite(q.M0) && q.M0 < 2e12) pts.push([v, q.M0 / 1e9, q.T_yr]); }
    lineChart($('#db-curve'), { x: { min: 0.006, max: 0.04, label: 'Cruise speed (fraction of c)', fmt: v => v.toFixed(3) }, y: { min: 1, max: 1000, log: true, label: 'Departure mass (Mt)' },
      y2: { min: 0, max: 800, label: 'Trip time (years)', fmt: v => nf(v) },
      series: [{ pts: pts.map(p => [p[0], p[1]]), c: '#ff5b3a', w: 2.5 }, { pts: pts.map(p => [p[0], p[2]]), c: '#4f8fcf', dash: '6 4', y2: true }],
      points: [{ x: r.v, y: r.M0 / 1e9, c: '#ff5b3a', label: `${(r.M0 / 1e9).toFixed(2)} Mt`, dy: -8 }, { x: r.v, y: r.T_yr, c: '#4f8fcf', y2: true, label: `${Math.round(r.T_yr)} yr`, dy: 16 }] });
  }
  run();
  // systems at the baseline
  const ld = D.power.loads.slice().sort((a, b) => b.MW - a.MW).slice(0, 5);
  const panels = [
    ['Mass', 'architecture', bars(Object.entries(D.mass.cats).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([n, m]) => ({ n, v: m, val: kt(m), c: n === 'Radiation shield' ? '#4f8fcf' : '#8e99a6' })), S.M_shield),
      `Dry mass ${Mt(S.M_dry)}; the shield alone is ${K.shieldPct}.`],
    ['Power', 'energy', bars(ld.map(l => ({ n: l.name.split(' (')[0], v: l.MW, val: `${l.MW.toFixed(1)} MW`, c: l.crit ? '#ff8a6b' : '#8e99a6' })), ld[0].MW),
      `${K.Pavg} average, ${K.Ppeak} peak, from ${D.power.n_inst} × ${K.unit} units plus a cold spare.`],
    ['Food', 'agriculture', bars([{ n: 'Energy', v: D.food.E_prod, val: `${nf(D.food.E_pc)} kcal`, c: '#6fae5b' }, { n: 'Protein', v: D.ag.prot_share * 100, val: `${Math.round(D.ag.prot_share * 100)} % of kcal`, c: '#6fae5b' }].map(r => ({ ...r, v: 1 })), 1.4),
      `${nf(D.ag.A)} m² of lit crops, ${Math.round(D.ag.A / S.pop)} m² per person, and a two-year reserve of ${nf(D.ag.M_reserve / 1000)} t.`],
    ['Water', 'water', bars([{ n: 'Transpiration', v: D.water.Q_tr, val: `${nf(D.water.Q_tr / 1000)} t/d` }, { n: 'Domestic', v: D.water.Q_dom, val: `${nf(D.water.Q_dom / 1000)} t/d` }, { n: 'Lost', v: D.water.loss, val: `${(D.water.loss / 1000).toFixed(2)} t/d`, c: '#e5534b' }].map(r => ({ c: '#4f8fcf', ...r })), D.water.Q_tr),
      `Reservoir: ${K.shieldWater} of shield water.`],
    ['Oxygen', 'life-support', bars([{ n: 'Crops make', v: D.ecl.O2_pl, val: `${nf(D.ecl.O2_pl)} kg/d`, c: '#6fae5b' }, { n: 'People use', v: D.ecl.O2_h, val: `${nf(D.ecl.O2_h)} kg/d` }, { n: 'Residues use', v: D.ecl.O2_dec, val: `${nf(D.ecl.O2_dec)} kg/d` }], D.ecl.O2_pl),
      `Biology closes the loop to ${Math.round(D.ecl.O2_pl / (D.ecl.O2_h + D.ecl.O2_dec) * 100)} %; electrolysis makes up ${nf(-D.ecl.O2_net)} kg/d.`],
    ['Gravity', 'gravity', bars(D.grav.decks.map(d => ({ n: `Deck ${d.deck}`, v: d.g, val: `${d.g.toFixed(3)} g` })), 1), `${K.rpm}; Coriolis ratio ${D.grav.cor_walk.toFixed(3)} when walking.`],
    ['Mission', 'propulsion', bars([{ n: 'Accelerate', v: S.t_burn, val: `${S.t_burn} yr`, c: '#ff5b3a' }, { n: 'Coast', v: D.prop.traj.t_coast / 31557600, val: `${Math.round(D.prop.traj.t_coast / 31557600)} yr`, c: '#8e99a6' }, { n: 'Brake', v: S.t_burn, val: `${S.t_burn} yr`, c: '#c2412a' }], D.prop.traj.t_coast / 31557600),
      `Peak thrust acceleration ${(P.a1 * 1000).toFixed(1)} mm/s², ${(P.a1 / 9.80665 * 1000).toFixed(2)} milli-g.`],
  ];
  $('#db-sys').innerHTML = panels.map(([t, href, b, p]) => `<div class="panel"><h3>${t}</h3><div class="bars">${b}</div><p>${esc(p)} <a href="#${href}">More</a></p></div>`).join('');
};

inits.timeline = () => {
  const T = D.timeline, lo = Math.min(...T.map(t => t.t0)), hi = Math.max(...T.map(t => t.t1)), sp = hi - lo, pc = v => (v - lo) / sp * 100;
  let ax = '';
  for (let y = Math.ceil(lo / 50) * 50; y <= hi; y += 50) ax += `<i class="${y === 0 ? 'zero' : ''}" style="left:${pc(y)}%">${y === 0 ? '0' : (y > 0 ? '+' : '') + y}</i>`;
  const yr = v => { const r = Math.round(v); return r === 0 ? 'departure' : r < 0 ? `${-r} years before` : `year ${r}`; };
  $('#tl-gantt').innerHTML = `<div class="gt axis"><span>Years from departure</span><div class="tr">${ax}</div></div>` + T.map(t => {
    const c = t.t1 <= 0 ? '#8e99a6' : t.t0 >= D.prop.traj.T_yr - 1 ? '#4f8fcf' : '#ff8a6b';
    return `<div class="gt"><span><b>${esc(t.name)}</b><br><small>${esc(yr(t.t0))} to ${esc(yr(t.t1))}</small></span><div class="tr"><div class="f" style="left:${pc(t.t0)}%;width:${Math.max(0.8, pc(t.t1) - pc(t.t0))}%;--c:${c}"></div></div><span class="note">${esc(t.note)}</span></div>`;
  }).join('');
  $('#tl-road').innerHTML = `<div class="road">${D.roadmap.map(r => `<div><b>${esc(r.phase)}</b><span>${esc(r.content)}</span><span class="tag ${/Done/.test(r.status) ? 'k-demo' : 'k-dev'}">${esc(r.status)}</span></div>`).join('')}</div>` +
    `<h2>Technology milestones before departure</h2><div class="road">${D.tech_roadmap.map(r => `<div><b>${esc(r.when)}</b><span>${esc(r.what)}</span><span></span></div>`).join('')}</div>`;
};

inits.destination = () => {
  const d = D.dest;
  $('#ds-stats').innerHTML = stats([[d.d_ly, 'ly', 'distance (Gaia DR3)'], [d.S.toFixed(2), '× Earth', 'starlight received'], [`${Math.round(d.teq_lo)}–${Math.round(d.teq_hi)}`, 'K', 'equilibrium temperature'],
    [d.msini.toFixed(2), 'M⊕', 'minimum mass (radial velocity)'], [d.a_AU.toFixed(4), 'AU', `orbit, ${d.P_d.toFixed(2)} days`], [`~${d.g.toFixed(1)}`, 'g', 'surface gravity if rocky (estimate)']]);
  const ph = SHEETS['ARR-01'].tables[0];
  $('#ds-phases').innerHTML = `<div class="scroll"><table class="data stack">${table(ph.columns, ph.rows)}</table></div>`;
};

inits.architecture = () => {
  shipFigure($('#ar-ship'), { tall: true });
  const st = Object.entries(ST).sort((a, b) => a[1] - b[1]);
  const names = { fwd_shield: 'Forward tip, erosion shield', fwd0: 'Forward section starts', fwd1: 'Forward section ends', ringH: 'Residential ring H, centre plane', core0: 'Core module starts',
    core1: 'Core module ends', ringA: 'Agricultural ring A, centre plane', pwr0: 'Power section starts', pwr1: 'Power section ends', tank0: 'Tank farm starts',
    tank_split: 'Phase-1 / phase-2 tank joint', tank1: 'Tank farm ends', shadow: 'Shadow shield', engine: 'Engine reaction point', end: 'Aft end of nozzle' };
  $('#ar-stations').innerHTML = table(['Station', 'x from forward tip (m)'], st.map(([k, v]) => [names[k] || k, Math.round(v * 10) / 10]));
  const tr = SHEETS['CFG-01'].tables[0];
  $('#ar-trade').innerHTML = bars(tr.rows.map(r => ({ n: r[0], v: r[9], val: `score ${r[9]} · ${r[1]} Mt`, hl: /selected/.test(r[0]), c: /selected/.test(r[0]) ? '#ff5b3a' : '#8e99a6' })), 5);
  const cats = Object.entries(D.mass.cats).sort((a, b) => b[1] - a[1]);
  $('#ar-mass').innerHTML = bars(cats.map(([n, m]) => ({ n, v: m, val: `${kt(m)} · ${(m / S.M_dry * 100).toFixed(1)} %`, c: n === 'Radiation shield' ? '#4f8fcf' : '#8e99a6' })), cats[0][1]);
  const sens = D.sensitivity.filter(s => s.swing / S.M0 > 0.005), lo = Math.min(...sens.map(s => Math.min(s.M0_lo, s.M0_hi))), hi = Math.max(...sens.map(s => Math.max(s.M0_lo, s.M0_hi)));
  const pc = v => (v - lo) / (hi - lo) * 100;
  $('#ar-tornado').innerHTML = sens.map(s => {
    const a = Math.min(s.M0_lo, s.M0_hi), b = Math.max(s.M0_lo, s.M0_hi);
    return `<div class="bar"><span class="n">${esc(s.label)}<br><small>${num(s.lo)} to ${num(s.hi)} ${esc(s.unit)}</small></span><span class="tr" style="height:22px"><span class="f" style="left:${pc(a)}%;width:${Math.max(0.6, pc(b) - pc(a))}%;--c:#ff8a6b"></span><span style="position:absolute;top:-2px;bottom:-2px;left:${pc(S.M0)}%;border-left:2px solid #fff"></span></span><span class="val">${(a / 1e9).toFixed(1)}–${(b / 1e9).toFixed(1)} Mt</span></div>`;
  }).join('') + `<p class="cap">White line: baseline ${esc(K.M0)}. Parameters that move departure mass by less than 0.5 % are omitted; all are in sheet MAS-02.</p>`;
};

// --- 3D model
const VIEWS = [['A', 'Exterior'], ['B', 'Interior cutaway'], ['C', 'Habitat ring, gravity'], ['D', 'Greenhouse'], ['E', 'Command and navigation'], ['F', 'Propulsion'], ['G', 'Nuclear power'],
  ['H', 'Air and oxygen'], ['I', 'Water'], ['J', 'Waste'], ['K', 'Shield cross-section'], ['L', 'Residential and medical'], ['M', 'Exploded assembly']];
const VDESC = {
  A: `The whole ship at true scale, ${K.L} long. The two rings counter-rotate at ${D.grav.rpm.toFixed(2)} rpm on the fixed spine. The orange sheets are the engine's droplet radiators, deployed only while it burns.`,
  B: 'Everything cut open along the spine: ring decks, the core module, reactors and the tank farm. The ring wedges show the layered shield in section.',
  C: `The residential ring alone, cut open. Red arrows show apparent gravity, pointing outward from the spin axis: ${D.grav.decks[0].g.toFixed(2)} g on deck 1 and ${D.grav.decks[4].g.toFixed(2)} g on deck 5.`,
  D: 'One greenhouse sector of ring A, cut open: five decks of two-tier crop racks coloured by crop, under LED lighting.',
  E: 'Forward section, cut in half: the shielded command and navigation centre, the arrival-fleet hangar with orbiters and landers, and the erosion shield ahead of it.',
  F: `Tank farm, shadow shield, ${K.Ls} truss, radiators and engine. Turn on the shadow cone: everything forward of the shield lies inside it.`,
  G: `Four ${K.unit} fission units and a cold spare in the power section, with their Brayton radiator fins.`,
  H: 'Air: the life-support sector of ring H and the air plant of ring A are highlighted. Crops are the primary oxygen source; the plants trim and back them up.',
  I: `Water: the ring shell is made transparent to show the shield water, ${K.shieldWater} in both rings and the ship's reservoir. Water plants are highlighted.`,
  J: 'Waste: bioprocessing in ring A (composting, bioreactors, mushroom and insect stages) and the treatment plant in ring H.',
  K: `Close-up of the cut ring wall: pressure hull, HDPE liner, ${K.tw} of water, outer tank wall, insulation and bumper. Total ${K.sigma}.`,
  L: 'Residential decks around the medical centre: dwellings, parks, schools and the hospital on deck 1, where gravity is full and shielding deepest.',
  M: 'All modules pulled apart along the spine, each with its mass from the budget.',
};
let viewer = null, pendingView = null;
inits.model = () => {
  $('#v-views').innerHTML = VIEWS.map(([id, t]) => `<button data-v="${id}" aria-pressed="${id === 'A'}"><b>${id}</b>${esc(t)}</button>`).join('');
  $('#v-desc').textContent = VDESC.A;
  import('./viewer3d.js').then(mod => {
    viewer = mod.createViewer($('#v3d'), G, { onPick, onState });
    window.__G1K3D = viewer;
    $('#v3d-msg')?.remove();
    $('#v-mods').innerHTML = viewer.modules.map(m => `<label><input type="checkbox" data-m="${esc(m.id)}" checked> ${esc(MOD[m.id]?.[0] || m.name)}<button data-f="${esc(m.id)}">Focus</button></label>`).join('');
    if (pendingView) { viewer.setView(pendingView); pendingView = null; }
    onState(viewer.state());
  }).catch(err => {
    $('#v3d-msg').textContent = `The 3D view could not start (${err.message}). It needs WebGL and the three.js library from cdn.jsdelivr.net. The 2D drawings show the same geometry.`;
  });
  $('#v-views').onclick = e => { const b = e.target.closest('[data-v]'); if (b && viewer) viewer.setView(b.dataset.v); };
  const on = (id, f) => $(id).addEventListener('input', e => viewer && f(e.target));
  on('#v-cut', t => viewer.setCut(t.checked)); on('#v-spin', t => viewer.setSpin(t.checked)); on('#v-fast', t => viewer.setSpeed(t.checked ? 10 : 1));
  on('#v-burn', t => viewer.setPhase(t.checked ? 'burn' : 'cruise')); on('#v-labels', t => viewer.setLabels(t.checked)); on('#v-cone', t => viewer.setCone(t.checked));
  on('#v-explode', t => viewer.setExplode(+t.value));
  $('#v-mods').addEventListener('input', e => { const m = e.target.dataset.m; if (m && viewer) viewer.setVisible(m, e.target.checked); });
  $('#v-mods').addEventListener('click', e => { const f = e.target.closest('[data-f]'); if (f && viewer) { e.preventDefault(); viewer.setVisible(f.dataset.f, true); viewer.focus(f.dataset.f); } });
};
function onState(st) {
  $('#v-cut').checked = st.cut; $('#v-spin').checked = st.spin; $('#v-labels').checked = st.labels; $('#v-cone').checked = st.cone;
  $('#v-burn').checked = st.phase === 'burn'; $('#v-explode').value = st.explode; $('#v-fast').checked = st.speed > 1;
  for (const b of $$('#v-views [data-v]')) b.setAttribute('aria-pressed', String(b.dataset.v === st.view));
  for (const c of $$('#v-mods [data-m]')) c.checked = st.visible[c.dataset.m];
  if (!st.selected) { $('#v-title').textContent = `${st.view}. ${st.title}`; $('#v-desc').textContent = VDESC[st.view]; $('#v-info').classList.remove('info'); $('#v-info').querySelector('.more')?.remove(); }
}
function onPick(id) {
  const box = $('#v-info');
  box.querySelector('.more')?.remove();
  if (!id) { const st = viewer.state(); onState(st); return; }
  const m = viewer.modules.find(x => x.id === id), d = MOD[id];
  box.classList.add('info');
  $('#v-title').textContent = d[0];
  $('#v-desc').textContent = `Stations ${nf(m.x0)} to ${nf(m.x1)} m from the forward tip.`;
  const items = (m.items || []).slice().sort((a, b) => b.m - a.m).slice(0, 6);
  box.insertAdjacentHTML('beforeend', `<div class="more"><dl><dt>Dry mass</dt><dd>${esc(kt(d.mass))}</dd>${d.fuel ? `<dt>Fuel carried</dt><dd>${esc(Mt(d.fuel))}</dd>` : ''}<dt>Length</dt><dd>${esc(nf(m.x1 - m.x0))} m</dd></dl>` +
    (items.length ? `<ul>${items.map(i => `<li>${esc(i.name)}: ${esc(kt(i.m))}</li>`).join('')}</ul>` : '') + `<p><a class="btn" href="#${d[1]}">Open its section</a></p></div>`);
}

// --- drawings
inits.drawings = () => {
  const img = $('#dw-img'), view = $('#dw-view'), z = { s: 1, x: 0, y: 0, fit: 1 };
  const apply = () => { img.style.transform = `translate(${z.x}px,${z.y}px) scale(${z.s})`; };
  const fit = () => { const w = img.naturalWidth || 1600, h = img.naturalHeight || 1131; img.style.width = w + 'px'; z.fit = z.s = Math.min(view.clientWidth / w, view.clientHeight / h); z.x = (view.clientWidth - w * z.s) / 2; z.y = (view.clientHeight - h * z.s) / 2; apply(); };
  const zoom = (f, cx = view.clientWidth / 2, cy = view.clientHeight / 2) => { const ns = Math.min(z.fit * 14, Math.max(z.fit * 0.6, z.s * f)); f = ns / z.s; z.x = cx - (cx - z.x) * f; z.y = cy - (cy - z.y) * f; z.s = ns; apply(); };
  img.onload = fit;
  new ResizeObserver(() => img.naturalWidth && fit()).observe(view);
  view.addEventListener('wheel', e => { e.preventDefault(); const r = view.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  const pts = new Map(); let last = null;
  view.addEventListener('pointerdown', e => { view.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); last = null; });
  view.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return;
    const prev = pts.get(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 1) { z.x += e.clientX - prev[0]; z.y += e.clientY - prev[1]; apply(); }
    else { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), r = view.getBoundingClientRect(); if (last) zoom(d / last, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top); last = d; }
  });
  const up = e => { pts.delete(e.pointerId); last = null; };
  view.addEventListener('pointerup', up); view.addEventListener('pointercancel', up);
  $('#dw-in').onclick = () => zoom(1.4); $('#dw-out').onclick = () => zoom(1 / 1.4); $('#dw-fit').onclick = fit;
  fetch('drawings/index.json').then(r => r.json()).then(list => {
    $('#dw-list').innerHTML = list.map((d, i) => `<button role="option" data-i="${i}" aria-selected="${i === 0}"><b>${esc(d.id.replace('G1K-', ''))}</b><span>${esc(d.title)}</span></button>`).join('');
    const sel = i => {
      const d = list[i];
      $$('#dw-list button').forEach(b => b.setAttribute('aria-selected', String(+b.dataset.i === i)));
      $('#dw-title').textContent = `${d.id} ${d.title}`; $('#dw-scale').textContent = `Scale ${d.scale}`;
      img.alt = `Drawing ${d.id}: ${d.title}`; img.src = d.svg; $('#dw-open').href = d.svg;
    };
    $('#dw-list').onclick = e => { const b = e.target.closest('[data-i]'); if (b) sel(+b.dataset.i); };
    $('#dw-list').onkeydown = e => { if (!/Arrow(Up|Down)/.test(e.key)) return; e.preventDefault(); const cur = $$('#dw-list button').findIndex(b => b.getAttribute('aria-selected') === 'true'); const n = Math.max(0, Math.min(list.length - 1, cur + (e.key === 'ArrowDown' ? 1 : -1))); sel(n); $$('#dw-list button')[n].focus(); };
    sel(0);
  }).catch(() => { $('#dw-list').textContent = 'The drawing index could not be loaded.'; });
};

// --- structure
inits.structure = () => {
  const cases = ['A', 'B'];
  let cur = 'B';
  $('#fe-case').innerHTML = cases.map(c => `<button data-c="${c}" aria-pressed="${c === cur}">${esc(D.fe[c].label)}</button>`).join('');
  const col = r => r > 1 ? '#e5534b' : r > 0.8 ? '#e3b341' : r > 0.5 ? '#b7d36b' : '#57ab5a';
  const draw = () => {
    const F = D.fe[cur], k = +$('#fe-x').value;
    $('#fe-xv').textContent = k;
    chart($('#fe-plot'), (W, H) => {
      const xs = F.nodes.map(n => n[0]), ys = F.nodes.map(n => n[1]);
      const x0 = Math.min(...xs) - 2, x1 = Math.max(...xs) + 2, y0 = Math.min(...ys) - 2, y1 = Math.max(...ys) + 2;
      const sc = Math.min((W - 20) / (x1 - x0), (H - 20) / (y1 - y0)), ox = (W - (x1 - x0) * sc) / 2, oy = (H - (y1 - y0) * sc) / 2;
      const X = x => ox + (x - x0) * sc, Y = y => H - oy - (y - y0) * sc;
      let s = '', d = '';
      for (const [i, j] of F.els) d += `M${X(F.nodes[i][0]).toFixed(1)},${Y(F.nodes[i][1]).toFixed(1)}L${X(F.nodes[j][0]).toFixed(1)},${Y(F.nodes[j][1]).toFixed(1)}`;
      s += `<path d="${d}" stroke="#3a414b" stroke-width="1" fill="none"/>`;
      const byG = {};
      for (const [i, j, g] of F.els) (byG[g] ||= []).push(`M${X(F.nodes[i][0] + k * F.u[i][0]).toFixed(1)},${Y(F.nodes[i][1] + k * F.u[i][1]).toFixed(1)}L${X(F.nodes[j][0] + k * F.u[j][0]).toFixed(1)},${Y(F.nodes[j][1] + k * F.u[j][1]).toFixed(1)}`);
      for (const g in byG) s += `<path d="${byG[g].join('')}" stroke="${col(F.sig[g] / 150e6)}" stroke-width="2.2" fill="none"><title>${esc(g)}: ${(F.sig[g] / 1e6).toFixed(0)} MPa</title></path>`;
      s += `<text x="10" y="18" class="t">Peak deflection ${(F.dmax * 1000).toFixed(0)} mm · load ${(F.W / 1e6).toFixed(1)} MN per 2 m slice</text><text x="10" y="${H - 8}">Grey: unloaded. Colour: stress against the 150 MPa allowable.</text>`;
      return s;
    });
    const g = Object.entries(D.fe[cur].sig).sort((a, b) => b[1] - a[1]);
    $('#fe-bars').innerHTML = bars(g.map(([n, v]) => ({ n, v, val: `${(v / 1e6).toFixed(0)} MPa`, c: col(v / 150e6) })), 400e6) + `<p class="cap">Bar scale to 400 MPa; allowable 150 MPa (Al 2219-T87, sustained).</p>`;
  };
  $('#fe-case').onclick = e => { const b = e.target.closest('[data-c]'); if (!b) return; cur = b.dataset.c; $$('#fe-case button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); draw(); };
  $('#fe-x').oninput = draw;
  draw();
};

// --- gravity
inits.gravity = () => {
  const G0 = 9.80665, walk = G.params.walk_v.v, head = G.params.head_h.v;
  let gl = 1;
  $('#gr-g').innerHTML = [1, 0.8, 0.5].map(g => `<button data-g="${g}" aria-pressed="${g === 1}">${g} g</button>`).join('');
  const calc = () => {
    const rpm = +$('#gr-rpm').value, w = rpm * 2 * Math.PI / 60, R = gl * G0 / (w * w), v = w * R, cor = 2 * w * walk / (gl * G0), grad = head / R;
    $('#gr-rpmv').textContent = `${rpm.toFixed(2)} rpm`;
    $('#gr-out').innerHTML = stats([[nf(R), 'm', 'floor radius'], [nf(2 * R), 'm', 'ring diameter'], [v.toFixed(1), 'm/s', 'rim speed'], [(grad * 100).toFixed(2), '%', 'head-to-foot gradient'], [cor.toFixed(3), '', 'Coriolis ratio walking'], [(60 / rpm).toFixed(1), 's', 'per turn']]);
    const vd = $('#gr-verdict');
    if (rpm <= 2.0001) { vd.className = 'verdict'; vd.textContent = 'Within the 2 rpm limit that almost everyone tolerates without adaptation.'; }
    else if (rpm <= 4) { vd.className = 'verdict mid'; vd.textContent = 'Most people adapt within days, but head movements cause motion sickness at first. Acceptable for short stays, not for children growing up.'; }
    else { vd.className = 'verdict bad'; vd.textContent = 'Above 4 rpm many people never fully adapt. Not acceptable for a permanent home.'; }
    const curve = g => { const p = []; for (let r = 0.5; r <= 6.001; r += 0.05) { const ww = r * 2 * Math.PI / 60; p.push([r, g * G0 / (ww * ww)]); } return p; };
    lineChart($('#gr-chart'), { x: { min: 0.5, max: 6, label: 'Spin rate (rpm)' }, y: { min: 10, max: 5000, log: true, label: 'Radius needed (m)' },
      zones: [{ x0: 0.5, x1: 2, c: 'rgba(87,171,90,.10)', label: 'comfortable', tc: '#9fd8a1' }, { x0: 2, x1: 4, c: 'rgba(227,179,65,.08)', label: 'adaptation', tc: '#f0cc6a' }, { x0: 4, x1: 6, c: 'rgba(229,83,75,.08)', label: 'avoid', tc: '#ff8a80' }],
      series: [{ pts: curve(1), c: '#ff5b3a', w: 2.5, label: '1 g', at: 10 }, { pts: curve(0.8), c: '#ff8a6b', label: '0.8 g', at: 30 }, { pts: curve(0.5), c: '#b4bdc8', label: '0.5 g', at: 50 }],
      points: [{ x: D.grav.rpm, y: D.grav.R, c: '#fff', label: `GENESIS-1000: ${D.grav.R} m`, dx: 10, dy: 18 }, { x: rpm, y: R, c: '#ff5b3a', r: 6 }] });
  };
  $('#gr-g').onclick = e => { const b = e.target.closest('[data-g]'); if (!b) return; gl = +b.dataset.g; $$('#gr-g button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); calc(); };
  $('#gr-rpm').oninput = calc;
  calc();
  const t = SHEETS['AG-01'].tables.find(x => x.name === 'trade');
  $('#gr-trade').innerHTML = table(t.columns, t.rows);
  $('#gr-decks').innerHTML = bars(D.grav.decks.map(d => ({ n: `Deck ${d.deck}, floor radius ${nf(d.r, 1)} m`, v: d.g, val: `${d.g.toFixed(3)} g`, c: '#ff8a6b' })), 1);
};

inits.habitation = () => {
  ringPlan($('#hb-ring'), D.hab.bays_H, $('#hb-detail'), $('#hb-legend'), 'H');
  const s = D.pop.series;
  lineChart($('#hb-pop'), { x: { min: 0, max: s.t[s.t.length - 1], label: 'Years after departure' }, y: { min: 800, max: 1150, label: 'People' },
    bands: [{ pts: s.t.map((t, i) => [t, s.p5[i], s.p95[i]]), c: 'rgba(79,143,207,.22)' }],
    series: [{ pts: s.t.map((t, i) => [t, s.p50[i]]), c: '#4f8fcf', w: 2.5, label: 'median of 300 runs', at: Math.floor(s.t.length * 0.55), dy: -14 }, { pts: s.t.map((t, i) => [t, s.det[i]]), c: '#ff8a6b', dash: '5 4', label: 'planned', at: Math.floor(s.t.length * 0.25), dy: 22 }],
    vlines: [{ x: D.prop.traj.T_yr, c: '#8b949e', label: 'arrival' }] });
  const W = D.pop.pyramid.W, M = D.pop.pyramid.M, bin = (a, i) => a.slice(i, i + 5).reduce((x, y) => x + y, 0);
  const rows = []; for (let i = 95; i >= 0; i -= 5) rows.push([i, bin(M, i), bin(W, i)]);
  const mx = Math.max(...rows.map(r => Math.max(r[1], r[2])));
  $('#hb-pyr').innerHTML = `<div class="row lab"><span style="text-align:right">Men</span><span></span><span>Women</span></div>` + rows.map(([a, m, w]) =>
    `<div class="row" style="height:14px" title="Age ${a}–${a + 4}: ${Math.round(m)} men, ${Math.round(w)} women"><span class="m" style="width:${(m / mx * 100).toFixed(1)}%;height:11px"></span><span class="age">${a}–${a + 4}</span><span class="w" style="width:${(w / mx * 100).toFixed(1)}%;height:11px"></span></div>`).join('');
};

inits.agriculture = () => {
  ringPlan($('#ag-ring'), D.hab.bays_A, $('#ag-detail'), null, 'A');
  const cr = D.ag.crops;
  $('#ag-crops').innerHTML = `<thead><tr><th>Crop</th><th>Diet energy</th><th>Edible dry kg/d</th><th>Growing area m²</th><th>Tiers</th><th>Deck footprint m²</th><th>Light (DLI)</th><th>Photoperiod</th><th>Cycle</th><th>Lighting kW</th></tr></thead><tbody>${cr.map(c =>
    `<tr><td><span class="sw" style="background:${esc(c.color)}"></span>${esc(c.name)}</td><td class="num">${(c.share * 100).toFixed(1)} %</td><td class="num">${num(c.edible_kg)}</td><td class="num">${nf(c.area)}</td><td class="num">${c.tiers}</td><td class="num">${nf(c.footprint)}</td><td class="num">${c.dli} mol/m²/d</td><td class="num">${c.photoperiod} h</td><td class="num">${c.cycle} d</td><td class="num">${nf(c.power)}</td></tr>`).join('')}</tbody>`;
};

inits['life-support'] = () => {
  const e = D.ecl, f = v => `${nf(v)} kg/d`, w = v => Math.max(2, Math.sqrt(v) * 0.9);
  $('#ls-o2').innerHTML = `<svg viewBox="0 0 900 290" role="img" aria-label="Oxygen loop">
    <defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>
    <g fill="#1d2228" stroke="#3a414b"><rect x="20" y="105" width="180" height="80" rx="6"/><rect x="360" y="105" width="180" height="80" rx="6"/><rect x="700" y="20" width="180" height="80" rx="6"/><rect x="700" y="190" width="180" height="80" rx="6"/><rect x="360" y="215" width="180" height="60" rx="6"/></g>
    <text x="110" y="140" text-anchor="middle">Crops</text><text x="110" y="160" text-anchor="middle" class="sub">photosynthesis, ring A</text>
    <text x="450" y="140" text-anchor="middle">Cabin air</text><text x="450" y="160" text-anchor="middle" class="sub">${esc(nf(e.m_air / 1000))} t of air in ring H</text>
    <text x="790" y="55" text-anchor="middle">People</text><text x="790" y="75" text-anchor="middle" class="sub">respiration</text>
    <text x="790" y="225" text-anchor="middle">Residue oxidation</text><text x="790" y="245" text-anchor="middle" class="sub">bioreactors, SCWO</text>
    <text x="450" y="242" text-anchor="middle">Electrolysis make-up</text><text x="450" y="262" text-anchor="middle" class="sub">physicochemical plant</text>
    <g fill="none" stroke-linecap="round" marker-end="url(#ah)">
      <path d="M200,145H352" stroke="#6fae5b" stroke-width="${w(e.O2_pl)}"/><path d="M540,130C620,130 620,60 692,60" stroke="#4f8fcf" stroke-width="${w(e.O2_h)}"/>
      <path d="M540,160C620,160 620,230 692,230" stroke="#4f8fcf" stroke-width="${w(e.O2_dec)}"/><path d="M450,215V193" stroke="#ff8a6b" stroke-width="${w(-e.O2_net)}"/></g>
    <text x="276" y="128" text-anchor="middle">${esc(f(e.O2_pl))}</text><text x="616" y="80" text-anchor="middle">${esc(f(e.O2_h))}</text>
    <text x="616" y="215" text-anchor="middle">${esc(f(e.O2_dec))}</text><text x="470" y="207">${esc(f(-e.O2_net))}</text></svg>
    <p class="cap">Line widths scale with flow. Crops cover ${Math.round(e.O2_pl / (e.O2_h + e.O2_dec) * 100)} % of the demand; people exhale ${esc(f(e.CO2_h))} of CO₂, which is compressed and piped to the crops. If crops fail, either ring's plant can make oxygen for all 1,200 people from water, and the stored LOX lasts ${Math.round(e.t_O2)} days on its own.</p>`;
  const base = G.params.co2_limit_ppm.v, rate = e.co2_rate, tEnd = 32;
  lineChart($('#ls-co2'), { x: { min: 0, max: tEnd, label: 'Days with no CO₂ removal' }, y: { min: 0, max: 22000, label: 'CO₂ (ppm)', fmt: v => nf(v) },
    series: [{ pts: [[0, base], [tEnd, base + rate * tEnd]], c: '#ff5b3a', w: 2.5 }],
    hlines: [{ y: 5000, c: '#e3b341', label: '5,000 ppm limit' }, { y: 20000, c: '#e5534b', label: '2 %: severe impairment' }],
    points: [{ x: e.t_5000, y: 5000, c: '#e3b341', label: `${e.t_5000.toFixed(1)} days`, dx: 10, dy: 18 }] });
};

inits.water = () => {
  const w = D.water, mx = w.Q_tr;
  const rows = [['Crop transpiration', w.Q_tr, 'Condensed by the agricultural air plants: the purest stream, polished to drinking water and returned as irrigation'],
    ['Domestic use', w.Q_dom, `${nf(w.Q_dom / S.pop)} L per person per day: kitchens, washing, laundry. Greywater through biological and membrane treatment`],
    ['Cabin humidity', w.Q_vap, 'Breath and sweat, condensed by the residential air plants'],
    ['Urine', w.Q_urine, 'Vapour-compression distillation; brine dried, nitrogen and salts recovered as fertiliser'],
    ['True loss', w.loss, `Made up from the shield reservoir of ${K.shieldWater}`]];
  $('#wa-flows').innerHTML = rows.map(([n, v, to], i) => `<div class="flow"><span class="n">${esc(n)}</span><span class="tr"><span class="f" style="width:${Math.max(0.5, v / mx * 100)}%;${i === 4 ? 'background:#e5534b' : ''}"></span></span><span class="val">${esc(v >= 1e4 ? nf(v / 1000) : (v / 1000).toFixed(2))} t/d</span><span class="to">${esc(to)}</span></div>`).join('') +
    `<p class="cap">Water-loop power ${nf(w.P_water / 1000)} kW. Potable storage ${nf(w.potable / 1000)} t across both rings.</p>`;
};

inits.waste = () => {
  $('#ws-streams').innerHTML = D.waste.streams.map(([s, q, chain, out]) => `<div class="waste"><b>${esc(s)}</b><span class="q">${esc(num(+q))} kg/d</span><span class="chain">${String(chain).split('->').map(c => `<span>${esc(c.trim())}</span>`).join('<i>→</i>')}</span><span class="out">Recovered as ${esc(out)}</span></div>`).join('');
};

inits.radiation = () => {
  const cu = D.rad.curve, cred = G.params.internal_credit.v, hab = D.rad.hab;
  const upd = () => {
    const x = +$('#rd-x').value, dose = MODEL.dose(x) * 1000, sh = MODEL.shield(Math.max(x - cred, 20));
    $('#rd-xv').textContent = `${nf(x)} g/cm²`;
    $('#rd-out').innerHTML = stats([[dose < 10 ? dose.toFixed(2) : nf(dose), 'mSv/yr', 'dose rate'], [sh.t_w.toFixed(2), 'm', 'water layer'], [(2 * sh.m_total / 1e9).toFixed(2), 'Mt', 'shield, both rings']]);
    lineChart($('#rd-curve'), { x: { min: 0, max: 1200, label: 'Water-equivalent depth (g/cm²)' }, y: { min: 0.1, max: 1000, log: true, label: 'Dose rate (mSv/yr)' },
      series: [{ pts: cu, c: '#4f8fcf', w: 2.5 }],
      hlines: [{ y: 20, c: '#8b949e', label: '20 mSv/yr: radiation-worker average limit' }, { y: S.dose, c: '#ff8a6b', label: `${S.dose} mSv/yr: residential target` }],
      points: [{ x: D.rad.x_hab, y: S.dose, c: '#ff5b3a', label: 'Ring H design', dx: 10, dy: -8 }, { x: 230, y: MODEL.dose(230) * 1000, c: '#b4bdc8', label: 'airliner depth' }, { x: 1033, y: MODEL.dose(1033) * 1000, c: '#b4bdc8', label: 'sea level', anchor: 'end', dx: -9, dy: -8 }, { x, y: dose, c: '#fff', r: 6 }] });
  };
  $('#rd-x').value = Math.round(D.rad.x_hab);
  $('#rd-x').oninput = upd; upd();
  const th = [hab.r_hdpe0 - hab.r_hull, hab.r_w0 - hab.r_hdpe0, hab.r_w1 - hab.r_w0, hab.r_wall - hab.r_w1, hab.r_out - hab.r_wall];
  const cols = ['#8e99a6', '#e6dcc0', '#4f8fcf', '#46505c', '#d9dee4'];
  $('#rd-layers').innerHTML = hab.layers.map(([n, g], i) => `<div style="background:${cols[i]};flex:${i === 2 ? 6 : 1} 1 0;min-width:${i === 2 ? 120 : 64}px;${i === 3 ? 'color:#fff' : ''}"><b>${esc(n.split(' (')[0])}</b>${th[i].toFixed(2)} m · ${num(g)} g/cm²</div>`).join('');
};

inits.thermal = () => {
  const t = D.thermal;
  $('#th-bars').innerHTML = `<div class="stats small">${stats([[(t.Q_hab / 1e6).toFixed(1), 'MW', 'heat from ring H'], [(t.Q_ag / 1e6).toFixed(1), 'MW', 'heat from ring A'], [Math.round(t.hab.buf), 'days', 'per 1 K of cooling, power lost'], [nf(t.A_rr), 'm²', 'reactor Brayton radiators'], [(P.Q_eng / 1e12).toFixed(1), 'TW', 'engine waste heat in burns']])}</div>` +
    `<h2>Share of each ring's outer skin that must radiate</h2>` + bars([
      { n: 'Ring H, interstellar cruise', v: t.hab.frac, val: `${(t.hab.frac * 100).toFixed(1)} %`, c: '#4f8fcf' }, { n: 'Ring A, interstellar cruise', v: t.ag.frac, val: `${(t.ag.frac * 100).toFixed(1)} %`, c: '#4f8fcf' },
      { n: 'Ring H, near a star', v: t.hab.frac_sun, val: `${(t.hab.frac_sun * 100).toFixed(1)} %`, c: '#ff8a6b' }, { n: 'Ring A, near a star', v: t.ag.frac_sun, val: `${(t.ag.frac_sun * 100).toFixed(1)} %`, c: '#ff8a6b' }], 1) +
    `<p class="cap">The rest of the skin is under insulation. Variable-emittance panels open and close the radiating share; near the Sun at commissioning and at Proxima b more of the skin must radiate.</p>`;
};

inits.manufacturing = () => {
  const s = G.sheets.find(x => x.id === 'MNT-01'), R = Object.fromEntries(s.results.map(r => [r.key, r]));
  const [fac, crit] = s.tables;
  $('#mn-body').innerHTML = `<div class="stats small">${stats([[nf(R.throughput.value), 't/yr', 'parts made on board'], [nf(R.net_draw.value / 1e3), 'kt', 'feedstock used over the trip'],
    [nf(R.stock.value / 1e3), 'kt', 'feedstock and spares carried'], [R.margin.value.toFixed(1), '×', 'stock over trip use']])}</div>` +
    `<h2>Workshops</h2><div class="scroll"><table class="data stack">${table(fac.columns, fac.rows)}</table></div>` +
    `<h2>Critical items: installed, needed and spares</h2><p class="cap">"Needed" is the number that must work for the ship to meet its load; the rest is redundancy.</p>` +
    `<div class="scroll"><table class="data stack">${table(crit.columns, crit.rows)}</table></div>`;
};

inits.energy = () => {
  const ld = D.power.loads.slice().sort((a, b) => b.MW - a.MW);
  $('#en-loads').innerHTML = bars(ld.map(l => ({ n: l.name, sub: `${l.loc}${l.crit ? ' · critical' : ''}`, v: l.MW, val: `${l.MW.toFixed(2)} MW`, c: l.crit ? '#ff8a6b' : '#8e99a6' })), ld[0].MW);
};

inits.propulsion = () => {
  const pc = D.prop_compare, lmax = Math.log10(Math.max(...pc.map(p => p.T)) * 1.5);
  $('#pr-compare').innerHTML = pc.map(p => {
    const ok = p.T < 1000;
    return `<div class="bar${ok ? ' hl' : ''}"><span class="n">${esc(p.name)}<br><small>${esc(p.trl)}</small></span><span class="tr"><span class="f" style="width:${(Math.log10(p.T) / lmax * 100).toFixed(1)}%;--c:${ok ? '#ff5b3a' : '#5b6470'}"></span></span><span class="val">${esc(nf(p.T))} yr<br><small>${esc(p.verdict.split(':')[0])}</small></span></div>`;
  }).join('') + `<p class="cap">Logarithmic scale. Each option at its best cruise speed for a ship of this mass with stopping at Proxima. Details in sheet PRP-01.</p>`;
  const sc = D.prop.scenarios;
  $('#pr-scen').innerHTML = sc.map(s => `<button data-s="${esc(s.id)}" aria-pressed="${s.id === 'S2'}">${esc(s.id)} ${esc(s.name)}</button>`).join('');
  const show = id => {
    const s = sc.find(x => x.id === id), o = s.sol;
    $$('#pr-scen button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.s === id)));
    $('#pr-scen-out').innerHTML = stats([[o.v, 'c', `cruise, ${esc(o.fuel)}`], [Math.round(s.T), 'yr', 'trip'], [(o.M0 / 1e9).toFixed(2), 'Mt', 'departure mass'], [(o.Mp / 1e9).toFixed(2), 'Mt', 'propellant'],
      [((o.He3 || 0) / 1e9).toFixed(2), 'Mt', 'helium-3'], [(o.P_jet / 1e12).toFixed(0), 'TW', 'jet power'], [(o.L_s / 1000).toFixed(2), 'km', 'engine standoff']]);
    lineChart($('#pr-traj'), { x: { min: 0, max: Math.ceil(Math.max(...sc.map(q => q.T)) / 100) * 100, label: 'Years after departure' }, y: { min: 0, max: 0.035, label: 'Speed (fraction of c)', fmt: v => v.toFixed(3) },
      series: sc.map(q => ({ pts: q.series.map(p => [p[0], p[2]]), c: q.id === id ? '#ff5b3a' : '#3a414b', w: q.id === id ? 2.6 : 1.2 })).sort((a, b) => a.w - b.w),
      points: [{ x: s.T, y: 0, c: '#4f8fcf', label: `arrival, year ${Math.round(s.T)}`, anchor: s.T > 600 ? 'end' : 'start', dx: s.T > 600 ? -10 : 10, dy: -10 }] });
  };
  $('#pr-scen').onclick = e => { const b = e.target.closest('[data-s]'); if (b) show(b.dataset.s); };
  show('S2');
};

inits.calculations = () => {
  $('#ca-n').textContent = G.sheets.length;
  const list = $('#ca-list');
  list.innerHTML = G.sheets.map(sheetCard).join('');
  const text = Object.fromEntries(G.sheets.map(s => [s.id, JSON.stringify(s).toLowerCase()]));
  $('#ca-q').oninput = e => { const q = e.target.value.trim().toLowerCase(); for (const d of $$('details.sheet', list)) d.hidden = !!q && !text[d.dataset.id].includes(q); };
};

inits.decisions = () => {
  $('#dc-log').innerHTML = `<thead><tr><th>ID</th><th>Decision</th><th>Alternatives considered</th><th>Rationale</th><th>Sheet</th></tr></thead><tbody>${D.decisions.map(d =>
    `<tr><td>${esc(d.id)}</td><td>${esc(d.decision)}</td><td>${esc(d.alt)}</td><td>${esc(d.why)}</td><td>${String(d.ref).split(/[ ,;]+/).filter(Boolean).map(r => SHEETS[r] ? `<a href="#calculations" data-sheet="${esc(r)}">${esc(r)}</a>` : esc(r)).join(' ')}</td></tr>`).join('')}</tbody>`;
  $('#dc-open').innerHTML = table(['ID', 'Unresolved item', 'Current handling'], D.open_items.map(o => [o.id, o.item, o.handling]));
};

inits.risks = () => {
  let sel = null;
  const R = D.risks, score = r => r.L * r.C, cc = s => s >= 15 ? '#b3362e' : s >= 8 ? '#8a6a1c' : '#2f4d33';
  const draw = () => {
    let m = '<span class="ax yl">Likelihood</span>';
    for (let L = 5; L >= 1; L--) for (let C = 1; C <= 5; C++) {
      const n = R.filter(r => r.L === L && r.C === C).length, k = `${L}${C}`;
      m += `<button data-k="${k}" aria-pressed="${sel === k}" style="background:${n ? cc(L * C) : '#16191d'};grid-column:${C + 1}" aria-label="Likelihood ${L}, consequence ${C}: ${n} risks"${n ? '' : ' disabled'}>${n || ''}</button>`;
    }
    m += '<span></span>' + [1, 2, 3, 4, 5].map(c => `<span class="ax">${c}</span>`).join('') + '<span class="xl">Consequence</span>';
    $('#rk-matrix').innerHTML = m;
    const rows = R.filter(r => !sel || `${r.L}${r.C}` === sel).sort((a, b) => score(b) - score(a));
    $('#rk-table').innerHTML = table(['ID', 'Risk', 'L', 'C', 'Score', 'Mitigation', 'System'], rows.map(r => [r.id, r.risk, r.L, r.C, score(r), r.mit, r.sys]));
  };
  $('#rk-matrix').onclick = e => { const b = e.target.closest('[data-k]'); if (!b) return; sel = sel === b.dataset.k ? null : b.dataset.k; draw(); };
  draw();
  const t = D.trl.slice().sort((a, b) => b.trl - a.trl);
  $('#rk-trl').innerHTML = bars(t.map(x => ({ n: x.tech, sub: x.cat, v: x.trl, val: `TRL ${x.trl}`, c: x.cat.startsWith('Demonstrated') ? '#57ab5a' : x.cat === 'Speculative' ? '#e5534b' : '#e3b341' })), 9);
};

// ------------------------------------------------------------------ routing
const routes = $$('section[data-route]').map(s => s.dataset.route), done = new Set();
function route() {
  const h = location.hash.slice(1), r = routes.includes(h) ? h : 'overview';
  for (const s of $$('section[data-route]')) s.hidden = s.dataset.route !== r;
  $$('nav a').forEach(a => a.getAttribute('href') === '#' + r ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  $('nav a[aria-current]')?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  const sec = $(`section[data-route="${r}"]`);
  $('#here').textContent = r === 'overview' ? '' : sec.querySelector('h1').textContent;
  document.title = `${sec.querySelector('h1').textContent === 'GENESIS-1000' ? 'GENESIS-1000 — The Interstellar Generation Ship Project' : sec.querySelector('h1').textContent + ' · GENESIS-1000'}`;
  if (!done.has(r)) { done.add(r); try { inits[r]?.(); } catch (err) { sec.insertAdjacentHTML('beforeend', `<p class="verdict bad">This section failed to draw: ${esc(err.message)}</p>`); console.error(err); } }
  if (viewer) r === 'model' ? viewer.resume() : viewer.pause();
  if (r === 'model' && pendingView && viewer) { viewer.setView(pendingView); pendingView = null; }
  hideTip();
  window.scrollTo(0, 0);
}
document.addEventListener('click', e => {
  const a = e.target.closest('a[data-view],a[data-sheet]');
  if (!a) return;
  if (a.dataset.view) { pendingView = a.dataset.view; if (viewer && location.hash === '#model') { viewer.setView(pendingView); pendingView = null; } }
  if (a.dataset.sheet) {
    const id = a.dataset.sheet;
    setTimeout(() => { const d = $(`#ca-list details[data-id="${CSS.escape(id)}"]`); if (d) { $('#ca-q').value = ''; $$('#ca-list details').forEach(x => { x.hidden = false; }); d.open = true; d.scrollIntoView({ block: 'start' }); } }, 0);
  }
});
// label table cells so stacked tables read on phones
const labelCells = () => { for (const c of $$('.stack td:not([data-l])')) { let i = 0, p = c; while ((p = p.previousElementSibling)) i += p.colSpan; c.dataset.l = c.closest('table').rows[0].cells[i]?.textContent || ''; } };
const cellObs = new MutationObserver(labelCells);
cellObs.observe(document.body, { childList: true, subtree: true });
addEventListener('hashchange', route);
$('#loading').remove();
route();
