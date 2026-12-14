# GENESIS-1000 feasibility assessment

GENESIS-1000 · generated from `data/design.json` (2026-12-14 19:59) by `calc/write_docs.py`. All values in SI units unless stated; Mt = 10⁹ kg, kt = 10⁶ kg.

## Verdict

| Question | Answer |
|---|---|
| Does the design close? | Yes. Mass, power, food, oxygen, water and heat budgets all close with margin, and the mass budget closes with its propellant (MAS-01, verify/REPORT.md). |
| Can the habitat be built with known technology? | In principle. Every habitat material and process is demonstrated on Earth or in orbit; the scale (two 467 m rings, 1.7 Mt of shield water) and centuries-long closure are not. |
| Can the ship be propelled with known technology? | **No.** The baseline engine (D-³He fusion, 179 TW jet power, exhaust 0.03 c) is speculative. Nothing that exists reaches Proxima in less than tens of thousands of years (PRP-01). |
| Is the fuel obtainable? | Not today. 3.75 Mt of ³He is needed; published estimates of the whole lunar regolith inventory are of order 1 Mt (Wittenberg et al. 1986), so supply means mining the atmospheres of Uranus or Saturn. A D-D engine avoids ³He but needs a longer standoff and heavier shadow shield. |
| Is 1,000 people enough? | Only with management. Effective size 524 meets the Ne ≥ 500 guideline because family sizes are equalised; with random family sizes it would be ~367. A frozen gamete/embryo bank and carrier screening are part of the design (POP-01). |
| Is the destination known to be habitable? | No. Proxima b has no measured atmosphere and orbits a flare star. The ship is designed to remain a permanent habitat if the planet is unusable (ARR-01). |

## Propulsion scenarios

The habitat is identical in every scenario; only the propulsion section and propellant change (PRP-02).

| ID | Scenario | Fuel | Cruise (c) | ve (c) | MR total | M0 (Mt) | Propellant (Mt) | 3He (Mt) | Jet power (TW) | Standoff (km) | Trip (yr) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Fusion fast | D-3He | 0.030 | 0.030 | 7.39 | 18.39 | 15.61 | 9.36 | 496.8 | 4.02 | 172 |
| S2 | Fusion baseline | D-3He | 0.020 | 0.030 | 3.79 | 8.6 | 6.25 | 3.75 | 178.7 | 2.41 | 242 |
| S3 | Fusion economy (M0 x T optimum) | D-3He | 0.015 | 0.030 | 2.72 | 5.97 | 3.74 | 2.24 | 100.3 | 1.81 | 313 |
| S4 | D-D fusion fallback (no 3He) | D-D (catalysed) | 0.010 | 0.020 | 2.72 | 5.99 | 3.75 | 0 | 33.6 | 2.24 | 465 |
| S5 | Thermonuclear pulse fallback | D-D (catalysed) | 0.005 | 0.010 | 2.72 | 5.92 | 3.71 | 0 | 8.3 | 0.37 | 889 |

## Readiness by technology

| Technology | Category | TRL | Gap |
|---|---|---|---|
| 3He extraction at Mt scale | Speculative | 1 | No industry exists |
| Antimatter propulsion | Speculative | 1 | Production ~1e-9 g/yr |
| Laser sail for Mt ship | Speculative | 1 | PW-class lasers, braking |
| Fusion propulsion (magnetic nozzle) | Speculative | 2 | No integrated test |
| Thermonuclear pulse propulsion | Physics demonstrated, prohibited | 3 | Treaties; pusher-plate ablation |
| Liquid-droplet radiators (1,500 K) | Major development | 3 | Droplet loss, collection |
| MW-class space fission + Brayton | Major development | 4 | Never flown above ~5 kWe |
| ICF fusion ignition | Physics demonstrated (NIF 2022) | 4 | Gain ~4 vs ~500 needed, 1 shot/day vs ~100 Hz |
| Bioregenerative life support (crops for whole diet) | Major development | 5 | Only 3-4 person, 1-yr tests (BIOS-3, Lunar Palace 1) |
| Magnetic bearings / rotary transformers at this scale | Development | 5 | Size and centuries of life |
| Cryopreserved gamete/embryo bank for centuries | Development | 5 | Radiation damage over centuries |
| SCWO waste processing | Development | 6 | Corrosion and salt handling |
| Controlled-environment agriculture (LED vertical farms) | Demonstrated on Earth | 8 | Closed-loop nutrients and pests |
| Rotating habitat structure, Al 2219, CFRP stays | Demonstrated | 9 | Scale (km-class) never built in space |
| Water/HDPE radiation shielding | Demonstrated | 9 | Mass and water supply from asteroids |
| Physicochemical ECLSS (ISS-type) | Demonstrated | 9 | Reliability over centuries |
| Water recovery 98 % | Demonstrated (ISS 2023) | 9 | - |

## What must be proven before commitment

Technology gates, in order (years before departure). Departure is conditional on every gate.

| When | Gate |
|---|---|
| T-80 to T-60 | Fusion: gain >100 at Hz rates; MW-class space fission flight; 100-person closed-ecosystem ground test (10 yr) |
| T-60 to T-40 | Fusion propulsion test stage; 3He extraction pilot; 1,000-person ground/lunar closed habitat |
| T-40 to T-30 | Rotating habitat prototype in orbit (1 ring sector at 1 g); droplet radiators; magnetic bearings at scale |
| T-30 to T-10 | Construction of GENESIS-1000 |
| T-10 to T0 | Sealed rehearsal in the solar system |

## Biggest uncertainties in the numbers

From the one-at-a-time sensitivity study (MAS-02); departure mass at the low and high ends of each range.

| Parameter | Range | Departure mass (Mt) | Trip (yr) |
|---|---|---|---|
| Exhaust speed | 0.022 to 0.036 c | 14.64 to 6.77 | 242 to 242 |
| Cruise speed | 0.015 to 0.025 c | 5.97 to 12.49 | 313 to 200 |
| Deep attenuation length | 110 to 170 g/cm2 | 6.73 to 10.61 | 242 to 242 |
| Habitat dose target | 3 to 10 mSv/yr | 9.60 to 7.29 | 242 to 242 |
| Free-space GCR dose | 0.7 to 1.3 Sv/yr | 7.92 to 9.11 | 242 to 242 |
| Tankage fraction | 0.025 to 0.06 - | 8.34 to 8.95 | 242 to 242 |
| Engine specific mass | 5.000e-08 to 3.000e-07 kg/W | 8.56 to 8.75 | 242 to 242 |
| Burn duration | 20 to 45 yr | 8.66 to 8.55 | 232 to 257 |
| Nozzle efficiency | 0.35 to 0.65 - | 8.62 to 8.58 | 242 to 242 |
| Shadow-shield temperature | 1,700 to 2,300 K | 8.62 to 8.59 | 242 to 242 |

Exhaust speed and cruise speed act through the exponential rocket equation; the dose model and dose target act through the shield, which is three quarters of the dry mass.
