# GENESIS-1000 engineering decision log

GENESIS-1000 · generated from `data/design.json` (2026-12-14 19:59) by `calc/write_docs.py`. All values in SI units unless stated; Mt = 10⁹ kg, kt = 10⁶ kg.

Each decision names the alternatives that lost and the calculation sheet that supports it.

| ID | Decision | Alternatives considered | Reason | Sheet |
|---|---|---|---|---|
| D01 | Destination: Proxima Centauri b, with no assumption it is habitable | Alpha Cen A/B systems (no confirmed planets) | Nearest known potentially habitable planet; ship must survive a no-go | DST-01 |
| D02 | Configuration: twin counter-rotating tori on a non-rotating spine | Cylinder, single torus, pods | Redundancy, biosecurity, zero net angular momentum | CFG-01 |
| D03 | 1.00 g on deck 1 at R = 224 m, 2.00 rpm | 0.8 g, 0.5 g, higher rpm | Only 1 g is evidence-based for pregnancy and development; <=2 rpm comfortable without adaptation | AG-01 |
| D04 | Agricultural ring at the same 1 g | 0.5 g agricultural ring | Multigenerational crop data exist only at 1 g; identical tooling; equal mass | AG-01 |
| D05 | Earth-normal atmosphere 101.3 kPa, 21 % O2 | Reduced pressure, enriched O2 | Fire safety, pregnancy, crops; hull mass is negligible next to the shield | ECL-01 |
| D06 | Residential dose target 5 mSv/yr | 20 mSv/yr (occupational) | Lifetime and in-utero exposure for 10 generations | RAD-01 |
| D07 | Co-rotating integral water shield | Static shield (Stanford Torus) | No gap control or spoke slot; belts cost a few % at 50 m/s rim speed | STR-01 |
| D08 | Agricultural shield equal to residential | Lighter 20 mSv/yr agricultural shield | Angular-momentum balance; full-standard refuge | RAD-01 |
| D09 | Shield water as heat sink and radiator | Separate radiators via rotary fluid joints | No rotary thermal joint; months of thermal inertia | THR-01 |
| D10 | Fission main power, N+1 + cold spare | Solar, fusion power | Only mature high-density source for centuries in the dark | POW-01 |
| D11 | D-3He pulsed fusion baseline | D-D, thermonuclear pulse, NEP, sails, antimatter | Shortest viable trip with least neutron load | PRP-01 |
| D12 | Cruise 0.020 c, 30-yr burns | 0.015 c optimum (M0 x T), 0.03 c | Fewer generations at ~40 % more mass | PRP-02 |
| D13 | Propulsion-agnostic aft interface | Integrated engine | Fallback propulsion possible | PRP-01 |
| D14 | Bioregenerative primary life support with 100 % physicochemical backup per ring | Physicochemical only | Food must be grown anyway; diversity of methods | ECL-02 |
| D15 | Managed family size + cryobank | Unmanaged reproduction | Ne ~ 500+ required | POP-01 |
| D16 | 10-year sealed rehearsal before departure | Depart after construction | Ecosystem and society proven while rescue is possible | TML-01 |
| D17 | Five decks per ring (iteration 2) | Four decks (iteration 1) | With four decks the agricultural ring was 104 % full with no growth reserve; a fifth deck fits the same 24 m tube at 0.92 g | HAB-02 |
| D18 | Broad founder age structure + forward-looking birth planning (iteration 2) | Young founders + replace-this-year's-deaths (iteration 1) | Iteration 1 let the population sag to ~840 and the dependency ratio reach ~4.5 when founders aged together | POP-01 |
| D19 | Engine radiators as four radial liquid-droplet sheets, edge-on to the engine | Radiators forward of the shadow shield | 4.6 km2 cannot fit inside the shadow cone; edge-on sheets see only grazing flux | PRP-03 |

## Open items

| ID | Item | Handling |
|---|---|---|
| O1 | Fusion engine physics (gain, rep rate, nozzle efficiency, neutron/X-ray fractions) | Scenario fallbacks S4, S5 |
| O2 | 3He procurement architecture and timeline | D-D fallback |
| O3 | Partial-gravity crop and human data (could allow a 0.5 g agricultural ring and save mass) | Hold 1 g |
| O4 | Governance model and reproductive policy acceptance | Social science programme |
| O5 | Detailed fire-suppression, smoke-control and evacuation timing study | Sector isolation assumed |
| O6 | Microbial-ecology management of a closed biosphere over centuries | Monitoring + sector isolation |
| O7 | Pharmaceutical and vaccine manufacturing capability | Pharmacy lab + stock |
| O8 | Communications link budget to Earth at 4.25 ly | 1 MW optical, 10 m aperture assumed |
| O9 | Shield-water convection and slosh dynamics, ballast control | Simulation needed |
| O10 | Interstellar large-grain population | Precursor probe data |
