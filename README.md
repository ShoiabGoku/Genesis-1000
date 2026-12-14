# GENESIS-1000 — The Interstellar Generation Ship Project

**Live site:** https://shoiabgoku.github.io/Genesis-1000/ (the `site/` folder, published by `.github/workflows/pages.yml` on every push to `main`).

A design study for a self-sustaining ship that carries 1,000 people from the solar system to Proxima Centauri b, one way, over about eight generations. The design is built from a single engineering model: every number on the website, in the drawings, in the 3D model and in the report comes from one Python engine and one data file.

**Baseline:** 8.60 Mt at departure, 2.18 Mt on arrival, 242-year trip at 0.02 c, 4.87 km long, two counter-rotating 467 m rings at 2.00 rpm giving 1.00 g, 5 mSv per year behind 6 m of water, 21.6 MWe of fission power. The habitat uses demonstrated technology at an unprecedented scale. The D-³He fusion engine is speculative (TRL 1-2), and the 3.7 Mt of helium-3 it needs is not obtainable today. See [docs/FEASIBILITY.md](docs/FEASIBILITY.md).

## Folder map

| Path | What it is |
|---|---|
| `calc/g1k/` | The engineering engine (Python 3, numpy). One module per system; each writes its calculation sheets. |
| `calc/run_all.py` | Runs the whole model: closure, 300-run population Monte Carlo, sensitivity study. Writes `data/`, `site/data/` and `docs/calcs/`. About 2 minutes. |
| `calc/drawings.py`, `calc/drawlib.py` | Generate the 15 technical drawings from the same data (SVG, PDF, PNG, plus the bound set) and lint them for overlapping text. |
| `calc/write_docs.py` | Writes the report documents in `docs/` from `data/design.json`. |
| `data/design.json` | Single source of truth: parameters (with source, status and range), all sheets, all derived data. |
| `docs/calcs/` | 32 calculation sheets, one Markdown file each: inputs with source and status, equations, assumptions, results, interpretation, uncertainty. |
| `docs/TECHNICAL-REPORT.md` | The engineering report, system by system. |
| `docs/FEASIBILITY.md` | What is feasible, with which technology, and what must be proven first. |
| `docs/DECISION-LOG.md`, `docs/RISK-REGISTER.md`, `docs/ROADMAP.md` | Decision log, risk register, roadmap and mission timeline. |
| `drawings/` | G1K-D01 to D15 (SVG, PDF, PNG), `G1K-drawing-set.pdf`, `layout-check.json` (text-overlap lint). |
| `site/` | The website: `index.html`, `css/site.css`, `js/app.js` (sections, charts, dashboard), `js/model.js` (browser copy of the mass closure), `js/viewer3d.js` (3D model, Three.js), `data/design.js`, `drawings/`. |
| `verify/` | `verify.py` (independent checks, writes `REPORT.md` and `results.json`), `check_js.mjs` (browser model vs Python), `viewer3d-measure.json` (dimensions measured on the 3D model). |

## Running it

```powershell
python calc/run_all.py
```

```powershell
python calc/drawings.py
```

```powershell
python verify/verify.py
```

```powershell
python calc/write_docs.py
```

```powershell
python -m http.server 8642 --directory site
```

Then open http://localhost:8642. The 3D model loads Three.js 0.169 from jsDelivr, so it needs a network connection.

Requirements: Python 3.11+ with numpy, scipy and matplotlib; Node.js 18+ for `verify/check_js.mjs`.

## Where each number comes from

| Quantity | Baseline | Computed in | Sheet |
|---|---|---|---|
| Distance, star and planet data | 4.2465 ly | `destination.py` | DST-01 |
| Ring radius, spin, deck gravities | R 224 m, 2.00 rpm, 1.00 to 0.92 g | `gravity.py` | AG-01 |
| Population, births, effective size | 1,000; Ne 524 | `population.py` | POP-01 |
| Diet and nutrition | 2,082 kcal per person per day | `population.py` | NUT-01 |
| Crop areas, yields, O₂ and CO₂ from crops | 69,106 m² of crop footprint | `agriculture.py` | AGR-01, AGR-02 |
| Ring decks, floor areas, sector layout | 5 decks, 12 sectors per ring | `habitat.py` | HAB-01, HAB-02 |
| Air, oxygen, CO₂, emergency reserves | 98 % O₂ closure by crops | `lifesupport.py` | ECL-01, ECL-02 |
| Water loops and losses | 286 kg/day lost | `lifesupport.py` | WAT-01 |
| Waste streams | 1.6 kg/day not recycled | `lifesupport.py` | WST-01 |
| Shield thickness and mass | 638 g/cm², 1.66 Mt | `radiation.py` | RAD-01 |
| Power budget and reactors | 21.6 MWe, 4 × 12 MWe + spare | `power_thermal.py` | POW-01, POW-02 |
| Heat rejection | 15 % / 22 % of ring skin radiates | `power_thermal.py` | THR-01 |
| Ring loads, hull, belts, spokes, dust | SF 4.0 on the hull | `structure.py` | STR-01, STR-02 |
| Ring frame finite-element check | 93 MPa peak with web frames | `fe.py` | STR-03 |
| Propulsion comparison, scenarios, trajectory | 242 yr, 179 TW jet | `propulsion.py` | PRP-01 to PRP-04 |
| Station layout, tank farm, mass items | 4,867 m long | `mass.py` | MAS-01 |
| Closure of geometry, mass and propellant | M0 8.60 Mt | `model.py` | MAS-01 |
| Sensitivity study | 20 parameters | `model.py` | MAS-02 |
| Trade study, timeline, risks, decisions, TRL, maintenance, arrival | | `programme.py` | CFG-01, TML-01, RSK-01, DEC-01, TRL-01, MNT-01, ARR-01 |

Parameters (`calc/g1k/params.py`) each carry a value, unit, status (data, requirement, design choice or assumption), source and, where uncertain, a low-high range used by the sensitivity study.

## How consistency is enforced

- The drawings and the 3D model read the `geometry` and `layout` blocks of `data/design.json`. Nothing is drawn or modelled from hand-entered dimensions.
- The dashboard's browser model is a line-for-line copy of the Python mass closure; `verify/check_js.mjs` compares the two at the baseline and at every sensitivity point.
- `verify/verify.py` re-derives the physics with its own constants. It covers gravity, the relativistic rocket equation, jet power, trajectory, shield mass from geometry and radiator area from Stefan-Boltzmann. It also checks that every budget closes, that the stations, clearances and shadow cone are right, and that the numbers printed on the drawings and measured on the 3D model match the geometry. Finally it checks that every subsystem has a mass, a location, a 3D module, a drawing and a site section.

## After changing a parameter

1. Edit `calc/g1k/params.py`.
2. `python calc/run_all.py`, then `python calc/drawings.py`.
3. `python verify/verify.py`. If the 3D geometry changed, re-capture `verify/viewer3d-measure.json` from the site (`window.__G1K3D.measure()` in the browser console on the 3D model section).
4. `python calc/write_docs.py`.
