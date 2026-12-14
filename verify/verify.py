"""GENESIS-1000 design verification (Phase 8).

Independent re-checks of the baseline in data/design.json. The physics here is re-derived from first principles
with its own constants; it does not import the calc/g1k engine, so an error in the engine shows up as a mismatch.

    python verify/verify.py          writes verify/REPORT.md and verify/results.json; exit code 1 if any check fails

Checks
  A  physics and units      gravity, rocket equation (classical and relativistic), jet power, trajectory, relativity,
                            shield mass from geometry, radiator area from Stefan-Boltzmann, propellant stoichiometry
  B  budgets close          mass items -> dry mass -> departure mass; power loads -> supply; food, oxygen, water
  C  geometry               station order, clearances, shadow-cone coverage
  D  2D / 3D consistency    numbers printed on the drawings and measured on the 3D model against the geometry block
  E  completeness           every subsystem in the brief has a mass, a location, a 3D module, a drawing and a site section
  F  sensitivity            ranking of what drives departure mass and trip time
  G  JS mirror              the browser model (site/js/model.js) against the Python engine (verify/check_js.mjs)
  H  file integrity         no mangled characters in what the site serves
"""
import json, math, re, subprocess, sys, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'verify'

# constants (CODATA / IAU), kept here so the check does not share the engine's constants
C = 299_792_458.0
G0 = 9.80665
YR = 365.25 * 86400
LY = C * YR
SIGMA_SB = 5.670374419e-8
M_D, M_HE3 = 2.014101778, 3.016029322          # atomic masses, u

design = json.loads((ROOT / 'data' / 'design.json').read_text(encoding='utf-8'))
d, P, sheets = design['data'], design['params'], {s['id']: s for s in design['sheets']}
res = lambda sid, key: next(r['value'] for r in sheets[sid]['results'] if r['key'] == key)
pv = lambda k: P[k]['v']

checks = []


def check(group, name, value, expect, tol=None, unit='', note='', ok=None, kind='rel'):
    """Record one check. ok is computed from tol (relative by default) unless given."""
    if ok is None:
        if tol is None:
            ok = bool(value)
        elif kind == 'rel':
            ok = abs(value - expect) <= tol * max(abs(expect), 1e-30)
        elif kind == 'abs':
            ok = abs(value - expect) <= tol
        elif kind == 'ge':
            ok = value >= expect
        elif kind == 'le':
            ok = value <= expect
    checks.append(dict(group=group, name=name, value=value, expect=expect, tol=tol, kind=kind, unit=unit, note=note, ok=bool(ok)))


def fmt(v):
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, (int, float)):
        if v == 0:
            return '0'
        a = abs(v)
        if a >= 1e6 or a < 1e-3:
            return f'{v:.4e}'
        return f'{v:,.4f}'.rstrip('0').rstrip('.')
    return str(v)


# ------------------------------------------------------------------ A. physics and units
A = 'A. Physics and units'
g = d['grav']
omega = 2 * math.pi * g['rpm'] / 60
check(A, 'Spin rate from rpm, omega = 2 pi n / 60', omega, g['omega'], 1e-6, 'rad/s')
check(A, 'Deck 1 apparent gravity, omega^2 R / g0', omega ** 2 * g['R'] / G0, pv('g_deck1'), 0.005, 'g')
check(A, 'Spin rate within the comfort limit', g['rpm'], pv('rpm_max'), unit='rpm', kind='le', note='Hall (2006) chart: 2 rpm needs no adaptation')
check(A, 'Rim speed, v = omega R', omega * g['R'], g['v_rim'], 1e-6, 'm/s')
for dk in g['decks']:
    check(A, f'Deck {dk["deck"]} gravity scales with radius, g = r / R', dk['r'] / g['R'], dk['g'], 1e-9, 'g')
check(A, 'Rotation period, 2 pi / omega', 2 * math.pi / omega, g['period'], 1e-6, 's')

b = d['prop']['base']
v, ve = b['v'] * C, b['ve'] * C
beta, bve = b['v'], b['ve']
mr = math.exp(v / ve)                                   # classical Tsiolkovsky
mr_rel = math.exp(math.atanh(beta) / bve)               # relativistic rocket, v = c tanh((ve/c) ln MR)
check(A, 'Burn 1 mass ratio M0 / (M0 - Mp1) = exp(atanh(v/c) c / ve)', b['M0'] / (b['M0'] - b['Mp1']), mr_rel, 1e-6)
check(A, 'Burn 2 mass ratio (Mdry + Mp2) / Mdry = exp(atanh(v/c) c / ve)', (b['M_dry'] + b['Mp2']) / b['M_dry'], mr_rel, 1e-6)
check(A, 'Mass after burn 1 = dry + burn-2 propellant + dropped tanks', b['M0'] - b['Mp1'], b['M_dry'] + b['Mp2'] + b['Mt1'], 1e-9, 'kg')
check(A, 'Relativistic correction to each mass ratio (vs classical exp(v/ve))', mr_rel / mr - 1, 0, 1e-3, '-', kind='abs',
      note='the engine uses the relativistic form; at 0.02 c it differs from Tsiolkovsky by 0.009 %')
mdot = b['Mp1'] / (b['tb_yr'] * YR)
check(A, 'Jet power, P = mdot ve^2 / 2 (burn 1)', 0.5 * mdot * ve ** 2, b['P_jet'], 2e-3, 'W', note='uses the engine year length; 1e-3 level differences are the year definition')
check(A, 'Propellant split D : 3He at 1 : 1 by number', b['He3'] / b['Mp'], M_HE3 / (M_HE3 + M_D), 2e-3, '-')
check(A, 'Propellant = deuterium + helium-3', b['D'] + b['He3'], b['Mp'], 1e-9, 'kg')

t = d['prop']['traj']
dist = pv('dist_ly') * LY
check(A, 'Trajectory covers the distance, x1 + x2 + v t_coast', t['x1'] + t['x2'] + t['v_cruise'] * t['t_coast'], dist, 2e-3, 'm',
      note='Julian-year light year here; small differences are the light-year definition')
check(A, 'Trip time = two burns + coast', 2 * b['tb_yr'] * YR + t['t_coast'], t['T'], 2e-3, 's')
check(A, 'Cruise speed reached', t['v_cruise'], v, 2e-3, 'm/s')
check(A, 'Ship stops at Proxima', abs(t['v_end']), 0, 1.0, 'm/s', kind='abs')
gamma = 1 / math.sqrt(1 - beta ** 2)
dtau = t['t_coast'] * (1 - 1 / gamma) / 86400
check(A, 'Time dilation over the coast (days of ship time saved)', dtau, 0, 30, 'd', kind='abs',
      note=f'gamma = {gamma:.6f}; the crew ages {dtau:.0f} days less than Earth over the coast: negligible for the design')

rh = d['rad']['hab']
Rc = d['geometry']['rings'][0]['Rc']
V_water = 2 * math.pi * Rc * math.pi * (rh['r_w1'] ** 2 - rh['r_w0'] ** 2)
check(A, 'Shield water mass from torus geometry, rho 2 pi Rc pi (r1^2 - r0^2)', 1000 * V_water, rh['m_water'], 2e-3, 'kg')
check(A, 'Water areal density, 100 g/cm2 per metre of water', 100 * rh['t_w'], rh['sigma'], 0.08, 'g/cm2',
      note='sigma also counts HDPE, tank wall and MLI, so it sits a few % above the water alone')

pe = d['prop']['base']
T_rad, eps = 1500.0, 0.85
Q_rad = 2 * eps * SIGMA_SB * T_rad ** 4 * pe['A_engrad']
check(A, 'Engine droplet radiators reject the waste heat, 2 eps sigma T^4 A', Q_rad, pe['Q_eng'], 0.02, 'W', note='two-sided sheets, eps 0.85 at 1,500 K')

# ------------------------------------------------------------------ B. budgets close
B = 'B. Budgets close'
items = d['mass']['items']
dry = sum(i['m'] for i in items)
check(B, 'Mass items sum to the dry mass', dry, b['M_dry'], 1e-6, 'kg')
prop_hw = {'engine', 'shadow', 'truss', 'engrad', 'tanks2'}
check(B, 'Fixed mass = dry mass less propulsion hardware and kept tanks', sum(i['m'] for i in items if i['id'] not in prop_hw), d['mass']['M_fixed'], 1e-6, 'kg')
check(B, 'Category totals sum to the dry mass', sum(d['mass']['cats'].values()), b['M_dry'], 1e-6, 'kg')
check(B, 'Departure mass = dry + propellant + dropped tanks', b['M_dry'] + b['Mp'] + b['Mt1'], b['M0'], 1e-9, 'kg')
check(B, 'Propellant = burn 1 + burn 2', b['Mp1'] + b['Mp2'], b['Mp'], 1e-9, 'kg')
check(B, 'Shield mass in the budget = two ring shields', 2 * rh['m_total'], d['rad']['M_shield'], 1e-9, 'kg')

pw = d['power']
loads = sum(l['MW'] for l in pw['loads']) * 1e6
check(B, 'Average demand covers the listed loads', pw['P_avg'], loads, unit='W', kind='ge', note=f'loads {loads/1e6:.2f} MW; the rest is distribution loss and margin')
check(B, 'Running units cover peak demand', pw['n_op'] * pw['unit'] * 1e6, pw['P_peak'], unit='W', kind='ge',
      note=f'{pw["n_op"]} of {pw["n_inst"]} units at {pw["unit"]} MWe, one more cold spare')
crit = sum(l['MW'] for l in pw['loads'] if l['crit']) * 1e6
check(B, 'One unit carries every critical load', pw['unit'] * 1e6, crit, unit='W', kind='ge', note=f'critical loads {crit/1e6:.2f} MW')

f = d['food']
check(B, 'Food energy produced >= eaten', f['E_prod'], f['E_day'], unit='kcal/d', kind='ge', note=f'margin {100*(f["E_prod"]/f["E_day"]-1):.1f} %')
check(B, 'Protein >= requirement', f['prot'], f['prot_rda'], unit='g/d', kind='ge')
e = d['ecl']
o2_deficit = -min(0.0, e['O2_net'])
check(B, 'Plants supply most of the oxygen (closure)', res('ECL-01', 'O2_closure'), 95, unit='%', kind='ge',
      note='crops make 98 % of the O2 that people and decomposers use')
check(B, 'Physicochemical plant covers the oxygen gap', res('ECL-01', 'O2_design'), o2_deficit, unit='kg/d', kind='ge',
      note=f'gap {o2_deficit:.0f} kg/d, electrolysis capacity {res("ECL-01", "O2_design"):.0f} kg/d')
w = d['water']
yrs = d['rad']['water'] / (w['loss'] * 365.25)
check(B, 'Shield water covers make-up losses for the reserve period', yrs, pv('mission_reserve_yr'), unit='yr', kind='ge', note=f'{yrs:,.0f} years of losses at {w["loss"]:.0f} kg/d')
pop = d['summary']
check(B, 'Effective population size >= 500', pop['Ne'], 500, unit='persons', kind='ge',
      note='50/500 rule of thumb; the design adds a frozen gamete/embryo bank and rotation rules (POP-01)')
het = (1 - 1 / (2 * pop['Ne'])) ** pop['gens']
check(B, 'Heterozygosity kept over the voyage, (1 - 1/2Ne)^t', het, 0.99, unit='-', kind='ge', note=f'{100*(1-het):.2f} % lost in {pop["gens"]:.1f} generations')

# ------------------------------------------------------------------ C. geometry
Cg = 'C. Geometry'
st = d['layout']['stations']
order = ['fwd_shield', 'fwd0', 'fwd1', 'ringH', 'core0', 'core1', 'ringA', 'pwr0', 'pwr1', 'tank0', 'tank_split', 'tank1', 'shadow', 'engine', 'end']
check(Cg, 'Stations run bow to stern in order', all(st[a] < st[b] for a, b in zip(order, order[1:])), True, ok=all(st[a] < st[b] for a, b in zip(order, order[1:])))
check(Cg, 'Overall length = last station', st['end'], d['layout']['L_total'], 1e-9, 'm')
check(Cg, 'Standoff, shadow shield to engine', st['engine'] - st['shadow'], d['layout']['L_s'], 1e-6, 'm')
rings = {r['id']: r for r in d['geometry']['rings']}
comps = {c['id']: c for c in d['geometry']['comps']}
for rid, rr in rings.items():
    lo, hi = rr['x'] - rr['r_out'], rr['x'] + rr['r_out']
    clash = [c['id'] for c in comps.values() if c['id'] not in ('spine',) and c['kind'] in ('cyl', 'disc', 'tanks') and c['x0'] < hi and c['x1'] > lo and c.get('r', 0) > rr['hub_r']]
    check(Cg, f'Ring {rid}: no module inside its axial span (other than the spine)', len(clash), 0, unit='clashes', kind='abs', tol=0, note=', '.join(clash))
lay = d['layout']
xe, xs, rs = st['engine'] + 20, st['shadow'], lay['r_ss']
cone = lambda x: rs * (xe - x) / (xe - xs)
for name, x, r in [('Ring H outer radius', rings['hab']['x'], lay['r_ring_out']), ('Ring A outer radius', rings['ag']['x'], lay['r_ring_out']),
                   ('Forward section', st['fwd1'], comps['fwd']['r']), ('Core module', st['core0'], comps['core']['r']),
                   ('Tank farm at its aft end', st['tank1'], lay['r_tankfarm'])]:
    check(Cg, f'Inside the engine shadow cone: {name}', cone(x), r, unit='m', kind='ge', note=f'cone radius {cone(x):.1f} m vs {r:.1f} m')
check(Cg, 'Engine radiators lie outside the shadow cone (they must see space; neutron and X-ray heating is in Q_eng)',
      lay['rad_w'], cone(comps['engrad']['x0']), unit='m', kind='ge',
      note='informational: the 615 m sheets stand well outside the cone by design; open item O1 covers the engine radiation fractions')

# ------------------------------------------------------------------ D. 2D / 3D consistency
Dg = 'D. 2D and 3D agree with the geometry'
svg = lambda n: (ROOT / 'drawings' / f'G1K-{n}.svg').read_text(encoding='utf-8')
texts = lambda n: re.findall(r'>([^<>]+)<', svg(n))
num = lambda s: float(s.replace(',', ''))
L = lay['L_total']; Dr = 2 * lay['r_ring_out']
t01 = ' '.join(texts('D01'))
m = re.search(r'Overall length ([\d,]+) m; ring diameter over shields ([\d,]+) m', t01)
check(Dg, 'Drawing D01 states the overall length', num(m.group(1)) if m else 0, L, 0.0005, 'm')
check(Dg, 'Drawing D01 states the ring diameter', num(m.group(2)) if m else 0, Dr, 0.002, 'm')
dims03 = [num(x[:-2]) for x in texts('D03') if re.fullmatch(r'[\d,.]+ m', x)]
check(Dg, 'Drawing D03 dimensions the ring diameter', min(dims03, key=lambda x: abs(x - Dr)) if dims03 else 0, Dr, 0.0005, 'm')
t05 = ' '.join(texts('D05'))
m5 = re.search(r'R = (\d+) m, ([\d.]+) g; deck 5 is at R = (\d+) m, ([\d.]+) g', t05)
check(Dg, 'Drawing D05 deck 1 radius', float(m5.group(1)) if m5 else 0, g['R'], 1e-9, 'm')
check(Dg, 'Drawing D05 deck 5 gravity', float(m5.group(4)) if m5 else 0, g['decks'][4]['g'], 0.006, 'g')
lc = json.loads((ROOT / 'drawings' / 'layout-check.json').read_text(encoding='utf-8'))
check(Dg, 'Drawing layout lint: overlapping or clipped text', sum(len(v) for v in lc.values()), 0, 0, 'problems', kind='abs', note=f'{len(lc)} sheets checked')

meas_file = OUT / 'viewer3d-measure.json'
if meas_file.exists():
    mm = json.loads(meas_file.read_text(encoding='utf-8'))['measure']
    rt = d['geometry']['comps']
    for k, ref, tol in [('length', L, 1e-4), ('ring_diameter', Dr, 1e-3), ('deck1_radius', g['R'], 1e-4), ('ringH_x', rings['hab']['x'], 1e-4),
                        ('ringA_x', rings['ag']['x'], 1e-4), ('shadow_r', lay['r_ss'], 1e-4), ('tankfarm_r', lay['r_tankfarm'], 0.01)]:
        check(Dg, f'3D model {k.replace("_", " ")} (measured in the browser)', mm[k], ref, tol, 'm',
              note='measured over the 0.8 m-deep stiffening rings outside the tank shells' if k == 'tankfarm_r' else '')
else:
    check(Dg, '3D model measurements present (verify/viewer3d-measure.json)', False, True, ok=False)

# ------------------------------------------------------------------ E. completeness
E = 'E. Every subsystem is placed, budgeted, drawn and modelled'
item_ids = {i['id'] for i in items}
load_names = ' | '.join(l['name'] for l in pw['loads']).lower()
draw_ids = {x['id'][4:] for x in json.loads((ROOT / 'site' / 'drawings' / 'index.json').read_text(encoding='utf-8'))}
html = (ROOT / 'site' / 'index.html').read_text(encoding='utf-8')
routes = set(re.findall(r'data-route="([^"]+)"', html))
v3d = (ROOT / 'site' / 'js' / 'viewer3d.js').read_text(encoding='utf-8')
mods = set(re.findall(r"'([A-Za-z_0-9]+)'", re.search(r'const order = \[([^\]]+)\]', v3d).group(1)))
SUB = [  # subsystem, mass items, power-load keyword (or None), 3D module, drawings (G1K-Dxx), site section
    ('Command and navigation', ['fwd_section'], 'navigation', 'fwd', ['D01', 'D02', 'D04'], 'architecture'),
    ('Habitat ring (residential)', ['hab_hull', 'hab_decks', 'hab_contents'], 'dwellings', 'ringH', ['D05', 'D06', 'D08'], 'habitation'),
    ('Agricultural ring and greenhouses', ['ag_hull', 'ag_decks', 'ag_contents'], 'crop lighting', 'ringA', ['D06', 'D07'], 'agriculture'),
    ('Artificial gravity (spin, bearings, spokes)', ['hab_spokes', 'ag_spokes', 'despun'], 'ring drives', 'ringH', ['D03', 'D05'], 'gravity'),
    ('Radiation shield', ['hab_shield', 'ag_shield'], None, 'ringH', ['D06', 'D14'], 'radiation'),
    ('Air revitalisation and O2', ['hab_eclss', 'ag_eclss', 'o2_n2'], 'air revitalisation', 'ringA', ['D12'], 'life-support'),
    ('Water recovery', ['hab_eclss'], 'water recovery', 'ringH', ['D11'], 'water'),
    ('Waste processing', ['ag_eclss'], 'waste processing', 'ringA', ['D13'], 'waste'),
    ('Nuclear power', ['power'], None, 'power', ['D04', 'D10'], 'energy'),
    ('Thermal control', ['hab_shield'], 'thermal-control', 'ringH', ['D06', 'D10'], 'thermal'),
    ('Propulsion: engine', ['engine'], None, 'engine', ['D09'], 'propulsion'),
    ('Propulsion: shadow shield and truss', ['shadow', 'truss'], None, 'shadow', ['D09'], 'propulsion'),
    ('Propulsion: radiators', ['engrad'], None, 'engrad', ['D01', 'D09'], 'thermal'),
    ('Propellant tankage', ['tanks2'], 'cryogenic', 'tanks2', ['D04', 'D09'], 'propulsion'),
    ('Structure: spine and core', ['spine', 'core_hull'], None, 'spine', ['D04', 'D05'], 'structure'),
    ('Manufacturing, spares, stores', ['spares', 'core_pod'], 'manufacturing', 'core', ['D04', 'D08'], 'manufacturing'),
    ('Medical', ['hab_contents'], 'medical', 'ringH', ['D08', 'D15'], 'habitation'),
    ('Emergency refuge and evacuation', ['core_hull'], None, 'core', ['D15'], 'risks'),
    ('Arrival fleet and settlement kit', ['fleet', 'settlement'], None, 'fwd', ['D01', 'D04'], 'destination'),
    ('Forward erosion shield', ['fwd_shield'], None, 'fwd_shield', ['D01', 'D02'], 'radiation'),
]
for name, mi, lk, mod, dr, sec in SUB:
    miss = [x for x in mi if x not in item_ids] + ([f'load "{lk}"'] if lk and lk not in load_names else []) + \
           ([f'3D {mod}'] if mod not in mods else []) + [f'drawing {x}' for x in dr if x not in draw_ids] + ([f'section {sec}'] if sec not in routes else [])
    check(E, name, len(miss), 0, 0, 'missing', kind='abs', note='; '.join(miss) or 'mass ' + ', '.join(mi) + f' · 3D {mod} · drawings ' + ', '.join(dr) + f' · #{sec}')
brief = ['overview', 'architecture', 'model', 'drawings', 'gravity', 'habitation', 'agriculture', 'life-support', 'water', 'radiation', 'thermal',
         'energy', 'propulsion', 'structure', 'timeline', 'calculations', 'risks']
check(E, 'All 17 website sections named in the brief exist', len([x for x in brief if x not in routes]), 0, 0, 'missing', kind='abs')
views = re.findall(r"^\s{4}([A-M]): \{ title: '([^']+)'", v3d, re.M)
check(E, '3D views A to M exist', len(views), 13, 0, 'views', kind='abs', note=', '.join(f'{a} {t}' for a, t in views))
check(E, '15 technical drawings', len(draw_ids), 15, 0, 'drawings', kind='abs')
regs = [s['id'] for s in sheets.values() if not s['results']]
bad_sheets = [s['id'] for s in sheets.values() if not (s['results'] or s['tables']) or (s['equations'] and not s['inputs'])]
check(E, 'Every sheet has results or tables, and every sheet with equations lists its inputs', len(bad_sheets), 0, 0, 'incomplete sheets', kind='abs',
      note=f'{len(sheets)} sheets; registers whose result is a table: ' + ', '.join(regs) + ('; incomplete: ' + ', '.join(bad_sheets) if bad_sheets else ''))

# ------------------------------------------------------------------ F. sensitivity
F = 'F. Sensitivity'
sens = sorted(d['sensitivity'], key=lambda s: -s['swing'])
check(F, 'Every sensitivity point closes (finite, positive mass)', all(s[k] > 0 and math.isfinite(s[k]) for s in sens for k in ('M0_lo', 'M0_hi', 'Md_lo', 'Md_hi')), True,
      ok=all(s[k] > 0 and math.isfinite(s[k]) for s in sens for k in ('M0_lo', 'M0_hi', 'Md_lo', 'Md_hi')), note=f'{len(sens)} parameters, low and high')

# ------------------------------------------------------------------ G. JS mirror
Gg = 'G. Browser model matches the engine'
node = shutil.which('node') or str(Path.home() / 'nodejs' / 'node.exe')
try:
    r = subprocess.run([node, str(OUT / 'check_js.mjs')], capture_output=True, text=True, timeout=300, cwd=ROOT)
    out = r.stdout + r.stderr
    mf = re.search(r'(\d+) failures?', out)
    mw = re.search(r'worst[^\d]*([\d.]+) ?%', out)
    check(Gg, 'verify/check_js.mjs: JS model vs Python at baseline and every sensitivity point', int(mf.group(1)) if mf else -1, 0, 0, 'failures', kind='abs',
          note=(f'worst error {mw.group(1)} %' if mw else out.strip().splitlines()[-1] if out.strip() else 'no output'))
except Exception as ex:  # node missing
    check(Gg, 'verify/check_js.mjs ran', False, True, ok=False, note=str(ex))

# ------------------------------------------------------------------ H. file integrity
H = 'H. File integrity'
bad = []
for p in list((ROOT / 'site').rglob('*')) + list((ROOT / 'drawings').glob('*.svg')) + [ROOT / 'data' / 'design.json']:
    if p.is_file() and p.suffix in ('.html', '.js', '.css', '.json', '.svg', '.md'):
        txt = p.read_text(encoding='utf-8', errors='replace')
        if '�' in txt or 'â€' in txt or 'Ã©' in txt:
            bad.append(p.relative_to(ROOT).as_posix())
check(H, 'No mangled characters (U+FFFD or double-encoded UTF-8) in served files', len(bad), 0, 0, 'files', kind='abs', note=', '.join(bad))

# ------------------------------------------------------------------ report
n_fail = sum(not c['ok'] for c in checks)
lines = [f'# GENESIS-1000 verification report', '',
         f'Design data generated {design["generated"]}. {len(checks)} checks, **{len(checks) - n_fail} pass, {n_fail} fail**.',
         'Produced by `python verify/verify.py`, which re-derives the physics with its own constants rather than calling the engine.', '']
for grp in dict.fromkeys(c['group'] for c in checks):
    lines += [f'## {grp}', '', '| | Check | Value | Expected | Note |', '|---|---|---|---|---|']
    for c in (c for c in checks if c['group'] == grp):
        rel = {'rel': f'±{c["tol"]*100:g} %' if c['tol'] is not None else '', 'abs': f'±{fmt(c["tol"])}' if c['tol'] is not None else '', 'ge': '≥', 'le': '≤'}[c['kind']]
        exp = f'{rel} {fmt(c["expect"])}'.strip() if c['kind'] in ('ge', 'le') else f'{fmt(c["expect"])} {rel}'.strip()
        lines.append(f'| {"✔" if c["ok"] else "✘"} | {c["name"]} | {fmt(c["value"])} {c["unit"]} | {exp} | {c["note"]} |')
    lines.append('')
lines += ['## Sensitivity ranking', '', 'Swing in departure mass when each parameter moves across its range, everything else at baseline.', '',
          '| Parameter | Range | M0 low | M0 high | Trip low | Trip high |', '|---|---|---|---|---|---|']
for s in sens:
    lines.append(f'| {s["label"]} | {fmt(s["lo"])} to {fmt(s["hi"])} {s["unit"]} | {s["M0_lo"]/1e9:.2f} Mt | {s["M0_hi"]/1e9:.2f} Mt | {s["T_lo"]:.0f} yr | {s["T_hi"]:.0f} yr |')
lines += ['', '## Unresolved challenges', '', 'Items the design cannot close yet; each has a stated fallback.', '']
for o in d['open_items']:
    lines.append(f'- **{o["id"]}** {o["item"]} (handling: {o["handling"]})')
lines += ['- **O11** Infrared from the 1,500 K engine radiators reaches the cryogenic tank farm around the shadow-shield rim during burns; '
          'a view-factor study and a sunshade ring at the shield are needed (handling: cryogenic conditioning load carries a margin).', '']
(OUT / 'REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
(OUT / 'results.json').write_text(json.dumps({'generated': design['generated'], 'n': len(checks), 'fail': n_fail, 'checks': checks}, indent=1, default=str), encoding='utf-8')
print(f'{len(checks)} checks, {len(checks) - n_fail} pass, {n_fail} fail')
for c in checks:
    if not c['ok']:
        print(f'  FAIL [{c["group"]}] {c["name"]}: {fmt(c["value"])} vs {fmt(c["expect"])} {c["note"]}')
sys.exit(1 if n_fail else 0)
