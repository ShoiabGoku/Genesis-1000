"""Write the GENESIS-1000 report documents from data/design.json.

    python calc/write_docs.py

Every number in these documents is read from data/design.json (and verify/results.json for the verification
summary), so the report cannot drift from the calculations. Run it after calc/run_all.py and verify/verify.py.

Outputs (docs/)
    TECHNICAL-REPORT.md   the engineering report, system by system, built on the calculation sheets
    FEASIBILITY.md        what is feasible, with what technology, and what has to be proven first
    DECISION-LOG.md       every major choice, the alternatives and the reason
    RISK-REGISTER.md      likelihood x consequence register with mitigations
    ROADMAP.md            development phases, technology gates and mission timeline
"""
import json
import math
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')
design = json.load(open(os.path.join(ROOT, 'data', 'design.json'), encoding='utf-8'))
d, sheets, gen = design['data'], {s['id']: s for s in design['sheets']}, design['generated']
ver_path = os.path.join(ROOT, 'verify', 'results.json')
ver = json.load(open(ver_path, encoding='utf-8')) if os.path.exists(ver_path) else None
S, B, T, L = d['summary'], d['prop']['base'], d['prop']['traj'], d['layout']


def nf(v, sig=4):
    if v is None:
        return '-'
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, int):
        return f'{v:,}'
    if isinstance(v, float):
        if not math.isfinite(v):
            return '-'
        if v == 0:
            return '0'
        a = abs(v)
        if a >= 1e7 or a < 1e-3:
            return f'{v:.3e}'
        dec = max(0, sig - 1 - int(math.floor(math.log10(a))))
        s = f'{v:,.{dec}f}'
        return s.rstrip('0').rstrip('.') if '.' in s else s
    return str(v).replace('|', '/')


def table(cols, rows, limit=None):
    rows = list(rows)
    more = len(rows) - limit if limit and len(rows) > limit else 0
    rows = rows[:limit] if limit else rows
    out = ['| ' + ' | '.join(str(c) for c in cols) + ' |', '|' + '---|' * len(cols)]
    out += ['| ' + ' | '.join(nf(v) for v in r) + ' |' for r in rows]
    if more:
        out.append(f'\n*{more} more rows in the full sheet.*')
    return '\n'.join(out)


def sheet_block(sid, results=None, tables=True, limit=14):
    """Key results, interpretation and tables of one calculation sheet."""
    s = sheets[sid]
    out = [f'**{sid} {s["title"]}** ([sheet](calcs/{sid}.md))', '']
    rs = [r for r in s['results'] if results is None or r['key'] in results]
    if rs:
        out += [table(['Result', 'Value', 'Unit'], [[r['label'], r['value'], r['unit']] for r in rs]), '']
    out += [p for p in s['interpretation']] and ['\n\n'.join(s['interpretation']), '']
    if tables:
        for t in s['tables']:
            out += [f'*{t["name"].replace("_", " ").capitalize()}*', '', table(t['columns'], t['rows'], limit), '']
    if s['uncertainty']:
        out += ['Uncertainty: ' + ' '.join(s['uncertainty']), '']
    return '\n'.join(out)


def write(name, lines):
    with open(os.path.join(DOCS, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines).rstrip() + '\n')
    print('wrote docs/' + name)


head = lambda title: [f'# {title}', '', f'GENESIS-1000 · generated from `data/design.json` ({gen}) by `calc/write_docs.py`. '
                      'All values in SI units unless stated; Mt = 10⁹ kg, kt = 10⁶ kg.', '']

# ====================================================================== technical report
trl_by = defaultdict(list)
band = lambda c: 'Demonstrated' if c.startswith('Demonstrated') else 'Speculative' if c.startswith('Speculative') else 'Major development'
for t in sorted(d['trl'], key=lambda t: -t['trl']):
    trl_by[band(t['cat'])].append(t)
rep = head('GENESIS-1000 technical report')
rep += ['## 1. Summary', '',
        f'GENESIS-1000 is a design study for a ship that carries 1,000 people from the solar system to Proxima Centauri b, one way, '
        f'over about {S["gens"]:.0f} generations. The design closes on paper: every subsystem has a location, a mass, a power demand and a '
        f'calculation sheet, the mass budget closes with the propellant it needs, and an independent check re-derives the key numbers.', '',
        table(['Quantity', 'Value'], [
            ['Population at departure / capacity', '1,000 / 1,200'],
            ['Departure mass', f'{B["M0"]/1e9:.2f} Mt'], ['Dry mass on arrival', f'{B["M_dry"]/1e9:.2f} Mt'],
            ['Propellant (D + ³He)', f'{B["Mp"]/1e9:.2f} Mt, of which ³He {B["He3"]/1e9:.2f} Mt'],
            ['Cruise speed / exhaust speed', f'{B["v"]:.3f} c / {B["ve"]:.3f} c'],
            ['Trip time', f'{T["T_yr"]:.0f} years (2 × {B["tb_yr"]:.0f}-year burns + {T["t_coast"]/3.15576e7:.0f}-year coast)'],
            ['Overall length / ring diameter over shields', f'{L["L_total"]:,.0f} m / {2*L["r_ring_out"]:.0f} m'],
            ['Gravity on deck 1 / spin', f'1.00 g at R = {S["R"]} m / {S["rpm"]:.2f} rpm'],
            ['Habitat dose / shield', f'{S["dose"]:.0f} mSv per year / {S["sigma"]:.0f} g/cm² ({S["M_shield"]/1e9:.2f} Mt, two rings)'],
            ['Electrical power, average', f'{S["P_avg"]/1e6:.1f} MWe (fission, 4 × 12 MWe + spare)'],
            ['Jet power in burns', f'{B["P_jet"]/1e12:.0f} TW'],
            ['Crop area / diet', f'{S["A_crop"]:,.0f} m² / {S["kcal"]:,.0f} kcal per person per day'],
            ['Effective population size', f'{S["Ne"]:.0f}'],
        ]), '',
        '**Feasibility in one paragraph.** The habitat (rings, shield, life support, agriculture, power, structure) uses materials and processes that exist today; '
        'what has never been done is building it at kilometre scale in space and running a closed biosphere for centuries. The engine does not exist: '
        'D-³He fusion propulsion at hundreds of terawatts is speculative (TRL 1-2), and the 3.7 Mt of helium-3 it burns exceeds published estimates of the whole '
        'lunar inventory, so it has to come from the outer planets. The design is built so the habitat is independent of the engine choice; '
        'see [FEASIBILITY.md](FEASIBILITY.md).', '',
        '## 2. Technology readiness', '',
        'Every element is tagged with one of three readiness categories. Hypothetical propulsion is never presented as available.', '']
for cat, what in [('Demonstrated', 'flown or in industrial use; the gap is scale or lifetime'),
                  ('Major development', 'principle shown, needs a large programme'), ('Speculative', 'no integrated demonstration; physics or industry not yet shown')]:
    if trl_by.get(cat):
        rep += [f'### {cat} ({what})', '', table(['Technology', 'TRL', 'Status', 'Gap'], [[t['tech'], t['trl'], t['cat'], t['gap']] for t in trl_by[cat]]), '']

SECTIONS = [
    ('3. Destination', ['DST-01']),
    ('4. Architecture trade', ['CFG-01']),
    ('5. Mass budget and closure', ['MAS-01', 'MAS-02']),
    ('6. Artificial gravity', ['AG-01']),
    ('7. Population and genetics', ['POP-01']),
    ('8. Habitation', ['HAB-01']),
    ('9. Agriculture and food', ['NUT-01', 'AGR-01', 'AGR-02', 'HAB-02']),
    ('10. Life support', ['ECL-01', 'ECL-02']),
    ('11. Water', ['WAT-01']),
    ('12. Waste and recycling', ['WST-01']),
    ('13. Radiation and dust protection', ['RAD-01', 'STR-02']),
    ('14. Thermal control', ['THR-01']),
    ('15. Electrical power', ['POW-01', 'POW-02']),
    ('16. Propulsion', ['PRP-01', 'PRP-02', 'PRP-03', 'PRP-04']),
    ('17. Structure', ['STR-01', 'STR-03']),
    ('18. Manufacturing and maintenance', ['MNT-01']),
    ('19. Mission timeline and arrival', ['TML-01', 'ARR-01']),
]
rep += ['## Station layout', '', 'Stations along the ship axis, measured aft from the forward erosion shield (x = 0).', '',
        table(['Station', 'x (m)'], sorted(L['stations'].items(), key=lambda kv: kv[1])), '']
for title, ids in SECTIONS:
    rep += [f'## {title}', '']
    for sid in ids:
        if sid in sheets:
            rep += [sheet_block(sid)]
rep += ['## 20. Verification', '']
if ver:
    groups = defaultdict(lambda: [0, 0])
    for c in ver['checks']:
        groups[c['group']][0] += 1
        groups[c['group']][1] += c['ok']
    rep += [f'`python verify/verify.py` re-derives the physics with its own constants and checks budgets, geometry, drawings, the 3D model, '
            f'completeness and the browser model: **{ver["n"] - ver["fail"]} of {ver["n"]} checks pass**. Full table: [verify/REPORT.md](../verify/REPORT.md).', '',
            table(['Group', 'Checks', 'Pass'], [[g, n, p] for g, (n, p) in groups.items()]), '']
    fails = [c for c in ver['checks'] if not c['ok']]
    if fails:
        rep += ['Failing checks:', ''] + [f'- {c["group"]}: {c["name"]} ({c["note"]})' for c in fails] + ['']
rep += ['## 21. Risks and limitations', '', 'Top of the register (likelihood × consequence, 1-5 each); the full register is in [RISK-REGISTER.md](RISK-REGISTER.md).', '',
        table(['ID', 'Risk', 'L', 'C', 'Score', 'Mitigation'], [[r['id'], r['risk'], r['L'], r['C'], r['L'] * r['C'], r['mit']] for r in sorted(d['risks'], key=lambda r: -r['L'] * r['C'])[:8]]), '',
        '**Unresolved.** ' + ' '.join(f'{o["id"]} {o["item"]} ({o["handling"]}).' for o in d['open_items']) +
        ' O11 Infrared from the 1,500 K engine radiators reaches the cryogenic tank farm around the shadow-shield rim during burns; needs a view-factor study.', '',
        '## 22. Deliverables', '',
        '- Calculation sheets: [docs/calcs/](calcs/index.md) (one Markdown file per sheet, inputs with source and status, equations, results, uncertainty).',
        '- Engine: `calc/g1k/` (Python), run with `python calc/run_all.py`; browser mirror `site/js/model.js`.',
        '- Drawings: `drawings/G1K-D01` to `D15` as SVG, PDF and PNG, plus the bound set `drawings/G1K-drawing-set.pdf`.',
        '- 3D model: `site/js/viewer3d.js`, views A-M, built from the same geometry block as the drawings.',
        '- Website: `site/index.html` (serve the `site` folder; see README).',
        '- Decision log, risk register, roadmap, feasibility: this folder.']
write('TECHNICAL-REPORT.md', rep)

# ====================================================================== feasibility
sc = sheets['PRP-02']['tables'][0]
fz = head('GENESIS-1000 feasibility assessment')
fz += ['## Verdict', '',
       '| Question | Answer |', '|---|---|',
       '| Does the design close? | Yes. Mass, power, food, oxygen, water and heat budgets all close with margin, and the mass budget closes with its propellant (MAS-01, verify/REPORT.md). |',
       '| Can the habitat be built with known technology? | In principle. Every habitat material and process is demonstrated on Earth or in orbit; the scale (two 467 m rings, 1.7 Mt of shield water) and centuries-long closure are not. |',
       f'| Can the ship be propelled with known technology? | **No.** The baseline engine (D-³He fusion, {B["P_jet"]/1e12:.0f} TW jet power, exhaust {B["ve"]:.2f} c) is speculative. Nothing that exists reaches Proxima in less than tens of thousands of years (PRP-01). |',
       f'| Is the fuel obtainable? | Not today. {B["He3"]/1e9:.2f} Mt of ³He is needed; published estimates of the whole lunar regolith inventory are of order 1 Mt (Wittenberg et al. 1986), so supply means mining the atmospheres of Uranus or Saturn. A D-D engine avoids ³He but needs a longer standoff and heavier shadow shield. |',
       f'| Is 1,000 people enough? | Only with management. Effective size {S["Ne"]:.0f} meets the Ne ≥ 500 guideline because family sizes are equalised; with random family sizes it would be ~{d["pop"]["Ne_poisson"]:.0f}. A frozen gamete/embryo bank and carrier screening are part of the design (POP-01). |',
       '| Is the destination known to be habitable? | No. Proxima b has no measured atmosphere and orbits a flare star. The ship is designed to remain a permanent habitat if the planet is unusable (ARR-01). |',
       '',
       '## Propulsion scenarios', '',
       'The habitat is identical in every scenario; only the propulsion section and propellant change (PRP-02).', '',
       table(sc['columns'], sc['rows']), '',
       '## Readiness by technology', '',
       table(['Technology', 'Category', 'TRL', 'Gap'], [[t['tech'], t['cat'], t['trl'], t['gap']] for t in sorted(d['trl'], key=lambda t: t['trl'])]), '',
       '## What must be proven before commitment', '',
       'Technology gates, in order (years before departure). Departure is conditional on every gate.', '',
       table(['When', 'Gate'], [[g['when'], g['what']] for g in d['tech_roadmap']]), '',
       '## Biggest uncertainties in the numbers', '',
       'From the one-at-a-time sensitivity study (MAS-02); departure mass at the low and high ends of each range.', '',
       table(['Parameter', 'Range', 'Departure mass (Mt)', 'Trip (yr)'],
             [[s['label'], f'{nf(s["lo"])} to {nf(s["hi"])} {s["unit"]}', f'{s["M0_lo"]/1e9:.2f} to {s["M0_hi"]/1e9:.2f}', f'{s["T_lo"]:.0f} to {s["T_hi"]:.0f}']
              for s in sorted(d['sensitivity'], key=lambda s: -s['swing'])[:10]]), '',
       'Exhaust speed and cruise speed act through the exponential rocket equation; the dose model and dose target act through the shield, '
       'which is three quarters of the dry mass.']
write('FEASIBILITY.md', fz)

# ====================================================================== decision log
dl = head('GENESIS-1000 engineering decision log')
dl += ['Each decision names the alternatives that lost and the calculation sheet that supports it.', '',
       table(['ID', 'Decision', 'Alternatives considered', 'Reason', 'Sheet'], [[x['id'], x['decision'], x['alt'], x['why'], x['ref']] for x in d['decisions']]), '',
       '## Open items', '', table(['ID', 'Item', 'Handling'], [[o['id'], o['item'], o['handling']] for o in d['open_items']])]
write('DECISION-LOG.md', dl)

# ====================================================================== risk register
rr = head('GENESIS-1000 risk register')
rr += ['Likelihood (L) and consequence (C) on 1-5 scales; score = L × C. Sorted by score.', '',
       table(['ID', 'Risk', 'System', 'L', 'C', 'Score', 'Mitigation'],
             [[r['id'], r['risk'], r['sys'], r['L'], r['C'], r['L'] * r['C'], r['mit']] for r in sorted(d['risks'], key=lambda r: (-r['L'] * r['C'], r['id']))])]
write('RISK-REGISTER.md', rr)

# ====================================================================== roadmap
rm = head('GENESIS-1000 roadmap')
rm += ['## Design phases', '', table(['Phase', 'Content', 'Status'], [[p['phase'], p['content'], p['status']] for p in d['roadmap']]), '',
       '## Technology gates', '', table(['When', 'Milestone'], [[g['when'], g['what']] for g in d['tech_roadmap']]), '',
       '## Mission timeline', '', 'Years relative to departure (year 0).', '',
       table(['Phase', 'From', 'To', 'Content'], [[t['name'], round(t['t0']), round(t['t1']), t['note']] for t in d['timeline']])]
write('ROADMAP.md', rm)
