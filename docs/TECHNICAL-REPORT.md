# GENESIS-1000 technical report

GENESIS-1000 · generated from `data/design.json` (2026-12-14 19:59) by `calc/write_docs.py`. All values in SI units unless stated; Mt = 10⁹ kg, kt = 10⁶ kg.

## 1. Summary

GENESIS-1000 is a design study for a ship that carries 1,000 people from the solar system to Proxima Centauri b, one way, over about 8 generations. The design closes on paper: every subsystem has a location, a mass, a power demand and a calculation sheet, the mass budget closes with the propellant it needs, and an independent check re-derives the key numbers.

| Quantity | Value |
|---|---|
| Population at departure / capacity | 1,000 / 1,200 |
| Departure mass | 8.60 Mt |
| Dry mass on arrival | 2.18 Mt |
| Propellant (D + ³He) | 6.25 Mt, of which ³He 3.75 Mt |
| Cruise speed / exhaust speed | 0.020 c / 0.030 c |
| Trip time | 242 years (2 × 30-year burns + 182-year coast) |
| Overall length / ring diameter over shields | 4,867 m / 467 m |
| Gravity on deck 1 / spin | 1.00 g at R = 224 m / 2.00 rpm |
| Habitat dose / shield | 5 mSv per year / 638 g/cm² (1.66 Mt, two rings) |
| Electrical power, average | 21.6 MWe (fission, 4 × 12 MWe + spare) |
| Jet power in burns | 179 TW |
| Crop area / diet | 69,106 m² / 2,082 kcal per person per day |
| Effective population size | 524 |

**Feasibility in one paragraph.** The habitat (rings, shield, life support, agriculture, power, structure) uses materials and processes that exist today; what has never been done is building it at kilometre scale in space and running a closed biosphere for centuries. The engine does not exist: D-³He fusion propulsion at hundreds of terawatts is speculative (TRL 1-2), and the 3.7 Mt of helium-3 it burns exceeds published estimates of the whole lunar inventory, so it has to come from the outer planets. The design is built so the habitat is independent of the engine choice; see [FEASIBILITY.md](FEASIBILITY.md).

## 2. Technology readiness

Every element is tagged with one of three readiness categories. Hypothetical propulsion is never presented as available.

### Demonstrated (flown or in industrial use; the gap is scale or lifetime)

| Technology | TRL | Status | Gap |
|---|---|---|---|
| Rotating habitat structure, Al 2219, CFRP stays | 9 | Demonstrated | Scale (km-class) never built in space |
| Water/HDPE radiation shielding | 9 | Demonstrated | Mass and water supply from asteroids |
| Physicochemical ECLSS (ISS-type) | 9 | Demonstrated | Reliability over centuries |
| Water recovery 98 % | 9 | Demonstrated (ISS 2023) | - |
| Controlled-environment agriculture (LED vertical farms) | 8 | Demonstrated on Earth | Closed-loop nutrients and pests |

### Major development (principle shown, needs a large programme)

| Technology | TRL | Status | Gap |
|---|---|---|---|
| SCWO waste processing | 6 | Development | Corrosion and salt handling |
| Bioregenerative life support (crops for whole diet) | 5 | Major development | Only 3-4 person, 1-yr tests (BIOS-3, Lunar Palace 1) |
| Magnetic bearings / rotary transformers at this scale | 5 | Development | Size and centuries of life |
| Cryopreserved gamete/embryo bank for centuries | 5 | Development | Radiation damage over centuries |
| MW-class space fission + Brayton | 4 | Major development | Never flown above ~5 kWe |
| ICF fusion ignition | 4 | Physics demonstrated (NIF 2022) | Gain ~4 vs ~500 needed, 1 shot/day vs ~100 Hz |
| Thermonuclear pulse propulsion | 3 | Physics demonstrated, prohibited | Treaties; pusher-plate ablation |
| Liquid-droplet radiators (1,500 K) | 3 | Major development | Droplet loss, collection |

### Speculative (no integrated demonstration; physics or industry not yet shown)

| Technology | TRL | Status | Gap |
|---|---|---|---|
| Fusion propulsion (magnetic nozzle) | 2 | Speculative | No integrated test |
| 3He extraction at Mt scale | 1 | Speculative | No industry exists |
| Antimatter propulsion | 1 | Speculative | Production ~1e-9 g/yr |
| Laser sail for Mt ship | 1 | Speculative | PW-class lasers, braking |

## Station layout

Stations along the ship axis, measured aft from the forward erosion shield (x = 0).

| Station | x (m) |
|---|---|
| fwd_shield | 0 |
| fwd0 | 20 |
| fwd1 | 160 |
| ringH | 300 |
| core0 | 400 |
| core1 | 560 |
| ringA | 640 |
| pwr0 | 760 |
| pwr1 | 900 |
| tank0 | 960 |
| tank_split | 1,391 |
| tank1 | 2,264 |
| shadow | 2,294 |
| engine | 4,707 |
| end | 4,867 |

## 3. Destination

**DST-01 Destination: Proxima Centauri b** ([sheet](calcs/DST-01.md))

| Result | Value | Unit |
|---|---|---|
| Distance | 4.017e+16 | m |
| One-way light time Earth-Proxima | 4.247 | yr |
| Instellation at Proxima b | 0.6573 | S_earth |
| T_eq (A=0.3, full redistribution) | 229.2 | K |
| T_eq (A=0.3, dayside only, tidally locked) | 272.6 | K |
| T_eq range low (A=0.4, full) | 220.6 | K |
| T_eq range high (A=0.1, dayside) | 290.3 | K |
| Kepler-check semi-major axis from P and M* | 0.04856 | AU |
| Median true mass (isotropic inclination) | 1.236 | M_earth |
| 90th-percentile true mass | 2.455 | M_earth |
| Radius if Earth-like rocky (median mass) | 1.059 | R_earth |
| Surface gravity if Earth-like rocky | 1.102 | g |
| Luminosity from R and Teff (Stefan-Boltzmann check) | 0.001413 | L_sun |

Proxima b receives 0.66x Earth's instellation, inside the conservative habitable zone; with Bond albedo 0.1-0.4 its equilibrium temperature spans 221-290 K. Surface temperature depends on an atmosphere that may not exist.

Habitability is unconfirmed. The red dwarf delivers ~30x Earth's EUV and ~250x its X-ray flux (Ribas et al. 2016) and frequent flares, including a 2016 superflare (Howard et al. 2018). Models show an Earth-like atmosphere could be stripped within 10-100 Myr unless replenished (Garcia-Sage et al. 2017; Airapetian et al. 2017).

The mission is therefore designed so that the ship itself remains a viable permanent habitat if the planet is unsuitable (the 'no-go' branch of the arrival strategy).

*System*

| Body | Type | Key parameters | Status |
|---|---|---|---|
| Proxima Centauri | M5.5 V red dwarf, flare star | 0.1221 M_sun, 0.141 R_sun, 0.00155 L_sun, ~4.85 Gyr | Measured |
| Proxima b | Rocky? (m sin i = 1.07 M_earth) | P 11.19 d, a 0.0486 AU, S 0.66 S_earth | Measured (RV) |
| Proxima d | Sub-Earth | m sin i 0.26 M_earth, P 5.12 d | Measured (RV, Faria 2022) |
| Proxima c | Candidate super-Earth / mini-Neptune | ~7 M_earth, P ~1,900 d | Disputed (Damasso 2020) |
| Alpha Cen A/B | G2 V + K1 V binary | ~13,000 AU (0.21 ly) from Proxima | Measured |

*Unknowns*

| Property | Current knowledge | How it gets resolved | Mission impact |
|---|---|---|---|
| Atmosphere | Unknown; may be stripped | JWST cannot use transits; ELT/ANDES reflected-light spectroscopy (2030s) | High |
| Surface temperature | 221-290 K equilibrium, real value needs atmosphere | Thermal phase curve (JWST MIRI attempted) | High |
| Water inventory | Could have lost an Earth ocean in pre-main-sequence phase (Ribas 2016) | Spectroscopy, ship's own approach survey | High |
| Magnetic field | Unknown | Radio emission searches; in-situ magnetometer | High |
| Radius / composition | ~1.06 R_earth if rocky | Astrometry (Gaia DR4/5) gives true mass | Medium |
| Flare environment | Frequent flares; superflare 2016 | Continuous monitoring (TESS, ground) | Medium (measured) |

Uncertainty: True mass: m sin i is measured, i is not. If the inclination is low the planet could be a super-Earth or mini-Neptune; the 90th-percentile mass for random inclination is 2.45 M_earth. Equilibrium temperature uncertainty is dominated by albedo and heat redistribution, not by stellar data. Stellar wind pressure at Proxima b is estimated at 10^3-10^4 times the solar wind at Earth (Garraffo et al. 2016); magnetospheric protection depends on an unmeasured planetary field.

## 4. Architecture trade

**CFG-01 Configuration trade study** ([sheet](calcs/CFG-01.md))

| Result | Value | Unit |
|---|---|---|
| Shield mass, single cylinder | 3.82 | Mt |
| Shield mass, single torus | 1.074 | Mt |
| Shield mass, rotating pods | 1.894 | Mt |
| Shield mass, twin tori | 1.663 | Mt |

A single big torus is the lightest (1.07 Mt vs 1.66 Mt) because one fat tube encloses more floor per unit of shield. The twin-tori layout pays 0.59 Mt for: a complete second refuge, separate crop and human atmospheres (biosecurity, CO2 enrichment), and near-zero net angular momentum, which is needed to flip the ship for braking.

An O'Neill cylinder wastes shield on end caps enclosing empty air; pods add end caps and lose walk-through continuity. A non-rotating central spine is common to every option because docking, propulsion, power and microgravity industry must not spin.

Selected: C4, twin counter-rotating tori (residential and agricultural) on a non-rotating spine, with a forward command section and aft power and propulsion. It combines options 2, 4 and 5 of the brief.

*Trade*

| Configuration | Shield mass Mt | Shield mass (score) | Redundancy / refuge | Angular-momentum balance | Gravity quality | Structure and maintenance | Biosecurity | Growth / modularity | Weighted score |
|---|---|---|---|---|---|---|---|---|---|
| C1 Single O'Neill-type cylinder | 3.82 | 2 | 1 | 1 | 5 | 2 | 2 | 2 | 2 |
| C2 Single torus (r = 17.0 m, 7 decks) | 1.07 | 5 | 2 | 1 | 4 | 3 | 2 | 3 | 3.2 |
| C3 Sixteen rotating pods on tethers | 1.89 | 3 | 4 | 3 | 3 | 2 | 4 | 4 | 3.2 |
| C4 Twin counter-rotating tori on a non-rotating spine (selected) | 1.66 | 4 | 5 | 5 | 5 | 4 | 5 | 4 | 4.5 |

## 5. Mass budget and closure

**MAS-01 Mass budget and propulsion closure** ([sheet](calcs/MAS-01.md))

| Result | Value | Unit |
|---|---|---|
| Fixed dry mass (habitat, shields, spine, power, cargo) | 2.019 | Mt |
| Propulsion hardware (engine, shadow shield, truss, radiators) | 0.0774 | Mt |
| Dry mass on arrival | 2.179 | Mt |
| Acceleration-phase tanks (jettisoned after burn 1) | 0.1673 | Mt |
| Acceleration propellant | 4.183 | Mt |
| Deceleration propellant | 2.066 | Mt |
| Departure mass | 8.596 | Mt |
| Radiation shields as share of dry mass | 76.31 | % |
| Overall length | 4,867 | m |
| Ring diameter over shields | 466.9 | m |

The ship's 2.18 Mt dry mass is 76 % radiation shield. The habitat equipment that the 1,000 people actually live in is a few percent: interstellar travel is first a shielding problem, then a propulsion problem.

At the baseline mass ratio each tonne of dry mass needs 2.94 t of propellant, so the departure mass is 8.60 Mt.

Overall length 4.87 km is set by the engine standoff (2.41 km) and the 1304 m tank farm (helium-3 is a very low-density liquid, 70 kg/m3).

*Items*

| ID | Item | Category | Station m | Mass t | Readiness |
|---|---|---|---|---|---|
| hab_shield | Residential ring: radiation shield (water + HDPE + walls + MLI) | Radiation shield | 300 | 831,526 | Demonstrated materials |
| hab_hull | Residential ring: pressure hull, frames and shield web plates | Ring structure | 300 | 12,044 | Demonstrated |
| hab_belt | Residential ring: hoop belts | Ring structure | 300 | 28,385 | Demonstrated |
| hab_spokes | Residential ring: six spokes with elevators | Ring structure | 300 | 2,587 | Demonstrated |
| hab_hub | Residential ring: rotating hub, bearing rotor, transfer locks | Ring structure | 300 | 2,185 | Development |
| hab_decks | Residential ring: decks and interior fit-out | Ring interiors and contents | 300 | 37,218 | Demonstrated |
| hab_contents | Residential ring: people, belongings, water, food stock | Ring interiors and contents | 300 | 3,060 | - |
| hab_eclss | Residential ring: air, water and waste plants + batteries | Life-support plants | 300 | 2,693 | Demonstrated / development |
| ag_shield | Agricultural ring: radiation shield (water + HDPE + walls + MLI) | Radiation shield | 640 | 831,526 | Demonstrated materials |
| ag_hull | Agricultural ring: pressure hull, frames and shield web plates | Ring structure | 640 | 12,044 | Demonstrated |
| ag_belt | Agricultural ring: hoop belts | Ring structure | 640 | 28,659 | Demonstrated |
| ag_spokes | Agricultural ring: six spokes with elevators | Ring structure | 640 | 2,587 | Demonstrated |
| ag_hub | Agricultural ring: rotating hub, bearing rotor, transfer locks | Ring structure | 640 | 2,185 | Development |
| ag_decks | Agricultural ring: decks and interior fit-out | Ring interiors and contents | 640 | 42,181 | Demonstrated |

*20 more rows in the full sheet.*

*Categories*

| Category | kt | % of dry mass |
|---|---|---|
| Radiation shield | 1,663 | 76.3 |
| Spine and core | 124.1 | 5.7 |
| Ring structure | 90.7 | 4.2 |
| Ring interiors and contents | 87.5 | 4 |
| Tankage | 82.6 | 3.8 |
| Propulsion hardware | 77.4 | 3.6 |
| Forward section and arrival fleet | 41.6 | 1.9 |
| Life-support plants | 8.6 | 0.4 |
| Power | 4 | 0.2 |

Uncertainty: Mass uncertainty is dominated by the radiation dose model and target (shield), and by fusion engine parameters (propellant and hardware). See MAS-02.

**MAS-02 Sensitivity of mass and trip time** ([sheet](calcs/MAS-02.md))

| Result | Value | Unit |
|---|---|---|
| Baseline departure mass | 8.596 | Mt |
| Baseline dry mass | 2.179 | Mt |
| Baseline trip time | 242.3 | yr |

Largest drivers of departure mass: Exhaust speed (14.6-6.8 Mt); Cruise speed (6.0-12.5 Mt); Deep attenuation length (6.7-10.6 Mt); Habitat dose target (9.6-7.3 Mt).

Exhaust speed and cruise speed act through the exponential rocket equation; the dose model and dose target act through the shield, which is most of the dry mass.

*Tornado*

| Parameter | Unit | Low | Baseline | High | M0 at low (Mt) | M0 at high (Mt) | Dry at low (Mt) | Dry at high (Mt) | Trip at low (yr) | Trip at high (yr) |
|---|---|---|---|---|---|---|---|---|---|---|
| Exhaust speed | c | 0.022 | 0.03 | 0.036 | 14.64 | 6.77 | 2.23 | 2.16 | 242 | 242 |
| Cruise speed | c | 0.015 | 0.02 | 0.025 | 5.97 | 12.49 | 2.14 | 2.24 | 313 | 200 |
| Deep attenuation length | g/cm2 | 110 | 140 | 170 | 6.73 | 10.61 | 1.71 | 2.69 | 242 | 242 |
| Habitat dose target | mSv/yr | 3 | 5 | 10 | 9.60 | 7.29 | 2.43 | 1.85 | 242 | 242 |
| Free-space GCR dose | Sv/yr | 0.7 | 1 | 1.3 | 7.92 | 9.11 | 2.01 | 2.31 | 242 | 242 |
| Tankage fraction | - | 0.025 | 0.04 | 0.06 | 8.34 | 8.95 | 2.15 | 2.22 | 242 | 242 |
| Engine specific mass | kg/W | 5.000e-08 | 1.000e-07 | 3.000e-07 | 8.56 | 8.75 | 2.17 | 2.22 | 242 | 242 |
| Burn duration | yr | 20 | 30 | 45 | 8.66 | 8.55 | 2.20 | 2.17 | 232 | 257 |
| Nozzle efficiency | - | 0.35 | 0.5 | 0.65 | 8.62 | 8.58 | 2.18 | 2.18 | 242 | 242 |
| Shadow-shield temperature | K | 1,700 | 2,000 | 2,300 | 8.62 | 8.59 | 2.18 | 2.18 | 242 | 242 |
| Waste-radiation fraction | - | 0.08 | 0.15 | 0.25 | 8.59 | 8.61 | 2.18 | 2.18 | 242 | 242 |
| Crop yield factor | - | 0.7 | 1 | 1.2 | 8.60 | 8.59 | 2.18 | 2.18 | 242 | 242 |
| LED efficacy | umol/J | 2.4 | 3 | 3.8 | 8.60 | 8.59 | 2.18 | 2.18 | 242 | 242 |
| Food loss fraction | - | 0.05 | 0.1 | 0.2 | 8.60 | 8.60 | 2.18 | 2.18 | 242 | 242 |

*6 more rows in the full sheet.*

Uncertainty: One-at-a-time ranges understate combined uncertainty; a joint Monte Carlo is a Phase-9 task.

## 6. Artificial gravity

**AG-01 Artificial gravity: rotation rate, radius and comfort** ([sheet](calcs/AG-01.md))

| Result | Value | Unit |
|---|---|---|
| Minimum radius for 1 g at 2 rpm | 223.6 | m |
| Chosen main-deck radius (rounded up) | 224 | m |
| Spin rate | 0.2092 | rad/s |
| Spin rate | 1.998 | rpm |
| Rotation period | 30.03 | s |
| Rim speed at deck 1 | 46.87 | m/s |
| Head-to-foot gravity gradient | 0.8036 | % |
| Coriolis ratio, walking 1.4 m/s | 0.05974 | - |
| Coriolis ratio, climbing 0.5 m/s | 0.02134 | - |
| Apparent weight walking prograde | 1.061 | g |
| Apparent weight walking retrograde | 0.9412 | g |
| Cross-coupled stimulus for 1 rad/s head yaw | 0.2092 | rad/s^2 |

A 2.0 rpm spin needs r >= 223.6 m for 1 g; the main deck is set at R = 224 m, giving 1.998 rpm, a 30.0 s period and a 46.9 m/s rim speed.

Coriolis ratio 0.060 and gradient 0.80 % are well inside every published comfort limit; walking along the spin direction changes apparent weight by +6.1 %.

1 g is selected for the residential ring: there is no human data at 0.5-0.8 g, and rodent data show bone and muscle loss scale with reduced loading. For a population that will conceive, gestate and raise ~10 generations, only 1 g is evidence-based.

Agricultural ring: plants grow at any g above ~0.1 g with forced convection, but seed-to-seed crop cycles over many generations have only been verified at 1 g. The agricultural ring therefore uses the same radius and 1 g: identical structure and tooling, interchangeable spares, and either ring can shelter the whole population. It counter-rotates to cancel angular momentum.

0.5 g at the same 2 rpm would need only a 112 m radius and quarter the hoop load per unit mass, so a lower-g agricultural ring is the main mass-saving option held in reserve if partial-g crop trials succeed before construction.

*Decks*

| Deck | Floor radius (m) | Gravity (g) |
|---|---|---|
| 1 | 224 | 1 |
| 2 | 219.5 | 0.98 |
| 3 | 215 | 0.96 |
| 4 | 210.5 | 0.94 |
| 5 | 206 | 0.92 |

*Trade*

| g level | rpm | Radius (m) | Rim speed (m/s) | Gradient (%) | Coriolis ratio (walk) | Hoop specific load v^2 (kJ/kg) |
|---|---|---|---|---|---|---|
| 1 | 1 | 894.3 | 93.6 | 0.2 | 0.03 | 8.77 |
| 1 | 2 | 223.6 | 46.8 | 0.81 | 0.06 | 2.19 |
| 1 | 3 | 99.4 | 31.2 | 1.81 | 0.09 | 0.97 |
| 1 | 4 | 55.9 | 23.4 | 3.22 | 0.12 | 0.55 |
| 0.8 | 1 | 715.4 | 74.9 | 0.25 | 0.037 | 5.61 |
| 0.8 | 2 | 178.9 | 37.5 | 1.01 | 0.075 | 1.4 |
| 0.8 | 3 | 79.5 | 25 | 2.26 | 0.112 | 0.62 |
| 0.8 | 4 | 44.7 | 18.7 | 4.03 | 0.149 | 0.35 |
| 0.5 | 1 | 447.1 | 46.8 | 0.4 | 0.06 | 2.19 |
| 0.5 | 2 | 111.8 | 23.4 | 1.61 | 0.12 | 0.55 |
| 0.5 | 3 | 49.7 | 15.6 | 3.62 | 0.179 | 0.24 |
| 0.5 | 4 | 27.9 | 11.7 | 6.44 | 0.239 | 0.14 |

*Same radius*

| g level | rpm at R = 224 m | Rim speed (m/s) | Coriolis ratio | Hoop load vs 1 g |
|---|---|---|---|---|
| 1 | 2 | 46.9 | 0.06 | 1 |
| 0.8 | 1.79 | 41.9 | 0.067 | 0.8 |
| 0.5 | 1.41 | 33.1 | 0.084 | 0.5 |

*Comfort*

| Criterion | Limit | Source | Design value |
|---|---|---|---|
| Spin rate | <= 2 rpm comfortable without adaptation; 2-4 rpm after adaptation; > 6 rpm problematic | Graybiel 1977 (slow-rotation room); Hall 2006; Globus & Hall 2017 | 2.00 rpm  OK |
| Rim speed | >= 6 m/s so walking does not swing apparent weight excessively | Hall 1997 | 46.9 m/s  OK |
| Coriolis ratio (walking) | <= 0.25 | Stone 1973 | 0.060  OK |
| Gravity gradient | < 5 % over body height | Stone 1973; Hall 1997 | 0.80 %  OK |
| Apparent-weight swing | +/- 10 % walking | Hall 1997 | +6.1 % / -5.9 %  OK |

*Health*

| System | Microgravity evidence | Partial-g evidence | Human data at 0.5-0.8 g | Conclusion |
|---|---|---|---|---|
| Bone | Microgravity: 1-1.5 % hip BMD loss per month (Lang 2004) | Rodent partial-weight-bearing at 40 % and 70 % still lost bone vs 100 % (Swift 2013; Ellman 2013) | No data | Full protection only shown at 1 g |
| Muscle | Soleus atrophy in microgravity | Mice at 1/6 g on ISS (JAXA MHU, 2021-22) showed partial protection only | No data | Graded dose-response; 1 g fully protective |
| Cardiovascular / vision | Fluid shift, SANS in microgravity | Unknown threshold | Unknown | Earth-normal 1 g |
| Pregnancy and development | Rodent flights: altered vestibular development (Ronca 2008) | No mammalian pregnancy studied in partial g | No data | Only 1 g is evidence-based |
| Vestibular / motion sickness | Driven by rpm, not g | At equal rpm, lower g needs a smaller radius |  |  |

Uncertainty: Comfort limits come from small, mostly male, short-duration slow-rotation-room studies (1960s-70s). Children's and older people's tolerance is extrapolated.

## 7. Population and genetics

**POP-01 Population dynamics and genetic sustainability** ([sheet](calcs/POP-01.md))

| Result | Value | Unit |
|---|---|---|
| Life expectancy reproduced by the life table | 82 | yr |
| Steady-state births per year | 12.24 | 1/yr |
| Effective population size (managed families) | 524.4 | persons |
| Ne / N | 0.5244 | - |
| Ne if family sizes were random (V_k = 2) | 367.1 | persons |
| Monte Carlo runs | 300 | - |
| Lowest population in any run | 919 | persons |
| Highest population in any run | 1,071 | persons |
| Probability of ever falling below 900 | 0 | - |
| Probability of ever exceeding capacity 1,200 | 0 | - |
| Steady-state dependency ratio (<15 and 65+ per working-age adult) | 0.7555 | - |
| Peak dependency ratio (founder ageing wave) | 1.503 | - |
| Equilibrium inbreeding if 10 % of births per generation use banked gametes | 0.4745 | % |

The managed population is stable: across 300 stochastic runs it never left 919-1071 people over 320 years, and births settle at ~12.2 per year.

Effective size Ne ~ 524 meets the Frankham (2014) long-term threshold (Ne >= 500) only because family sizes are equalised; with random family sizes Ne would drop to ~367.

1,000 people is therefore NOT automatically sustainable: it works only with (1) voluntary family-size guidance, (2) carrier screening and partner-matching advice to avoid recessive disease, and (3) a cryopreserved gamete/embryo bank that adds new genomes each generation and caps inbreeding.

Design iteration: the first founder set (80 % aged 21-40) with a 'replace this year's deaths' birth rule let the population sag to 836 and the dependency ratio spike to 4.47 when the founders aged together. Broadening the founder ages and planning births against the next 30 years of expected deaths holds the population at 966-1050 with a peak dependency ratio of 1.5.

The founder ageing wave is still the hardest demographic period (decades 4-7): healthy over-65s continue in teaching, archives and light work, and the second generation is planned to be large enough to staff every trade.

*Iteration*

| Founder age structure | Birth policy | Lowest N | Highest N | Peak dependency ratio | Status |
|---|---|---|---|---|---|
| Narrow (80 % aged 21-40) | Replace this year's deaths | 836 | 1,000 | 4.47 | first iteration |
| Narrow (80 % aged 21-40) | Replace next 30 years' expected deaths | 924 | 1,068 | 3.39 |  |
| Broad (25 % children, 70 % aged 18-50) | Replace this year's deaths | 923 | 1,000 | 1.87 |  |
| Broad (25 % children, 70 % aged 18-50) | Replace next 30 years' expected deaths | 966 | 1,050 | 1.5 | selected |

*Heterozygosity*

| Years | Generations | Heterozygosity lost, managed (%) | Lost, random families (%) |
|---|---|---|---|
| 100 | 3.3 | 0.32 | 0.45 |
| 250 | 8.3 | 0.79 | 1.13 |
| 500 | 16.7 | 1.58 | 2.25 |

*Founder alleles*

| Allele frequency in source population | Kept by 1,000 founders (%) | Kept with 10,000-donor bank (%) |
|---|---|---|
| 0.01 | 100 | 100 |
| 0.001 | 86.5 | 100 |
| 1.000e-04 | 18.1 | 86.5 |

*Literature*

| Study | Minimum population | Conditions |
|---|---|---|
| Moore 2003 | 150-180 | Strict marriage rules, 2,000-yr voyage |
| Marin & Beluffi 2018 (HERITAGE) | 98 minimum | Monte Carlo, strict breeding and social engineering |
| Smith 2014 | 14,000-44,000 | Retain genetic variation for 5 generations without intervention |
| Franklin 1980; Frankham 2014 | Ne >= 50 short term, Ne >= 500-1,000 long term | Conservation-genetics rule of thumb |
| This design | N = 1000, Ne ~ 524 | Managed family size + 10,000-donor cryobank + carrier screening |

Uncertainty: Cryopreserved germ cells accumulate radiation damage without repair; the bank sits in the most heavily shielded vault and is refreshed by a working bank in each ring. Social acceptance of reproductive guidance over 10 generations is the largest uncertainty and cannot be engineered; it is a governance problem (see Risks).

## 8. Habitation

**HAB-01 Habitat ring geometry and space programme** ([sheet](calcs/HAB-01.md))

| Result | Value | Unit |
|---|---|---|
| Tube centre-line radius | 214.5 | m |
| Gross deck area per ring | 124,061 | m2 |
| Net usable deck area per ring | 106,693 | m2 |
| Pressurised volume per ring | 609,705 | m3 |
| Programme per person | 94 | m2/person |
| Programme total at nominal population | 94,000 | m2 |
| Area per person at capacity (1,200) | 88.91 | m2/person |

Each torus has a 24 m pressure tube on a 214.5 m centre-line radius; 5 decks give 124,061 m2 gross and 106,693 m2 net.

The residential ring provides 107 m2 per person at 1,000 people and 89 m2 at the 1,200 surge capacity (EU housing alone averages ~40 m2/person; Stanford Torus planned ~67 m2 per person excluding agriculture).

Deck 1 (outermost) is the narrowest but has 1.00 g and the extra shielding of the bilge water below it: it hosts the hospital, nurseries and heavy workshops.

*Decks*

| Deck | Floor radius m | Offset from tube centre m | Usable width m | Gross area m2 | Gravity g |
|---|---|---|---|---|---|
| 1 | 224 | 9.5 | 14.66 | 20,637 | 1 |
| 2 | 219.5 | 5 | 21.82 | 30,090 | 0.98 |
| 3 | 215 | 0.5 | 23.76 | 32,094 | 0.96 |
| 4 | 210.5 | -4 | 20.55 | 27,178 | 0.94 |
| 5 | 206 | -8.5 | 10.86 | 14,062 | 0.92 |

*Program*

| Function | Programme m2/person | Need m2 | Allocated m2 | Allocated m2/person | Check |
|---|---|---|---|---|---|
| Private dwellings (family and single units) | 32 | 32,000 | 32,663 | 32.7 | OK |
| Community kitchens and dining | 4 | 4,000 | 5,052 | 5.1 | OK |
| Parks, plazas, green space | 12 | 12,000 | 11,023 | 11 | OK |
| Sports, pool, gym, arts | 6 | 6,000 | 6,022 | 6 | OK |
| Education (creche to university, library) | 5 | 5,000 | 6,150 | 6.1 | OK |
| Medical (hospital, surgery, maternity, mental health) | 2 | 2,000 | 3,898 | 3.9 | OK |
| Civic, governance, quiet and meeting spaces | 3 | 3,000 | 3,864 | 3.9 | OK |
| Offices, research labs, control rooms | 5 | 5,000 | 6,675 | 6.7 | OK |
| Workshops, manufacturing, maintenance | 6 | 6,000 | 6,102 | 6.1 | OK |
| ECLSS and utility plant | 5 | 5,000 | 5,146 | 5.1 | OK |
| Storage | 4 | 4,000 | 4,635 | 4.6 | OK |
| Main streets and circulation | 10 | 10,000 | 15,461 | 15.5 | OK |

*Hab sectors*

| Sector | Theme |
|---|---|
| H01 | Civic centre and flight control |
| H02 | Residential quarter A |
| H03 | Learning campus |
| H04 | Residential quarter B |
| H05 | Medical centre |
| H06 | Residential quarter C |
| H07 | Central park and sports |
| H08 | Residential quarter D |
| H09 | Residential quarter E |
| H10 | Workshops and manufacturing |
| H11 | Residential quarter F |
| H12 | Life-support plant |

Uncertainty: Psychological space needs over a lifetime in a closed world are uncertain; parks and 'sky' ceilings (high-CRI daylight-spectrum lighting) are allocated generously.

## 9. Agriculture and food

**NUT-01 Food energy and macronutrient demand** ([sheet](calcs/NUT-01.md))

| Result | Value | Unit |
|---|---|---|
| Population energy demand (eaten) | 2,082,035 | kcal/d |
| Mean per-capita energy | 2,082 | kcal/person/d |
| Energy that must be produced (incl. losses) | 2,313,372 | kcal/d |
| Protein RDA total | 46,075 | g/d |
| Protein design target (1.25 x RDA or 15 % energy) | 78,076 | g/d |
| Fat target (30 % energy) | 69,401 | g/d |
| Carbohydrate (remainder) | 286,280 | g/d |

The steady-state population needs 2.08 Gcal/d (2082 kcal per person, lower than an adult's 2,500 because ~18 % are children).

Protein is set at 1.25x RDA to protect muscle and bone over a lifetime; plant-dominated diets need varied protein sources (legumes + grains) for complete amino-acid profiles.

*By age*

| Group | People (steady state) | kcal/person/d | Mcal/d total | Protein RDA (kg/d) |
|---|---|---|---|---|
| Infants 0-1 | 12 | 700 | 9 | 0.14 |
| Children 1-8 | 99 | 1,337 | 132 | 1.65 |
| Youth 9-18 | 120 | 2,153 | 258 | 4.96 |
| Adults 19-50 | 363 | 2,354 | 855 | 18.56 |
| Adults 51-70 | 225 | 2,106 | 474 | 11.52 |
| Elders 71+ | 181 | 1,930 | 349 | 9.25 |
| Pregnancy and lactation |  |  | 6 |  |

Uncertainty: Activity level drives energy need +/-15 %; the 30 % growing-area margin covers it.

**AGR-01 Crop plan, growing area and lighting** ([sheet](calcs/AGR-01.md))

| Result | Value | Unit |
|---|---|---|
| Total lit growing area (incl. margin) | 76,184 | m2 |
| Growing area per person | 76.18 | m2/person |
| Deck footprint for crops | 69,106 | m2 |
| Deck area for mushrooms, insects and fish | 7,435 | m2 |
| Lighting electrical power | 9,786,919 | W |
| Lighting power per person | 9,787 | W/person |
| Lighting energy per year | 85.79 | GWh/yr |
| Edible dry biomass produced | 587.7 | kg/d |
| Total crop dry biomass | 1,287 | kg/d |
| Inedible residue (to mushrooms, insects, bioreactors) | 699.1 | kg/d |
| Crop transpiration (recovered as condensate) | 329.3 | t/d |
| Nitrogen uptake by crops | 39.21 | kg N/d |
| Protein supplied | 90.46 | kg/d |
| Protein share of energy | 17.38 | % |
| Fat share of energy | 18.94 | % |
| Gross photosynthetic O2 production | 1,441 | kg/d |
| Gross CO2 fixation | 1,982 | kg/d |

Feeding 1000 people needs 76,184 m2 of lit growing area (76 m2 per person incl. a 30 % margin), stacked into 69,106 m2 of deck.

Lighting dominates the ship's electricity: 9.8 MW (9.8 kW per person) at 3.0 umol/J. Every 10 % gain in LED efficacy saves ~0.9 MW.

The diet supplies 17 % of energy as protein and 19 % as fat; protein target met (90 kg/d vs 78 kg/d).

Crops are also the primary air-revitalisation system: gross photosynthesis exceeds human O2 demand because residue oxidation consumes part of it back (see ECL-01).

*Crops*

| Crop | Diet energy % | Edible dry kg/d | Yield g/m2/d | Growing area m2 | Tiers | Deck footprint m2 | DLI mol/m2/d | PPFD umol/m2/s | Photoperiod h | Cycle d | Lighting kW | Transpiration t/d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wheat (dwarf, e.g. USU-Apogee) | 22.0 | 133.9 | 20 | 8,706 | 2 | 7,021 | 50 | 694 | 20 | 75 | 1,679 | 43.5 |
| Rice (paddy, dwarf) | 12.0 | 73.1 | 12 | 7,914 | 2 | 6,382 | 40 | 926 | 12 | 90 | 1,221 | 39.6 |
| Potato | 14.0 | 90 | 22 | 5,316 | 2 | 4,287 | 28 | 486 | 16 | 105 | 574 | 21.3 |
| Sweet potato | 6.0 | 38.6 | 18 | 2,785 | 2 | 2,246 | 30 | 521 | 16 | 120 | 322 | 11.1 |
| Soybean | 8.0 | 41.1 | 6 | 8,911 | 2 | 7,186 | 35 | 810 | 12 | 90 | 1,203 | 40.1 |
| Peanut | 6.0 | 23.5 | 5.5 | 5,561 | 2 | 4,484 | 35 | 810 | 12 | 110 | 751 | 25 |
| Pulses (bean, lentil, chickpea) | 6.0 | 39.7 | 6 | 8,593 | 2 | 6,929 | 30 | 595 | 14 | 85 | 995 | 34.4 |
| Canola (oil) | 6.0 | 37.4 | 5 | 9,727 | 2 | 7,845 | 35 | 540 | 18 | 90 | 1,313 | 38.9 |
| Leafy greens | 1.5 | 13.9 | 7 | 2,578 | 4 | 1,039 | 17 | 295 | 16 | 30 | 169 | 7.7 |
| Fruiting vegetables (tomato, pepper) | 3.0 | 23.1 | 10 | 3,007 | 1 | 4,851 | 30 | 521 | 16 | 120 | 348 | 15 |
| Root and bulb vegetables | 3.0 | 19.8 | 8 | 3,222 | 3 | 1,732 | 22 | 382 | 16 | 75 | 273 | 11.3 |
| Fruit (strawberry, dwarf citrus, banana) | 6.0 | 42.1 | 6 | 9,113 | 1 | 14,699 | 25 | 496 | 14 | 365 | 879 | 41 |
| Spirulina (photobioreactor) | 1.5 | 11.6 | 20 | 752 | 3 | 404 | 20 | 231 | 24 | 1 | 58 | 0.4 |

*Secondary*

| Producer | Diet energy % | Edible dry kg/d | Feed / substrate dry kg/d | Deck area m2 |
|---|---|---|---|---|
| Oyster mushrooms (on straw) | 1.0 | 7.71 | 102.8 | 643 |
| Insects (cricket / mealworm) | 1.5 | 6.94 | 17.35 | 6,246 |
| Tilapia (aquaponics) | 2.5 | 12.57 | 53.88 | 546 |

Uncertainty: Yields over decades in closed systems are unproven (Biosphere 2 under-produced, mainly from low light and pests). A 30 % yield shortfall (yield factor 0.7) raises area and lighting by 43 %, covered partly by the area margin and partly by stored food while yields recover. Vitamin B12 is not produced by plants; supplied by fish, insects, and bacterial fermentation (Propionibacterium) in the food plant.

**AGR-02 Crop cycles, rotation, reserves and seed bank** ([sheet](calcs/AGR-02.md))

| Result | Value | Unit |
|---|---|---|
| Strategic reserve mass (dry staples) | 422.2 | t |
| Strategic reserve volume (bulk 0.75 t/m3) | 562.9 | m3 |
| Working stock | 52.05 | t |
| Seed bank mass (50 g per accession x 3 copies) | 1.8 | t |

A 730-day reserve (422 t of grains, legumes and oil) bridges a total crop loss; it is rotated (first-in first-out) and stored in the shielded core.

Seeds are kept in three copies: a working bank in each ring and a master vault at -20 C (plus liquid-nitrogen cryobank for tissue cultures and microbial consortia) in the core's most heavily shielded compartment. Accessions are regrown every 10-30 years depending on seed longevity.

*Cohorts*

| Crop | Cycle (d) | Cohorts (weekly) | Area per cohort m2 | Group |
|---|---|---|---|---|
| Wheat (dwarf, e.g. USU-Apogee) | 75 | 11 | 791 | Cereals |
| Rice (paddy, dwarf) | 90 | 13 | 609 | Cereals |
| Potato | 105 | 15 | 354 | Tubers |
| Sweet potato | 120 | 17 | 164 | Tubers |
| Soybean | 90 | 13 | 685 | Legumes |
| Peanut | 110 | 16 | 348 | Legumes |
| Pulses (bean, lentil, chickpea) | 85 | 12 | 716 | Legumes |
| Canola (oil) | 90 | 13 | 748 | Oil crops |
| Leafy greens | 30 | 4 | 644 | Vegetables |
| Fruiting vegetables (tomato, pepper) | 120 | 17 | 177 | Vegetables |
| Root and bulb vegetables | 75 | 11 | 293 | Vegetables |
| Fruit (strawberry, dwarf citrus, banana) | 365 | 52 | 175 | Fruit |
| Spirulina (photobioreactor) | 1 | 1 | 752 | Algae |

*Rotation*

| Element | Practice | Purpose |
|---|---|---|
| Hydroponic grain & tuber bays | Wheat -> soybean -> potato -> pulses (nitrogen-fixing legume every 2nd cycle in solid-media beds) | Breaks pathogen and root-exudate build-up |
| Nutrient solution | Each bay on its own solution loop, UV + ozone disinfection, full exchange every cycle | Contains Pythium / Fusarium outbreaks to one bay |
| Sanitation | 1 week fallow and steam/peroxide clean per cycle per bay | Pest break |
| Biosecurity | 12 sector airlocks, separate air per sector, quarantine nursery for new seed lots | A blight cannot spread ring-wide |
| Research plots | 5 % of area for breeding, variety trials, partial-g and low-light trials | Continuous improvement over generations |

Uncertainty: Seed viability under centuries of low-dose GCR is not measured; regeneration cycles reset accumulated damage.

**HAB-02 Agricultural ring layout** ([sheet](calcs/HAB-02.md))

| Result | Value | Unit |
|---|---|---|
| Total agricultural-ring area needed | 100,041 | m2 |
| Net area available | 106,693 | m2 |
| Utilisation | 93.77 | % |
| Unallocated growth reserve | 6,652 | m2 |

The agricultural ring needs 100,041 m2 of its 106,693 m2 (94 %); the remainder is a growth reserve for yield shortfalls.

Crops fill whole sectors in sequence so each sector is a biosecure unit with its own air loop, solution loops and airlocks.

*Demand*

| Function | Area m2 |
|---|---|
| Wheat (dwarf, e.g. USU-Apogee) | 7,021 |
| Rice (paddy, dwarf) | 6,382 |
| Potato | 4,287 |
| Sweet potato | 2,246 |
| Soybean | 7,186 |
| Peanut | 4,484 |
| Pulses (bean, lentil, chickpea) | 6,929 |
| Canola (oil) | 7,845 |
| Leafy greens | 1,039 |
| Fruiting vegetables (tomato, pepper) | 4,851 |
| Root and bulb vegetables | 1,732 |
| Fruit (strawberry, dwarf citrus, banana) | 14,699 |
| Spirulina (photobioreactor) | 404 |
| Mushrooms, insects and aquaculture | 7,435 |

*7 more rows in the full sheet.*

## 10. Life support

**ECL-01 Atmosphere: O2, CO2, humidity and emergency reserves** ([sheet](calcs/ECL-01.md))

| Result | Value | Unit |
|---|---|---|
| Population O2 consumption (energy-based) | 616.6 | kg/d |
| Population CO2 production | 737.8 | kg/d |
| Per-person O2 (population mean) | 0.6166 | kg/d |
| Physicochemical design load (BVAD x 1,200) | 979.2 | kg/d |
| CO2 removal design load (BVAD x 1,200) | 1,248 | kg/d |
| Gross O2 from crops | 1,441 | kg/d |
| O2 consumed oxidising residues and food waste | 848.8 | kg/d |
| Net O2 surplus (+) or deficit (-) | -24.23 | kg/d |
| Biological O2 closure (crops / consumers) | 98.35 | % |
| Air mass in the residential ring | 734.1 | t |
| CO2 rise if all scrubbing stops | 661.4 | ppm/d |
| Time to 5,000 ppm (8-h exposure limit) | 6.048 | d |
| Time to 2 % CO2 (severe impairment) | 28.73 | d |
| Time for ppO2 to fall 21.2 -> 16 kPa with zero O2 production | 67.57 | d |
| Stored LOX reserve (90 days, 1,200 people) | 88.13 | t |
| LOX volume | 77.24 | m3 |
| Chlorate candles (30 days) | 73.44 | t |
| LiOH canisters (30 days) | 44.93 | t |
| Human water vapour to condense | 2.28 | t/d |
| Crop transpiration to condense | 329.3 | t/d |
| CO2 removal and compression power | 46.11 | kW |
| Electrolysis power at full backup duty | 285.6 | kW |
| Average ECLSS air power (10 % electrolysis duty, fans, TCC) | 1.504 | MW |

People consume 617 kg O2 and exhale 738 kg CO2 per day. Crops produce 1,441 kg O2/d gross; after oxidising residues the biological loop closes at 98 % and the physicochemical plant trims the difference.

CO2, not O2, is the critical failure mode: with all scrubbing off, residential CO2 rises 661 ppm per day, reaching the 5,000 ppm limit in 6.0 days, while the O2 inventory alone lasts 68 days.

Each ring's physicochemical plant is sized for the whole 1,200-person capacity, so either ring can keep everyone alive if the other's air system or crops fail.

*Systems*

| Function | Technology | Location | Readiness |
|---|---|---|---|
| Primary O2 / CO2 | Crops in the agricultural ring (photosynthesis) | Agricultural ring, all crop sectors | Biological, TRL 4-5 at this scale (BIOS-3, Lunar Palace 1) |
| O2 transfer | Pressure-swing adsorption O2 concentrators export O2 to the residential ring | A12 air plant -> spine rotary unions -> H12 | Demonstrated (industrial PSA) |
| CO2 removal | Regenerable solid-amine thermal-swing beds, 14 per ring; CO2 compressed and piped to crops | Every sector (12) + 2 central units in H12 | Demonstrated (ISS, Orion) |
| CO2 reduction | Sabatier + methane pyrolysis (Bosch-type carbon recovery) when crops are down | H12 and A12 plants | Demonstrated / development (TRL 6) |
| O2 generation (backup) | PEM water electrolysis, 100 % population capacity per ring | H12 and A12 | Demonstrated (ISS OGS) |
| Trace contaminants | Catalytic oxidiser + activated carbon + KMnO4/photocatalytic ethylene scrubbing | Every sector air handler | Demonstrated |
| Humidity | Condensing heat exchangers; condensate to water recovery | Every sector | Demonstrated |
| Nitrogen | LN2 make-up store for leakage | Core module | Demonstrated |
| Stored O2 | LOX 88 t (90 d) | Core module tanks | Demonstrated |
| Unpowered emergency | Chlorate candles 73 t + LiOH 45 t (30 d) | Refuge rooms in every sector | Demonstrated (submarines, ISS) |

Uncertainty: Long-duration biological air regeneration has been demonstrated only for small crews (BIOS-3: 3 people, 180 days; Lunar Palace 1: 4 people, 370 days).

**ECL-02 Life-support redundancy and failure tolerance** ([sheet](calcs/ECL-02.md))

| Result | Value | Unit |
|---|---|---|
| Unit availability | 0.9918 | - |
| Units needed for full 1,200-person load | 7 | - |
| Probability one ring is below full capacity at a given moment | 5.608e-14 | - |
| Probability both rings short simultaneously | 3.145e-27 | - |

With 14 units of 15 % each, a ring needs 7 running to carry the whole 1,200-person load; the chance one ring is short at any moment is 5.6e-14 and both 3.1e-27.

*Tolerance*

| Failure | Response / remaining capability | Consequence |
|---|---|---|
| Single CO2 unit fails | 13 of 14 remain (capacity 195 % of full load) | None |
| One ring's entire air plant lost | Other ring sized for 1,200; air exchange via spine | Crowding; move to refuge berthing |
| Total crop failure | Physicochemical O2/CO2 for 100 %; 730-day food reserve | Austerity diet while replanting |
| All power lost | Batteries 8 h; then candles + LiOH 30 d; O2 inventory 68 d | Emergency reactors restart |
| Sector depressurisation | Bulkheads isolate 1 of 12; refuge rooms with suits | Evacuate within sector to refuge |
| Fire | Sector isolation, N2/water mist suppression, 21 % O2 (no enrichment) | Smoke extraction via sector loop |
| Toxic release / pathogen | Sector air isolation, HEPA, UV; separate agricultural atmosphere | Quarantine sector |

Uncertainty: Common-cause failures (contaminated sorbent batch, software fault) defeat statistical redundancy; mitigated by dissimilar backups (electrolysis vs crops vs chemical candles) and diverse software.

## 11. Water

**WAT-01 Closed-loop water management** ([sheet](calcs/WAT-01.md))

| Result | Value | Unit |
|---|---|---|
| Domestic water throughput | 60 | t/d |
| Urine (separate processor, N recovery) | 1.5 | t/d |
| Human humidity condensate | 2.28 | t/d |
| Crop transpiration condensate | 329.3 | t/d |
| Total daily water processed | 391.6 | t/d |
| True water loss after brine drying | 0.2858 | t/d |
| Water make-up per year | 0.1044 | kt/yr |
| Potable reserve tanks (30 days) | 1,800 | t |
| Nutrient-solution inventory | 1,905 | t |

The ship processes ~392 t of water per day, three-quarters of it crop transpiration, which is condensed as the purest stream on board and polished into drinking water.

After vacuum drying of brines the true loss is ~0.29 t/d; the radiation-shield water (computed in RAD-01) is the ship's strategic reservoir and covers centuries of make-up.

*Domestic*

| Use | L/person/d | Total t/d |
|---|---|---|
| Drinking and food preparation | 4.5 | 4.5 |
| Showers and personal hygiene | 25 | 25 |
| Laundry | 12 | 12 |
| Vacuum toilets | 4 | 4 |
| Dishwashing | 6 | 6 |
| Cleaning and miscellaneous | 8.5 | 8.5 |

Uncertainty: Loss to leakage and to unrecoverable chemical binding is uncertain by a factor of ~3; the shield reservoir margin covers it.

## 12. Waste and recycling

**WST-01 Waste processing and resource recovery** ([sheet](calcs/WST-01.md))

| Result | Value | Unit |
|---|---|---|
| Organic dry mass processed | 789.9 | kg/d |
| Carbon returned to the air as CO2 | 331.8 | kg C/d |
| Crop nitrogen uptake | 39.21 | kg N/d |
| Nitrogen in urine | 11 | kg N/d |
| Nitrogen lost as N2 / N2O in processing (8 %) | 3.137 | kg N/d |
| Biological N2 fixation by legumes (est. 60 % of legume N) | 7.041 | kg N/d |
| Mineral ash recovered (redissolved for hydroponics) | 42.69 | kg/d |
| Unrecoverable residue to storage | 1.567 | kg/d |
| Residue stored over 250 years | 143.1 | t |
| SCWO + bioreactor capacity (1.5 x average) | 1,185 | kg/d |
| Waste-plant electrical power (net of SCWO heat recovery) | 0.1599 | MW |

Every waste stream ends as CO2, water, mineral nutrients or manufacturing feedstock; supercritical water oxidation is the final step that guarantees the carbon loop closes and pathogens are destroyed.

Lost nitrogen (~3 kg N/d as N2 into the cabin air) is replaced by legume root nodules and a small electrochemical ammonia unit drawing N2 from the air, so the nitrogen loop closes without stored fertiliser.

Only ~1.6 kg/d (slag, unrecyclable composites) leaves the loops; it is packed into the core as additional shielding mass.

*Streams*

| Stream | kg/d (dry) | Process chain | Recovered as |
|---|---|---|---|
| Inedible crop residue | 699.1 | Mushroom substrate -> insect feed -> thermophilic aerobic bioreactor -> SCWO for refractory lignin | CO2, nutrients, protein |
| Food waste | 58.8 | Insect rearing (black soldier fly / mealworm), then bioreactor | Protein, frass fertiliser |
| Faeces | 32 | Anaerobic digestion (biogas) -> SCWO of digestate (pathogen-free) | CH4 -> CO2, water, P/K ash |
| Urine (solids; 1.5 L liquid per person) | 59 | Stabilisation -> biological nitrification -> distillation | Nitrate fertiliser, water |
| Plastics | 30 | Sort -> wash -> extrude to AM filament/pellets; degraded fraction -> pyrolysis oil -> SCWO | AM feedstock |
| Metals | 2 | Induction melting -> casting / gas atomisation to AM powder | Alloy stock |
| Electronics | 1 | Refurbish and harvest parts -> hydrometallurgy (Cu, Au, Ag, Sn) | Components, metals |
| Industrial | 5 | Solvent distillation, coolant filtration, residues -> SCWO | Recovered fluids |

Uncertainty: SCWO corrosion and salt plugging are known industrial problems; two trains per ring, titanium/Inconel liners, and on-board liner manufacture are planned.

## 13. Radiation and dust protection

**RAD-01 Galactic cosmic radiation shielding** ([sheet](calcs/RAD-01.md))

| Result | Value | Unit |
|---|---|---|
| Agricultural shield if sized only for its own dose target | 0.5409 | Mt |
| Extra shield carried for angular-momentum balance | 0.2907 | Mt |
| Total water-equivalent depth for residential target | 658.1 | g/cm2 |
| Residential shield areal density | 638.1 | g/cm2 |
| Residential water layer thickness | 6.029 | m |
| Residential ring outer radius (tube) | 18.97 | m |
| Residential shield mass | 0.8315 | Mt |
| Total depth for agricultural target | 658.1 | g/cm2 |
| Agricultural shield areal density | 638.1 | g/cm2 |
| Agricultural water layer thickness | 6.029 | m |
| Agricultural ring outer radius (tube) | 18.97 | m |
| Agricultural shield mass | 0.8315 | Mt |
| Total radiation shield mass | 1.663 | Mt |
| Water held in shields (strategic reservoir) | 1.594 | Mt |
| Shield mass saved per +1 mSv/yr relaxation (residential) | 40.05 | kt per mSv/yr |
| Typical adult annual dose (22 h residential + 2 h agricultural) | 5 | mSv/yr |
| Lifetime dose over 80 years | 0.4 | Sv |
| Excess lifetime cancer mortality (ICRP 5.5 %/Sv, LNT) | 2.2 | % |

Holding the residential ring to 5 mSv/yr needs 658 g/cm2 total (638 g/cm2 of shield, i.e. 6.03 m of water behind a 0.3 m HDPE liner): 0.83 Mt for the ring.

The agricultural ring's own 20 mSv/yr target would need only 444 g/cm2 (0.54 Mt); it carries 638 g/cm2 so the rings balance. The two shields total 1.66 Mt, the largest single item of the ship's dry mass.

Why so thick: GCR nuclei reach tens of GeV per nucleon. Thin shields barely help, and in aluminium the fragments and neutrons they produce can even raise the dose. Only depth comparable to Earth's atmosphere (1,033 g/cm2) restores near-terrestrial levels.

Solar particle events (near the Sun and Proxima's flares) are stopped by the first ~30-60 g/cm2, so the whole habitat is a storm shelter; no separate storm shelter is needed in the rings.

Each 1 mSv/yr of extra allowed dose in the residential ring saves ~40 kt of shield, and therefore ~112 kt of propellant at the baseline mass ratio.

Active magnetic shielding is not baselined: deflecting GeV protons needs ~10-20 T.m of bending power around a 470 m ring; large superconducting systems carry quench, mass and centuries-maintenance risk (TRL 2-3).

*Calibration*

| Case | Depth g/cm2 | Model mSv/yr | Observed / literature | Comment |
|---|---|---|---|---|
| Free space | 0 | 1,000 | ~800-1,000 (solar min, models); MSL/RAD cruise 660 near solar max | Assumption anchor |
| Thin spacecraft wall | 20 | 679 | HZETRN: 30-40 % reduction by 20 g/cm2 of H-rich material | 32 % reduction |
| Airliner, 11 km | 230 | 106.4 | ~50-70 mSv/yr at high latitude, solar min | Model ~1.5x high (conservative) |
| Sea level | 1,033 | 0.34 | ~0.3-0.4 mSv/yr cosmic component | Good agreement |

*Materials*

| Material | Density kg/m3 | Effectiveness vs water | Areal density needed g/cm2 | Thickness m | Mass Mt (residential ring) | Notes |
|---|---|---|---|---|---|---|
| Liquid hydrogen | 70.8 | 2.2 | 290 | 40.96 | 0.805 | Best per mass, but boils off; ~14x water's volume |
| Polyethylene (HDPE) | 950 | 1.1 | 580 | 6.11 | 0.754 | Very good; structural liner; ages under radiation; flammable |
| Lithium hydride | 780 | 1.15 | 555 | 7.11 | 0.745 | Excellent; reacts with water; brittle |
| Water | 1,000 | 1 | 638 | 6.38 | 0.837 | Good; doubles as reservoir and thermal mass; self-healing; recyclable |
| CFRP / graphite | 1,600 | 0.92 | 694 | 4.33 | 0.85 | Moderate; structural |
| Aluminium | 2,700 | 0.72 | 886 | 3.28 | 1.046 | Poor at depth (fragment and neutron production) |
| Regolith / rock | 1,800 | 0.68 | 938 | 5.21 | 1.184 | Poor per mass; only sensible if mined locally |

*Zones*

| Zone | Depth g/cm2 | Dose rate mSv/yr | Occupancy |
|---|---|---|---|
| Residential, school, medical, nursery | 658 | 5 | Continuous |
| Agricultural ring | 658 | 5 | ~2 h/day typical worker |
| Seed, gamete and data vault (core) | 1,000 | 0.43 | Unoccupied |
| Core workshops (microgravity) | 350 | 45.1 | Shift-limited: 4 h/day max |
| Spoke elevators | 250 | 92 | Minutes per day |
| EVA (suit only) | 1 | 978 | Hours per year; ~2.7 mSv per day outside |

Uncertainty: The deep attenuation length (110-170 g/cm2) and the free-space dose (0.7-1.3 Sv/yr) together change the required shield by roughly +/-20 %; see sensitivity study. Biological effectiveness of chronic low-dose HZE exposure over a lifetime (and in utero) is uncertain; dose targets follow terrestrial high-background experience, not space-agency career limits.

**STR-02 Interstellar dust and gas impacts** ([sheet](calcs/STR-02.md))

| Result | Value | Unit |
|---|---|---|
| Gas mass density | 4.683e-22 | kg/m3 |
| Kinetic energy of a hydrogen atom at cruise | 187.7 | keV |
| Dust energy fluence over the trip | 3,382,029 | J/m2 |
| Beryllium eroded (worst case, all energy vaporises) | 0.0554 | mm |
| Gas impact heating on forward faces | 0.05878 | W/m2 |

At 0.02 c each hydrogen atom arrives at ~188 keV: sputtering and implantation, not structural damage. Total dust erosion over the trip is under a millimetre of beryllium.

The real hazard is the rare large grain: a 1 mm grain carries the energy of several kilograms of TNT. The forward erosion shield (5 cm Be + Whipple standoff) protects the spine; the rings' forward faces present 6 m of water behind a bumper, which absorbs such an impact locally.

*Grains*

| Grain diameter | Mass kg | Impact energy J | TNT equivalent |
|---|---|---|---|
| 1 um | 1.31e-15 | 0.0235 | 5.62e-06 g TNT |
| 10 um | 1.31e-12 | 23.5 | 0.00562 g TNT |
| 100 um | 1.31e-09 | 2.35e+04 | 5.62 g TNT |
| 1000 um | 1.31e-06 | 2.35e+07 | 5.62e+03 g TNT |

Uncertainty: The interstellar population of grains larger than ~10 um is essentially unmeasured; the precursor probes and the ship's forward lidar/radar provide statistics during the first decades of cruise.

## 14. Thermal control

**THR-01 Thermal control: loads, rejection and reuse** ([sheet](calcs/THR-01.md))

| Result | Value | Unit |
|---|---|---|
| Heat generated in hab ring | 8.015 | MW |
| Outer skin area, hab ring | 160,629 | m2 |
| Radiator area needed on the skin, hab ring | 24,018 | m2 |
| Radiator fraction of skin, hab ring (deep space) | 14.95 | % |
| Radiator fraction near a star (1 AU-equivalent) | 43.86 | % |
| Cool-down with zero power and shuttered radiators, hab ring | 47.33 | days per K |
| Heat generated in ag ring | 11.58 | MW |
| Outer skin area, ag ring | 160,629 | m2 |
| Radiator area needed on the skin, ag ring | 35,900 | m2 |
| Radiator fraction of skin, ag ring (deep space) | 22.35 | % |
| Radiator fraction near a star (1 AU-equivalent) | 51.26 | % |
| Cool-down with zero power and shuttered radiators, ag ring | 47.33 | days per K |
| Brayton radiator area (two-sided) | 12,035 | m2 |
| Brayton radiator mass (6 kg/m2) | 72.21 | t |

The rings generate 8.0 MW (residential) and 11.6 MW (agricultural) of heat. Interstellar space is a 2.7 K sink, so the problem is controlled rejection: only 15.0 % and 22.3 % of each ring's outer skin must act as radiator; the rest is under MLI.

The shield water is the heat sink. With all power lost and radiators shuttered, the residential ring cools by only 1 K every 47 days, which gives months to restore heat before anything freezes.

No rotary fluid joint is needed for heat: each ring rejects its own heat through its own co-rotating shield skin.

Near a star (commissioning at 1 AU, orbit at Proxima b where instellation is 0.66 S_earth) the radiator fraction rises to 44 %; variable-emittance panels cover this.

*Temperatures*

| Location | Temperature K | Control |
|---|---|---|
| Space background | 2.7 | - |
| Propellant tanks (3He / D2) | 2-15 | Active cryocoolers + V-groove shields |
| Shield outer skin | 278 | Variable-emittance radiator panels + MLI |
| Shield water | 283 | Natural convection at 1 g + pumped loops |
| Agricultural ring air | 295-301 | Per-sector setpoints (rice/fish warmest) |
| Residential ring air | 293-297 | Per-dwelling control |
| Domestic hot water | 333 | Heat pumps (COP ~3) from the agricultural loop |
| Core module | 291-295 | Reactor waste-heat loop |
| Brayton radiators | 480 | Two-sided fins on the power section |
| Reactor coolant outlet | 1,150 | Lithium loop |
| Engine shadow shield face (during burns) | 2,000 | Carbon-carbon, radiative |

*Reuse*

| Waste heat source | Reused for |
|---|---|
| Crop lighting heat (agricultural loop, ~30 C) | Heat-pump hot water (60 C) for both rings; warms rice paddies and tilapia tanks (28 C); grain drying |
| Reactor waste heat (~480 K Brayton cooler) | Core module heating; SCWO feed preheat; vacuum distillation of brines; foundry preheat |
| SCWO reaction heat (>600 K) | Self-sustains the reactor; surplus to water distillation |
| Shield water (283 K) | Universal heat sink and centuries-long thermal flywheel |

Uncertainty: Natural convection inside 6 m water compartments and long-term biofouling of heat exchangers need full-scale testing.

## 15. Electrical power

**POW-01 Electrical power budget and generation** ([sheet](calcs/POW-01.md))

| Result | Value | Unit |
|---|---|---|
| Average electrical demand | 21.55 | MWe |
| Peak demand (x1.25) | 26.94 | MWe |
| Electrical power per person | 21.55 | kWe/person |
| Crop lighting share of demand | 45.41 | % |
| Power units needed at peak | 3 | - |
| Installed units (N+1) | 4 | - |
| Installed capacity | 48 | MWe |
| Reactor thermal power (average) | 76.98 | MWt |
| Reactor waste heat to Brayton radiators | 55.43 | MWt |
| Fuel fissioned over 500-yr reserve | 14.81 | t |
| Heavy metal loaded (10 % FIMA burn-up, fast spectrum with breeding) | 148.1 | t |
| Mass per 12 MWe unit (15 kg/kWe) | 180 | t |
| Power-section mass incl. replacement cores/vessels and fuel | 3,970 | t |
| Critical load (ship) | 5.473 | MWe |
| Battery energy per ring (8 h of half the critical load) | 21.89 | MWh |
| Battery mass per ring (LFP) | 192.7 | t |

Average demand is 21.6 MWe (22 kWe per person); crop lighting alone is 45 %. Food is the ship's dominant energy cost.

4 power units of 12 MWe give N+1 redundancy at the 26.9 MWe peak; one more unit is carried as a cold spare.

Over a 500-year reserve the reactors fission ~15 t of fuel; with fast-spectrum breeding (U-238 -> Pu-239) about 148 t of heavy metal is loaded. Fuel mass is negligible next to the shield.

*Loads*

| Load | MW | Location | Critical |
|---|---|---|---|
| Crop lighting (LED) | 9.79 | Agricultural ring |  |
| Crop environment (fans, pumps, dehumidification) | 0.88 | Agricultural ring |  |
| Air revitalisation (CO2, O2, trace gas, ventilation) | 1.5 | Both rings | yes |
| Water recovery and condensate polishing | 0.35 | Both rings | yes |
| Waste processing (SCWO, bioreactors) | 0.16 | Both rings |  |
| Dwellings (cooking, appliances, lighting) | 0.5 | Residential ring |  |
| Public lighting incl. park 'sky' panels | 0.83 | Residential ring |  |
| Manufacturing and workshops (average) | 3 | Residential ring + core |  |
| Computing, data centres (3 sites) | 0.6 | Rings + core | yes |
| Medical centre | 0.25 | Residential ring | yes |
| Education and research labs | 0.3 | Residential ring |  |
| Thermal-control pumps and heat pumps | 0.46 | Both rings | yes |
| Ring drives (bearing losses) | 0.1 | Hubs | yes |
| Propellant cryogenic conditioning | 1.5 | Tank farm | yes |

*1 more rows in the full sheet.*

*Generation*

| Element | Choice | Readiness |
|---|---|---|
| Main power | 4 x 12 MWe lithium-cooled fast reactors, UN fuel, closed He-Xe Brayton | Terrestrial fission mature; space MW-class TRL 3-4 |
| Spare | 1 cold-spare power module + replacement cores and vessels every ~60 yr | - |
| Emergency | 2 x 1 MWe heat-pipe reactors per ring hub (MegaPower-class) | TRL 4-5 |
| Storage | LFP batteries 22 MWh per ring; ring-flywheel reserve (see STR-01) | Mature |
| Early mission | Solar arrays while within ~3 AU during commissioning | Mature |
| Fusion | Engine is self-powered during burns; fusion for ship power is not assumed | Speculative |

Uncertainty: Space reactors above 1 MWe have never flown (largest: Soviet TOPAZ ~5 kWe; SNAP-10A 0.5 kWe). Centuries of operation require on-board fuel handling and vessel replacement.

**POW-02 Power distribution architecture** ([sheet](calcs/POW-02.md))

Lighting for crops is the first load shed (plants tolerate days of darkness); life support, medical and computing are never shed.

*Arch*

| Level | Design | Redundancy |
|---|---|---|
| Generation | 4 units, each on its own rectifier | N+1 plus cold spare |
| Main transmission | Two independent +/-6 kV DC buses (A/B) along the spine, physically separated on opposite truss faces | Either bus carries 100 % |
| Rotary interface | 3 contactless rotary transformers per hub (any 2 carry the ring), 20 kHz | 2-of-3 |
| Ring main | Closed ring main around each torus, sectionalised at every sector bulkhead | Fed from both ends |
| Sector substation | One per sector (12 per ring), 6 kV -> 400 V AC / 48 V DC | Cross-tie to neighbours |
| Critical loads | Dual-fed from two substations + sector battery | Uninterruptible |
| Emergency | Hub emergency reactors + batteries + ring-flywheel generation mode | Independent of main reactors |
| Monitoring | Power-management system with protection relays, arc-fault detection, load shedding priorities 1-5 | Triple-redundant controllers |

## 16. Propulsion

**PRP-01 Propulsion architecture comparison** ([sheet](calcs/PRP-01.md))

Chemical, nuclear-thermal and nuclear-electric rockets cannot reach Proxima within any human timescale for a Mt-class ship: the rocket equation caps cruise speed at about one exhaust speed.

Selected baseline: pulsed inertial-confinement fusion burning deuterium-helium-3, with a magnetic nozzle. This is NOT an existing capability. It is the least speculative architecture that can carry 1,000 people to Proxima and stop there within ~10 generations.

The ship's aft interface is propulsion-agnostic, so the habitat design stands whether fusion (D-3He or D-D) or a thermonuclear-pulse module is eventually fitted.

*Compare*

| Architecture | Exhaust speed km/s | Isp s | MR total | Best cruise speed | Trip years | Power / special need | Readiness | Verdict |
|---|---|---|---|---|---|---|---|---|
| Chemical (LOX/LH2) | 4.4 | 449 | 10 | 5.1 km/s (0.0000 c) | 251,312 | 0.0001 TW jet (30-yr burns) | Demonstrated (TRL 9) | No: >100,000 years |
| Nuclear thermal (solid core H2) | 9.0 | 918 | 10 | 10.4 km/s (0.0000 c) | 122,864 | 0.00042 TW jet (30-yr burns) | Ground-tested NERVA (TRL 6) | No: ~100,000 years |
| Nuclear electric (ion / MPD) | 100.0 | 10,197 | 10 | 115.1 km/s (0.0004 c) | 11,058 | 0.0518 TW jet (30-yr burns) | Ion flight-proven; MW-class TRL 3-4 | No: ~10,000 years and ~100 GWe |
| Nuclear pulse (thermonuclear, Orion-class) | 2,997.9 | 305,703 | 10 | 3,451.3 km/s (0.0115 c) | 369 | 46.6 TW jet (30-yr burns) | Physics demonstrated; prohibited by PTBT 1963 / OST 1967 (TRL 2-3) | Fallback: ~400-900 years |
| Fusion, D-D catalysed (ICF) | 5,995.8 | 611,406 | 10 | 6,901.8 km/s (0.0230 c) | 184 | 186 TW jet (30-yr burns) | Ignition 2022 (NIF); propulsion TRL 1-2 | Possible: ~250-450 years; neutron heat severe |
| Fusion, D-3He (ICF, magnetic nozzle) | 8,993.8 | 917,110 | 10 | 10,350.3 km/s (0.0345 c) | 123 | 419 TW jet (30-yr burns) | Propulsion TRL 1-2; 3He supply TRL 1 | Baseline: ~250 years |
| Antimatter (beamed-core pion) | 98,932 | 10,088,207 | 1.84 | 0.10 c | 52 | ~0.9 Mt antimatter | ~1e-9 g/yr produced (TRL 1) | No: needs ~1e8 kg of antiprotons |
| Laser-driven light sail | photons | - | n/a (no propellant) | 0.10 c (flyby only) | 42 | 1,633 TW laser | Gram-scale concept (Breakthrough Starshot) TRL 2 | No: ~10^4 TW laser for decades; braking unsolved |

*Selection*

| Criterion | Consequence |
|---|---|
| Trip shorter than ~10 generations | Only fusion and thermonuclear pulse qualify |
| Must brake at destination | Rules out laser sails (no practical braking for a Mt ship) and magnetic-sail-only braking (drag ~1 kN, see PRP-02) |
| Fuel obtainable at Mt scale | Antimatter impossible; D-3He needs outer-planet 3He mining (major development); D-D needs only seawater deuterium |
| Waste heat and neutrons | D-3He puts ~3 % of energy in neutrons vs 38 % for D-D: ~3-4x shorter shadow-shield standoff for the same jet power |
| Legality | Thermonuclear pulse propulsion violates current treaties; retained only as a documented fallback |

Uncertainty: Every fusion number (exhaust speed, target gain, rep-rate, nozzle efficiency) is a requirement, not a demonstrated value. NIF reached target gain ~4 (2025) at one shot per day; the engine needs gain ~500 at ~100 Hz-class rates for decades.

**PRP-02 Mission scenarios and trajectory** ([sheet](calcs/PRP-02.md))

| Result | Value | Unit |
|---|---|---|
| Mass ratio per phase | 1.948 | - |
| Departure mass | 8.596 | Mt |
| Dry mass on arrival | 2.179 | Mt |
| Total propellant | 6.249 | Mt |
| Helium-3 required | 3.747 | Mt |
| Deuterium required | 2.502 | Mt |
| Propellant volume | 6.636e+07 | m3 |
| Acceleration-phase thrust | 39.74 | MN |
| Initial acceleration | 4.623 | mm/s2 |
| Acceleration at end of burn 1 | 9.005 | mm/s2 |
| Jet power (burn 1) | 178.7 | TW |
| Fusion power (burn 1) | 376.2 | TW |
| Total jet energy | 2.527e+23 | J |
| Jet energy in years of 2024 world primary energy (6.2e20 J/yr) | 407.6 | yr |
| Distance covered in burn 1 | 0.2669 | ly |
| Coast distance | 3.647 | ly |
| Coast duration | 182.3 | yr |
| Total trip time (Earth frame) | 242.3 | yr |
| Time dilation gained over the coast | 13.32 | days |
| Generations born aboard (30-yr interval) | 8.078 | - |

Baseline: accelerate for 30 years to 0.020 c, coast 182 years, decelerate for 30 years. Arrival after 242 years, about 8.1 generations.

The ship leaves with 8.60 Mt and arrives with 2.18 Mt; 6.25 Mt of fusion fuel is burned, releasing 2.53e+23 J of jet energy, about 408 years of today's world primary energy use.

Why 0.02 c and not the M0 x T optimum (v = ve/2 = 0.015 c): the optimum ignores that closed-ecosystem, institutional and component-wear risks grow faster than linearly with time. 0.02 c costs ~40 % more departure mass and saves ~80 years (~3 generations).

Acceleration never exceeds 9.0 mm/s2 (~0.92 milli-g): the axial load tilts the apparent floor by 0.053 deg, imperceptible to the crew.

Braking: a magnetic sail (100 km loop) at 0.02 c in a 0.1 /cm3 medium gives ~1-2 kN of drag, ~10^-6 of the deceleration needed for this mass; braking must be propulsive.

Relativity is a small correction at 0.02 c (gamma = 1.00020, 13 days of time dilation over the coast), but energy grows with v^2: 0.1 c would need 25x the baseline jet energy and a mass ratio ~804.

*Scenarios*

| ID | Scenario | Fuel | Cruise (c) | ve (c) | MR total | M0 (Mt) | Propellant (Mt) | 3He (Mt) | Jet power (TW) | Standoff (km) | Trip (yr) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Fusion fast | D-3He | 0.030 | 0.030 | 7.39 | 18.39 | 15.61 | 9.36 | 496.8 | 4.02 | 172 |
| S2 | Fusion baseline | D-3He | 0.020 | 0.030 | 3.79 | 8.6 | 6.25 | 3.75 | 178.7 | 2.41 | 242 |
| S3 | Fusion economy (M0 x T optimum) | D-3He | 0.015 | 0.030 | 2.72 | 5.97 | 3.74 | 2.24 | 100.3 | 1.81 | 313 |
| S4 | D-D fusion fallback (no 3He) | D-D (catalysed) | 0.010 | 0.020 | 2.72 | 5.99 | 3.75 | 0 | 33.6 | 2.24 | 465 |
| S5 | Thermonuclear pulse fallback | D-D (catalysed) | 0.005 | 0.010 | 2.72 | 5.92 | 3.71 | 0 | 8.3 | 0.37 | 889 |

Uncertainty: Trip time is most sensitive to cruise speed and exhaust speed; see the sensitivity study (MAS-02).

**PRP-03 Fusion engine: standoff, shadow shield and waste heat** ([sheet](calcs/PRP-03.md))

| Result | Value | Unit |
|---|---|---|
| Engine-to-shadow-shield standoff | 2,413 | m |
| Shadow-shield radius | 157.5 | m |
| Shadow-shield mass (600 kg/m2: C-C face, LiH, W) | 46.76 | kt |
| Heat re-radiated by the shadow shield | 60.1 | GW |
| Standoff truss mass | 3.271 | kt |
| Engine driver waste heat | 2.319 | TW |
| Engine radiator area | 4.751 | km2 |
| Engine radiator mass (2 kg/m2) | 9.502 | kt |
| Engine mass (alpha x P_jet) | 17.87 | kt |

The engine radiates 56 TW of neutrons and X-rays in every direction. At 2000 K a carbon-carbon face can re-radiate 771 kW/m2, which fixes the shadow shield 2.41 km ahead of the engine. Everything else (tanks, power section, rings) sits in its shadow.

Driver recirculation is the hidden heat problem: even at target gain 500 the drivers and energy recovery reject 2.3 TW, which needs 4.8 km2 of 1,500 K liquid-droplet radiators along the standoff truss.

These two numbers, not the rocket equation, set the ship's length. D-D fuel would raise the waste-radiation fraction from ~0.15 to ~0.45 and lengthen the standoff by ~1.7x.

Uncertainty: Neutron and bremsstrahlung fractions, target gain and driver efficiency are each uncertain by factors of 2-3: this is the least mature subsystem on the ship.

**PRP-04 Navigation and targeting** ([sheet](calcs/PRP-04.md))

| Result | Value | Unit |
|---|---|---|
| Proxima transverse velocity | 23.78 | km/s |
| Velocity to match at arrival | 32.53 | km/s |
| Proxima's sideways drift during the trip | 1,216 | AU |
| Change in Proxima's distance during the trip | -1,135 | AU |
| Distance uncertainty from Gaia parallax (+/-0.05 mas) | 17.48 | AU |

Over 242 years Proxima moves ~1,216 AU sideways and ~1,135 AU closer, so the ship aims at its future position; the 33 km/s velocity match is under 0.6 % of the braking delta-v.

*Nav*

| Phase | Method | Accuracy |
|---|---|---|
| Departure | Deep Space Network ranging + optical navigation | km |
| Cruise | Star trackers + parallax of nearby stars + X-ray pulsar timing (XNAV) | ~1,000-10,000 km |
| Approach (last ~0.1 ly) | Ship's 10 m telescope resolves Proxima b (1.7 arcsec at 6,000 AU); engine gimbal steers during the 30-yr braking burn | Planetary-orbit insertion |
| Earth link | 1 MW-class optical transmitter, 10 m aperture; 4.25-yr one-way delay | Kbit/s-class at Proxima (est.) |

## 17. Structure

**STR-01 Rotating rings: loads, sizing and safety factors** ([sheet](calcs/STR-01.md))

| Result | Value | Unit |
|---|---|---|
| Rotating mass, residential ring | 0.9197 | Mt |
| Hoop tension, residential ring | 1.367 | GN |
| Hoop-belt cross-section, residential ring | 7.416 | m2 |
| Hoop-belt mass, residential ring | 28.38 | kt |
| Rotating mass, agricultural ring | 0.9269 | Mt |
| Hoop tension, agricultural ring | 1.378 | GN |
| Hoop-belt cross-section, agricultural ring | 7.488 | m2 |
| Hoop-belt mass, agricultural ring | 28.66 | kt |
| Hull thickness from pressure alone | 8.106 | mm |
| Hull skin thickness used | 10.11 | mm |
| Hull hoop stress at 101.3 kPa | 120.3 | MPa |
| Hull safety factor on ultimate | 3.956 | - |
| Tube-centre speed | 44.88 | m/s |
| Self-weight hoop stress of a bare Al ring (rho v^2) | 5.721 | MPa |
| Spoke length (hub to shield) | 179.5 | m |
| Spoke root tension (self-weight in spin) | 1.996 | MN |
| Spoke wall stress at root | 14.12 | MPa |
| Axial thrust load per ring | 8.282 | MN |
| Stay tension (6 effective stays) | 8.375 | MN |
| CFRP stay cross-section | 139.6 | cm2 |
| Magnetic bearing pressure at 1.2 T | 0.573 | MPa |
| Axial bearing pole area (SF 2) | 28.91 | m2 |
| Radial bearing load if 70 t (all occupants) gather on one side | 0.6574 | MN |
| Kinetic energy of one ring | 257.3 | MWh |
| Energy recoverable by a 2 % gravity reduction (one ring) | 5.146 | MWh |
| Spin-up time with 10 MW ring drives | 1.072 | d |
| Residual angular momentum (mass mismatch, before trim) | 6.925e+10 | N m s |
| Ring mass mismatch (trimmed with ring water ballast) | 7.193 | kt |
| Differential expansion hull vs outer wall over circumference | 0.527 | m |
| Expansion per shield-tank joint (48 compartments) | 10.98 | mm |

Each ring spins 0.92 Mt; the 45 m/s tube-centre speed makes the shield's centrifugal load a 1.37 GN hoop tension, carried by 7.4 m2 of Al belts (28 kt, ~3 % of ring mass).

A co-rotating integral shield is chosen over a static shield (Stanford Torus style): at this low rim speed the belts cost only a few % of ring mass, while a static shield needs a gap-control system, a spoke slot through the shield and separate supports.

Spokes carry little load (2.0 MN root tension); the ring is self-supporting in hoop tension. Spokes and their CFRP stays matter mainly during thrust (8.3 MN axial per ring).

Each ring stores 257 MWh of rotational energy. Slowing both counter-rotating rings by 2 % in gravity (via the ring drives in generator mode) releases 5.1 MWh each with zero net torque on the spine: roughly an hour of the critical load, a fuel-free bridge while reactors or batteries are switched, not a power source.

Fatigue is benign: spin loads are steady in the rotating frame; the cyclic loads are two thrust phases, rare sector pressure tests, and small occupant-motion imbalances. Creep and stress-corrosion of Al 2219 at 10-25 C are negligible at 150 MPa. Inspection by crawler robots and ultrasonic arrays.

*Safety*

| Member | Margin achieved | Required | Notes |
|---|---|---|---|
| Pressure hull | 4.0 on ultimate | >= 3.0 (centuries, crewed) | Burst-before-leak; 12 sector bulkheads |
| Hoop belts | 3.2 on ultimate | >= 3.0 | Steady load; 3 redundant belt sets |
| Spokes | 34 on ultimate | >= 3.0 | Lightly loaded; act as tension ties |
| CFRP stays | 3.3 on ultimate | >= 3.0 | Stress-rupture resistant fibre |
| Magnetic bearings | 2.0 on force | >= 2.0 | Rolling-element backup engaged during burns |
| Standoff truss (buckling) | 3.0 on Euler load | >= 3.0 | Guyed with spreaders every 500 m |

*Concentrations*

| Location | Cause | Mitigation |
|---|---|---|
| Spoke-to-hull junctions (6 per ring) | Pressure + spoke tension + shield penetration | Thickened insert ring, local water plug, crack-arrest straps |
| Hub bearing races | Thrust-phase axial load, imbalance | Magnetic bearings, segmented replaceable pads |
| Shield compartment corners | Hydrostatic 1 g head of ~6 m water (~60 kPa) | Radiused corners, baffles every 3 m |
| Sector bulkhead doors | Full 101 kPa differential if a sector is lost | Domed bulkheads, double doors |
| Standoff truss nodes and stays | Engine thrust (tens of MN) | Redundant load paths, inspection robots |
| Tank skirts in the tank farm | Thrust inertia of propellant | Distributed skirts, compliant mounts |

*Loadpath*

| Load | Path |
|---|---|
| Thrust | Engine -> thrust structure -> guyed standoff truss -> shadow shield frame -> tank-farm keel -> power section -> spine -> hub magnetic thrust bearings -> CFRP stays -> rings |
| Spin (centrifugal) | Ring contents -> decks -> pressure hull + water tanks -> hoop belts (self-balanced; no load into the spine) |
| Pressure | 101.3 kPa carried as membrane stress in hull, spokes and hub; isolated per sector |
| Imbalance | Occupant/water movement -> ring -> radial magnetic bearings -> spine; actively trimmed by pumping ballast water between compartments |

Uncertainty: Shield water sloshing during thrust onset and active ballast control dynamics need simulation; the very low acceleration (milli-g) keeps loads small.

**STR-03 Finite-element check of the ring cross-section frame** ([sheet](calcs/STR-03.md))

| Result | Value | Unit |
|---|---|---|
| Downward load per 2 m slice (decks, water, structure) | 8.652 | MN |
| Peak hull-frame stress, case A | 397.4 | MPa |
| Peak deflection, case A | 154.7 | mm |
| Peak hull-frame stress, case B | 93.41 | MPa |
| Peak deflection, case B | 49.96 | mm |
| Model size, case B | 567 | DOF |
| Largest support reaction (should be ~0, loads self-balanced) | 7.607e-07 | kN |
| Mass of web plates per ring (added to hull mass in STR-01) | 7.378 | kt |

Case A shows the problem: hung on the hull frames alone, the ~7.8 MN per 2 m slice of shield water, decks and structure bends the frames to 397 MPa (3x the allowable) with 155 mm deflection. A plain hull cannot carry its shield.

Case B is the design: at every frame station a 6 mm annular web plate joins the hull to the outer tank wall, so the shield becomes a 6 m deep ring frame (ship-style web frames). Peak hull-frame stress falls to 93 MPa and deflection to 50.0 mm. The web plates also divide the water into 2 m cells along the ring, limiting leaks and slosh.

Deck girders (1.0 m deep per frame) span wall-to-wall without columns; adding a column line at mid-span would halve their stress and is allowed for in the deck mass (300 kg/m2).

*Members*

| Case | Member group | Peak stress MPa | Margin (150 MPa allowable / stress) | Check |
|---|---|---|---|---|
| A: hull frames only | Hull frame | 397.4 | 0.38 | FAILS |
| A: hull frames only | Deck girders | 254.7 | 0.59 | FAILS |
| A: hull frames only | Deck-hull bracket | 155 | 0.97 | FAILS |
| B: deep web frames (annular web plate every 2 m) | Deck girders | 101.7 | 1.47 | OK |
| B: deep web frames (annular web plate every 2 m) | Hull frame | 93.4 | 1.61 | OK |
| B: deep web frames (annular web plate every 2 m) | Outer tank wall frame | 70.8 | 2.12 | OK |
| B: deep web frames (annular web plate every 2 m) | Deck-hull bracket | 63.3 | 2.37 | OK |
| B: deep web frames (annular web plate every 2 m) | Annular web plate (posts) | 43.5 | 3.45 | OK |
| B: deep web frames (annular web plate every 2 m) | Annular web plate (shear) | 18.7 | 8.01 | OK |

Uncertainty: A 2-D slice ignores the torus curvature (R_c / r ~ 18) and out-of-plane hoop interaction; a shell FE model of a full sector with spoke junctions is a Phase-9 task.

## 18. Manufacturing and maintenance

**MNT-01 Manufacturing, maintenance and spares** ([sheet](calcs/MNT-01.md))

| Result | Value | Unit |
|---|---|---|
| Parts manufactured per year | 1,200 | t/yr |
| Net feedstock consumed over the trip | 29,080 | t |
| Feedstock and spares carried (sized for the 500-yr reserve) | 60,000 | t |
| Stock / consumption over this trip | 2.063 | - |

Replacing ~2 % of the 60 kt of equipment each year means making ~1,200 t of parts per year. Recycling 90 % of the old material, the trip consumes ~29 kt of feedstock against 60 kt carried.

The hardest item to make on board is advanced microelectronics: the ship carries a shielded stockpile of chips (three full replacement sets of every critical controller) plus a 1 um-class fabrication line for robust, simple parts, and designs avoid single-source chips.

Knowledge is a maintained system: complete engineering archives (with redundancy across three data centres), apprenticeship in every trade, and a design rule that every system can be repaired with on-board tools.

*Facilities*

| Facility | Location | Capability |
|---|---|---|
| Metal additive manufacturing (powder-bed fusion, DED, wire-arc) | H10 deck 2 | Parts up to 2 m; Al, Ti, steel, Inconel |
| Machine shop (CNC lathes, mills, grinders, EDM) | H10 deck 1 | Precision finishing of AM parts, bearings, seals |
| Foundry and powder atomisation (1 t induction furnace) | H10 deck 1 / core | Recycled metal to castings and AM powder |
| Polymer plant (extrusion, injection, FDM, film) | H10 deck 2 | Recycled plastics; HDPE shield liner repair |
| Electronics lab (PCB fab, SMT, 1 um 'maker fab', test) | H10 deck 3 | Boards and simple ICs; advanced chips from a shielded stockpile |
| Textiles (lyocell from crop cellulose, recycled polyester) | H10 deck 3 | Clothing, filters |
| Chemical plant (electrolysis, micro Haber-Bosch, solvent recovery) | H12 / A12 | Process chemicals, fertiliser N make-up |
| Microgravity fabrication bay (large structures, robots) | Core module | Truss, tank and radiator repair; robot maintenance |
| Inspection robots (hull crawlers, in-tank ROVs, truss climbers) | Everywhere | Ultrasonic, eddy-current and visual inspection |

*Redundancy*

| Critical item | Installed | Needed | Spares carried | Made on board? |
|---|---|---|---|---|
| Fission power units | 5 | 4 | 1 cold spare + replacement cores/vessels | Partly (vessels, Brayton parts) |
| CO2 removal units | 28 | 7 | Sorbent stock 100 yr | Yes (sorbent synthesis) |
| Electrolysers | 4 | 1 | Membranes and catalysts | Partly |
| Water processors | 4 | 1 | Membranes, UV lamps | Yes |
| Rotary transformers | 6 | 4 | 2 spare cores | Yes |
| Hub magnetic bearings | 6 | 2 | Segmented pads | Yes |
| Flight computers (TMR) | 9 | 3 | Chip stockpile x3 | No (stockpile) |
| Navigation star trackers | 6 | 2 | Optics spares | Partly |
| Fusion pellet factories | 2 | 1 | Tooling | Yes |
| Fusion driver modules | 120 | 100 | +20 % modules | Partly |
| Medical imaging (CT/MRI) | 2 | 1 | Parts kits | Partly (no He-4 for MRI: use 0.5 T permanent-magnet MRI) |

Uncertainty: Skill retention over ~10 generations in a population of 1,000 is unproven; 30 % of adult working time is planned for maintenance, training and research.

## 19. Mission timeline and arrival

**TML-01 Mission timeline** ([sheet](calcs/TML-01.md))

| Result | Value | Unit |
|---|---|---|
| Departure to arrival | 242.3 | yr |
| Generations born aboard | 8.078 | - |

The 10-year sealed rehearsal in the solar system is the single most important risk reduction: an ecosystem or social failure can still be rescued there.

*Timeline*

| Phase | Start (yr from departure) | End | Content |
|---|---|---|---|
| Technology programme | -80 | -30 | Fusion propulsion demonstrator, MW-class space fission, closed-ecosystem tests of 100 then 1,000 people (ground) |
| Solar-system industry | -60 | -10 | Asteroid/lunar mining; outer-planet 3He extraction; in-space assembly yards |
| Construction | -30 | -10 | Spine, rings, shields filled with water from asteroid ice; power and engine |
| Sealed rehearsal | -10 | 0 | Full crew lives aboard, sealed, in the solar system for 10 years: proves the ecosystem and society before departure |
| Acceleration burn | 0 | 30 | Rings at 1 g; ~0.003-0.007 m/s2 thrust; phase-1 tanks dropped at the end |
| Cruise | 30 | 212 | Engine cold; precursor-probe data; ship society, education, maintenance |
| Flip and braking burn | 212 | 242 | Ship turned 180 deg (net angular momentum ~0); targeting during burn |
| Reconnaissance | 242 | 250 | Orbiters, probes, landers; decision gate |
| Settlement or orbital colony | 250 | 302 | Go / Partial / No-go |

**ARR-01 Destination arrival and reconnaissance strategy** ([sheet](calcs/ARR-01.md))

The ship is designed to remain habitable indefinitely: closed-loop life support, 500-year power and spares reserve, and a full-standard second ring. Colonisation can be delayed or abandoned without endangering the population.

Planetary protection: if Proxima b hosts life, landers follow strict sterilisation and humans stay in orbit until the biology is understood.

*Phases*

| Phase | Activities | Outputs |
|---|---|---|
| Before departure | Decades of ELT / ANDES / LIFE characterisation; precursor flyby probes (if a light-sail program exists); data relayed to the ship | Atmosphere detection, true mass, phase curve |
| Approach (last ~0.1 ly) | Ship's 10 m telescope: direct imaging and spectroscopy of b and d at 1-2 arcsec separation | Clouds, O2/H2O/CO2, surface temperature map |
| Orbit insertion | End of braking burn into a high Proxima orbit outside b's orbit, ship's shield handles flares | Safe parking |
| Remote survey (1-3 yr) | 4 orbiters: radar, magnetometer, IR/UV imaging, atmospheric limb sounding | Global maps, magnetic field, flare shielding |
| In-situ survey (2-5 yr) | 12 entry probes and 6 heavy landers with rovers; sample return to the ship's labs | Biology check (life detection before contact), soils, water |
| Decision gate | Go / Partial / No-go by the ship's assembly with science review | - |
| Go | Outposts at the terminator under regolith cover; fission power; greenhouses from ship stock | Gradual migration over decades |
| Partial | Orbital colony (the ship) plus robotic surface mining and research stations | Indefinite |
| No-go | Ship remains a permanent habitat; mine Proxima d / asteroids for volatiles and metals; option to refuel (3He if Proxima c is a gas-rich planet) for Alpha Centauri A/B, 0.21 ly away | Indefinite |

Uncertainty: Proxima's flares and strong stellar wind may make surface settlement require heavy shielding (several metres of regolith) even with an atmosphere.

## 20. Verification

`python verify/verify.py` re-derives the physics with its own constants and checks budgets, geometry, drawings, the 3D model, completeness and the browser model: **92 of 92 checks pass**. Full table: [verify/REPORT.md](../verify/REPORT.md).

| Group | Checks | Pass |
|---|---|---|
| A. Physics and units | 25 | 25 |
| B. Budgets close | 16 | 16 |
| C. Geometry | 11 | 11 |
| D. 2D and 3D agree with the geometry | 13 | 13 |
| E. Every subsystem is placed, budgeted, drawn and modelled | 24 | 24 |
| F. Sensitivity | 1 | 1 |
| G. Browser model matches the engine | 1 | 1 |
| H. File integrity | 1 | 1 |

## 21. Risks and limitations

Top of the register (likelihood × consequence, 1-5 each); the full register is in [RISK-REGISTER.md](RISK-REGISTER.md).

| ID | Risk | L | C | Score | Mitigation |
|---|---|---|---|---|---|
| R01 | Fusion propulsion never reaches the required gain, rep-rate and lifetime | 5 | 5 | 25 | Propulsion-agnostic aft interface; thermonuclear-pulse and D-D fallbacks; mission cannot start until demonstrated |
| R02 | 3He cannot be supplied at Mt scale | 5 | 4 | 20 | D-D fallback (S4) with longer trip and longer standoff; start outer-planet extraction decades ahead |
| R03 | Engine waste heat / neutron load exceeds design | 4 | 5 | 20 | Longer standoff, longer burns at lower power, higher-temperature radiators |
| R04 | Closed ecosystem collapses (pests, microbial imbalance, trace-gas build-up) | 3 | 5 | 15 | Sector biosecurity, 2-yr food reserve, physicochemical 100 % backup, 10-yr sealed rehearsal |
| R06 | Social or governance breakdown | 3 | 5 | 15 | Constitution with checks and balances, education, mediation, psychological services, two separable rings |
| R05 | Crop yields below plan over generations | 3 | 4 | 12 | 30 % area margin + growth reserve bays; breeding programme; seed bank |
| R07 | Loss of knowledge and skills | 3 | 4 | 12 | Apprenticeship, archives, 30 % time for maintenance/training |
| R10 | Microelectronics run out | 3 | 4 | 12 | Chip stockpile x3, 1 um maker fab, conservative designs |

**Unresolved.** O1 Fusion engine physics (gain, rep rate, nozzle efficiency, neutron/X-ray fractions) (Scenario fallbacks S4, S5). O2 3He procurement architecture and timeline (D-D fallback). O3 Partial-gravity crop and human data (could allow a 0.5 g agricultural ring and save mass) (Hold 1 g). O4 Governance model and reproductive policy acceptance (Social science programme). O5 Detailed fire-suppression, smoke-control and evacuation timing study (Sector isolation assumed). O6 Microbial-ecology management of a closed biosphere over centuries (Monitoring + sector isolation). O7 Pharmaceutical and vaccine manufacturing capability (Pharmacy lab + stock). O8 Communications link budget to Earth at 4.25 ly (1 MW optical, 10 m aperture assumed). O9 Shield-water convection and slosh dynamics, ballast control (Simulation needed). O10 Interstellar large-grain population (Precursor probe data). O11 Infrared from the 1,500 K engine radiators reaches the cryogenic tank farm around the shadow-shield rim during burns; needs a view-factor study.

## 22. Deliverables

- Calculation sheets: [docs/calcs/](calcs/index.md) (one Markdown file per sheet, inputs with source and status, equations, results, uncertainty).
- Engine: `calc/g1k/` (Python), run with `python calc/run_all.py`; browser mirror `site/js/model.js`.
- Drawings: `drawings/G1K-D01` to `D15` as SVG, PDF and PNG, plus the bound set `drawings/G1K-drawing-set.pdf`.
- 3D model: `site/js/viewer3d.js`, views A-M, built from the same geometry block as the drawings.
- Website: `site/index.html` (serve the `site` folder; see README).
- Decision log, risk register, roadmap, feasibility: this folder.
