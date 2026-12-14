# GENESIS-1000 verification report

Design data generated 2026-12-14 19:59. 92 checks, **92 pass, 0 fail**.
Produced by `python verify/verify.py`, which re-derives the physics with its own constants rather than calling the engine.

## A. Physics and units

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | Spin rate from rpm, omega = 2 pi n / 60 | 0.2092 rad/s | 0.2092 ±0.0001 % |  |
| ✔ | Deck 1 apparent gravity, omega^2 R / g0 | 1 g | 1 ±0.5 % |  |
| ✔ | Spin rate within the comfort limit | 1.9981 rpm | ≤ 2 | Hall (2006) chart: 2 rpm needs no adaptation |
| ✔ | Rim speed, v = omega R | 46.8689 m/s | 46.8689 ±0.0001 % |  |
| ✔ | Deck 1 gravity scales with radius, g = r / R | 1 g | 1 ±1e-07 % |  |
| ✔ | Deck 2 gravity scales with radius, g = r / R | 0.9799 g | 0.9799 ±1e-07 % |  |
| ✔ | Deck 3 gravity scales with radius, g = r / R | 0.9598 g | 0.9598 ±1e-07 % |  |
| ✔ | Deck 4 gravity scales with radius, g = r / R | 0.9397 g | 0.9397 ±1e-07 % |  |
| ✔ | Deck 5 gravity scales with radius, g = r / R | 0.9196 g | 0.9196 ±1e-07 % |  |
| ✔ | Rotation period, 2 pi / omega | 30.0292 s | 30.0292 ±0.0001 % |  |
| ✔ | Burn 1 mass ratio M0 / (M0 - Mp1) = exp(atanh(v/c) c / ve) | 1.9479  | 1.9479 ±0.0001 % |  |
| ✔ | Burn 2 mass ratio (Mdry + Mp2) / Mdry = exp(atanh(v/c) c / ve) | 1.9479  | 1.9479 ±0.0001 % |  |
| ✔ | Mass after burn 1 = dry + burn-2 propellant + dropped tanks | 4.4127e+09 kg | 4.4127e+09 ±1e-07 % |  |
| ✔ | Relativistic correction to each mass ratio (vs classical exp(v/ve)) | 8.8914e-05 - | 0 ±0.001 | the engine uses the relativistic form; at 0.02 c it differs from Tsiolkovsky by 0.009 % |
| ✔ | Jet power, P = mdot ve^2 / 2 (burn 1) | 1.7869e+14 W | 1.7869e+14 ±0.2 % | uses the engine year length; 1e-3 level differences are the year definition |
| ✔ | Propellant split D : 3He at 1 : 1 by number | 0.5996 - | 0.5996 ±0.2 % |  |
| ✔ | Propellant = deuterium + helium-3 | 6.2488e+09 kg | 6.2488e+09 ±1e-07 % |  |
| ✔ | Trajectory covers the distance, x1 + x2 + v t_coast | 4.0175e+16 m | 4.0175e+16 ±0.2 % | Julian-year light year here; small differences are the light-year definition |
| ✔ | Trip time = two burns + coast | 7.6475e+09 s | 7.6475e+09 ±0.2 % |  |
| ✔ | Cruise speed reached | 5.9956e+06 m/s | 5.9958e+06 ±0.2 % |  |
| ✔ | Ship stops at Proxima | 2.3312e-07 m/s | 0 ±1 |  |
| ✔ | Time dilation over the coast (days of ship time saved) | 13.3208 d | 0 ±30 | gamma = 1.000200; the crew ages 13 days less than Earth over the coast: negligible for the design |
| ✔ | Shield water mass from torus geometry, rho 2 pi Rc pi (r1^2 - r0^2) | 7.9714e+08 kg | 7.9714e+08 ±0.2 % |  |
| ✔ | Water areal density, 100 g/cm2 per metre of water | 602.8673 g/cm2 | 638.0673 ±8 % | sigma also counts HDPE, tank wall and MLI, so it sits a few % above the water alone |
| ✔ | Engine droplet radiators reject the waste heat, 2 eps sigma T^4 A | 2.3186e+12 W | 2.3186e+12 ±2 % | two-sided sheets, eps 0.85 at 1,500 K |

## B. Budgets close

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | Mass items sum to the dry mass | 2.1795e+09 kg | 2.1795e+09 ±0.0001 % |  |
| ✔ | Fixed mass = dry mass less propulsion hardware and kept tanks | 2.0194e+09 kg | 2.0194e+09 ±0.0001 % |  |
| ✔ | Category totals sum to the dry mass | 2.1795e+09 kg | 2.1795e+09 ±0.0001 % |  |
| ✔ | Departure mass = dry + propellant + dropped tanks | 8.5956e+09 kg | 8.5956e+09 ±1e-07 % |  |
| ✔ | Propellant = burn 1 + burn 2 | 6.2488e+09 kg | 6.2488e+09 ±1e-07 % |  |
| ✔ | Shield mass in the budget = two ring shields | 1.6631e+09 kg | 1.6631e+09 ±1e-07 % |  |
| ✔ | Average demand covers the listed loads | 2.1554e+07 W | ≥ 2.0725e+07 | loads 20.73 MW; the rest is distribution loss and margin |
| ✔ | Running units cover peak demand | 3.6000e+07 W | ≥ 2.6943e+07 | 3 of 4 units at 12.0 MWe, one more cold spare |
| ✔ | One unit carries every critical load | 1.2000e+07 W | ≥ 5.2626e+06 | critical loads 5.26 MW |
| ✔ | Food energy produced >= eaten | 2.3134e+06 kcal/d | ≥ 2.0820e+06 | margin 11.1 % |
| ✔ | Protein >= requirement | 78,076.3175 g/d | ≥ 46,075.1003 |  |
| ✔ | Plants supply most of the oxygen (closure) | 98.3469 % | ≥ 95 | crops make 98 % of the O2 that people and decomposers use |
| ✔ | Physicochemical plant covers the oxygen gap | 979.2 kg/d | ≥ 24.225 | gap 24 kg/d, electrolysis capacity 979 kg/d |
| ✔ | Shield water covers make-up losses for the reserve period | 15,272.056 yr | ≥ 500 | 15,272 years of losses at 286 kg/d |
| ✔ | Effective population size >= 500 | 524.4246 persons | ≥ 500 | 50/500 rule of thumb; the design adds a frozen gamete/embryo bank and rotation rules (POP-01) |
| ✔ | Heterozygosity kept over the voyage, (1 - 1/2Ne)^t | 0.9923 - | ≥ 0.99 | 0.77 % lost in 8.1 generations |

## C. Geometry

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | Stations run bow to stern in order | yes  | yes |  |
| ✔ | Overall length = last station | 4,866.5819 m | 4,866.5819 ±1e-07 % |  |
| ✔ | Standoff, shadow shield to engine | 2,413.0633 m | 2,413.0633 ±0.0001 % |  |
| ✔ | Ring hab: no module inside its axial span (other than the spine) | 0 clashes | 0 ±0 |  |
| ✔ | Ring ag: no module inside its axial span (other than the spine) | 0 clashes | 0 ±0 |  |
| ✔ | Inside the engine shadow cone: Ring H outer radius | 286.5469 m | ≥ 233.4687 | cone radius 286.5 m vs 233.5 m |
| ✔ | Inside the engine shadow cone: Ring A outer radius | 264.5376 m | ≥ 233.4687 | cone radius 264.5 m vs 233.5 m |
| ✔ | Inside the engine shadow cone: Forward section | 295.6095 m | ≥ 24 | cone radius 295.6 m vs 24.0 m |
| ✔ | Inside the engine shadow cone: Core module | 280.0735 m | ≥ 32 | cone radius 280.1 m vs 32.0 m |
| ✔ | Inside the engine shadow cone: Tank farm at its aft end | 159.442 m | ≥ 150 | cone radius 159.4 m vs 150.0 m |
| ✔ | Engine radiators lie outside the shadow cone (they must see space; neutron and X-ray heating is in Q_eng) | 615.2805 m | ≥ 141.8795 | informational: the 615 m sheets stand well outside the cone by design; open item O1 covers the engine radiation fractions |

## D. 2D and 3D agree with the geometry

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | Drawing D01 states the overall length | 4,867 m | 4,866.5819 ±0.05 % |  |
| ✔ | Drawing D01 states the ring diameter | 467 m | 466.9373 ±0.2 % |  |
| ✔ | Drawing D03 dimensions the ring diameter | 466.9 m | 466.9373 ±0.05 % |  |
| ✔ | Drawing D05 deck 1 radius | 224 m | 224 ±1e-07 % |  |
| ✔ | Drawing D05 deck 5 gravity | 0.92 g | 0.9196 ±0.6 % |  |
| ✔ | Drawing layout lint: overlapping or clipped text | 0 problems | 0 ±0 | 15 sheets checked |
| ✔ | 3D model length (measured in the browser) | 4,866.582 m | 4,866.5819 ±0.01 % |  |
| ✔ | 3D model ring diameter (measured in the browser) | 466.9373 m | 466.9373 ±0.1 % |  |
| ✔ | 3D model deck1 radius (measured in the browser) | 224 m | 224 ±0.01 % |  |
| ✔ | 3D model ringH x (measured in the browser) | 300 m | 300 ±0.01 % |  |
| ✔ | 3D model ringA x (measured in the browser) | 640 m | 640 ±0.01 % |  |
| ✔ | 3D model shadow r (measured in the browser) | 157.5 m | 157.5 ±0.01 % |  |
| ✔ | 3D model tankfarm r (measured in the browser) | 150.8 m | 150 ±1 % | measured over the 0.8 m-deep stiffening rings outside the tank shells |

## E. Every subsystem is placed, budgeted, drawn and modelled

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | Command and navigation | 0 missing | 0 ±0 | mass fwd_section · 3D fwd · drawings D01, D02, D04 · #architecture |
| ✔ | Habitat ring (residential) | 0 missing | 0 ±0 | mass hab_hull, hab_decks, hab_contents · 3D ringH · drawings D05, D06, D08 · #habitation |
| ✔ | Agricultural ring and greenhouses | 0 missing | 0 ±0 | mass ag_hull, ag_decks, ag_contents · 3D ringA · drawings D06, D07 · #agriculture |
| ✔ | Artificial gravity (spin, bearings, spokes) | 0 missing | 0 ±0 | mass hab_spokes, ag_spokes, despun · 3D ringH · drawings D03, D05 · #gravity |
| ✔ | Radiation shield | 0 missing | 0 ±0 | mass hab_shield, ag_shield · 3D ringH · drawings D06, D14 · #radiation |
| ✔ | Air revitalisation and O2 | 0 missing | 0 ±0 | mass hab_eclss, ag_eclss, o2_n2 · 3D ringA · drawings D12 · #life-support |
| ✔ | Water recovery | 0 missing | 0 ±0 | mass hab_eclss · 3D ringH · drawings D11 · #water |
| ✔ | Waste processing | 0 missing | 0 ±0 | mass ag_eclss · 3D ringA · drawings D13 · #waste |
| ✔ | Nuclear power | 0 missing | 0 ±0 | mass power · 3D power · drawings D04, D10 · #energy |
| ✔ | Thermal control | 0 missing | 0 ±0 | mass hab_shield · 3D ringH · drawings D06, D10 · #thermal |
| ✔ | Propulsion: engine | 0 missing | 0 ±0 | mass engine · 3D engine · drawings D09 · #propulsion |
| ✔ | Propulsion: shadow shield and truss | 0 missing | 0 ±0 | mass shadow, truss · 3D shadow · drawings D09 · #propulsion |
| ✔ | Propulsion: radiators | 0 missing | 0 ±0 | mass engrad · 3D engrad · drawings D01, D09 · #thermal |
| ✔ | Propellant tankage | 0 missing | 0 ±0 | mass tanks2 · 3D tanks2 · drawings D04, D09 · #propulsion |
| ✔ | Structure: spine and core | 0 missing | 0 ±0 | mass spine, core_hull · 3D spine · drawings D04, D05 · #structure |
| ✔ | Manufacturing, spares, stores | 0 missing | 0 ±0 | mass spares, core_pod · 3D core · drawings D04, D08 · #manufacturing |
| ✔ | Medical | 0 missing | 0 ±0 | mass hab_contents · 3D ringH · drawings D08, D15 · #habitation |
| ✔ | Emergency refuge and evacuation | 0 missing | 0 ±0 | mass core_hull · 3D core · drawings D15 · #risks |
| ✔ | Arrival fleet and settlement kit | 0 missing | 0 ±0 | mass fleet, settlement · 3D fwd · drawings D01, D04 · #destination |
| ✔ | Forward erosion shield | 0 missing | 0 ±0 | mass fwd_shield · 3D fwd_shield · drawings D01, D02 · #radiation |
| ✔ | All 17 website sections named in the brief exist | 0 missing | 0 ±0 |  |
| ✔ | 3D views A to M exist | 13 views | 13 ±0 | A Complete spacecraft exterior, B Complete interior cutaway, C Habitat ring with artificial gravity, D Agricultural ring and greenhouse decks, E Command and navigation section, F Main propulsion system, G Nuclear power section, H Oxygen production and air recycling, I Water purification and recycling, J Waste management and recycling, K Radiation shielding cross-section, L Residential and medical facilities, M Complete exploded assembly |
| ✔ | 15 technical drawings | 15 drawings | 15 ±0 |  |
| ✔ | Every sheet has results or tables, and every sheet with equations lists its inputs | 0 incomplete sheets | 0 ±0 | 32 sheets; registers whose result is a table: POW-02, PRP-01, ARR-01, RSK-01, DEC-01, TRL-01 |

## F. Sensitivity

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | Every sensitivity point closes (finite, positive mass) | yes  | yes | 20 parameters, low and high |

## G. Browser model matches the engine

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | verify/check_js.mjs: JS model vs Python at baseline and every sensitivity point | 0 failures | 0 ±0 | worst error 0.0461 % |

## H. File integrity

| | Check | Value | Expected | Note |
|---|---|---|---|---|
| ✔ | No mangled characters (U+FFFD or double-encoded UTF-8) in served files | 0 files | 0 ±0 |  |

## Sensitivity ranking

Swing in departure mass when each parameter moves across its range, everything else at baseline.

| Parameter | Range | M0 low | M0 high | Trip low | Trip high |
|---|---|---|---|---|---|
| Exhaust speed | 0.022 to 0.036 c | 14.64 Mt | 6.77 Mt | 242 yr | 242 yr |
| Cruise speed | 0.015 to 0.025 c | 5.97 Mt | 12.49 Mt | 313 yr | 200 yr |
| Deep attenuation length | 110 to 170 g/cm2 | 6.73 Mt | 10.61 Mt | 242 yr | 242 yr |
| Habitat dose target | 3 to 10 mSv/yr | 9.60 Mt | 7.29 Mt | 242 yr | 242 yr |
| Free-space GCR dose | 0.7 to 1.3 Sv/yr | 7.92 Mt | 9.11 Mt | 242 yr | 242 yr |
| Tankage fraction | 0.025 to 0.06 - | 8.34 Mt | 8.95 Mt | 242 yr | 242 yr |
| Engine specific mass | 5.0000e-08 to 3.0000e-07 kg/W | 8.56 Mt | 8.75 Mt | 242 yr | 242 yr |
| Burn duration | 20 to 45 yr | 8.66 Mt | 8.55 Mt | 232 yr | 257 yr |
| Nozzle efficiency | 0.35 to 0.65 - | 8.62 Mt | 8.58 Mt | 242 yr | 242 yr |
| Shadow-shield temperature | 1,700 to 2,300 K | 8.62 Mt | 8.59 Mt | 242 yr | 242 yr |
| Waste-radiation fraction | 0.08 to 0.25 - | 8.59 Mt | 8.61 Mt | 242 yr | 242 yr |
| Crop yield factor | 0.7 to 1.2 - | 8.60 Mt | 8.59 Mt | 242 yr | 242 yr |
| LED efficacy | 2.4 to 3.8 umol/J | 8.60 Mt | 8.59 Mt | 242 yr | 242 yr |
| Food loss fraction | 0.05 to 0.2 - | 8.60 Mt | 8.60 Mt | 242 yr | 242 yr |
| Brayton efficiency | 0.22 to 0.33 - | 8.60 Mt | 8.60 Mt | 242 yr | 242 yr |
| Life expectancy | 75 to 88 yr | 8.60 Mt | 8.60 Mt | 242 yr | 242 yr |
| Distance to Proxima Centauri | 4.2462 to 4.2468 ly | 8.60 Mt | 8.60 Mt | 242 yr | 242 yr |
| Family-size variance | 0.4 to 2 - | 8.60 Mt | 8.60 Mt | 242 yr | 242 yr |
| Water recovery | 0.93 to 0.995 - | 8.60 Mt | 8.60 Mt | 242 yr | 242 yr |
| MLI effective emittance | 0.008 to 0.04 - | 8.60 Mt | 8.60 Mt | 242 yr | 242 yr |

## Unresolved challenges

Items the design cannot close yet; each has a stated fallback.

- **O1** Fusion engine physics (gain, rep rate, nozzle efficiency, neutron/X-ray fractions) (handling: Scenario fallbacks S4, S5)
- **O2** 3He procurement architecture and timeline (handling: D-D fallback)
- **O3** Partial-gravity crop and human data (could allow a 0.5 g agricultural ring and save mass) (handling: Hold 1 g)
- **O4** Governance model and reproductive policy acceptance (handling: Social science programme)
- **O5** Detailed fire-suppression, smoke-control and evacuation timing study (handling: Sector isolation assumed)
- **O6** Microbial-ecology management of a closed biosphere over centuries (handling: Monitoring + sector isolation)
- **O7** Pharmaceutical and vaccine manufacturing capability (handling: Pharmacy lab + stock)
- **O8** Communications link budget to Earth at 4.25 ly (handling: 1 MW optical, 10 m aperture assumed)
- **O9** Shield-water convection and slosh dynamics, ballast control (handling: Simulation needed)
- **O10** Interstellar large-grain population (handling: Precursor probe data)
- **O11** Infrared from the 1,500 K engine radiators reaches the cryogenic tank farm around the shadow-shield rim during burns; a view-factor study and a sunshade ring at the shield are needed (handling: cryogenic conditioning load carries a margin).
