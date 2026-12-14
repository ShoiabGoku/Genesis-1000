# RAD-01 — Galactic cosmic radiation shielding

**System:** Radiation  
**Purpose:** Size the passive shield of each ring for its dose target and quantify mass and limits.

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `H_free` | Unshielded interstellar GCR effective dose | 1 | Sv/yr | assumption | MSL/RAD; solar-min models | 0.7 – 1.3 |
| `f_fast` | Fast-attenuating fraction | 0.45 | - | assumption |  |  |
| `lam_fast` | Fast attenuation length | 25 | g/cm2 | assumption |  |  |
| `lam_deep` | Deep (cascade) attenuation length | 140.0 | g/cm2 | assumption |  | 110 – 170 |
| `internal_credit` | Internal self-shielding credit | 20 | g/cm2 | assumption |  |  |
| `dose_hab` | Residential-ring dose target | 5 | mSv/yr | requirement |  | 3 – 10 |
| `dose_ag` | Agricultural-ring dose target | 20 | mSv/yr | design |  |  |

## Governing equations

- **Dose-depth model:** `H(x) = H_0 [f e^(-x/lambda_f) + (1-f) e^(-x/lambda_d)]   (x in g/cm2 water-equivalent)`
- **Required areal density:** `solve H(x_req) = H_target ;  shield sigma = x_req - internal credit`
- **Water layer:** `t_w = (sigma - hull - HDPE - wall - MLI) / (100 g/cm2 per m)`
- **Shield mass (Pappus):** `M = rho 2 pi^2 R_c (r_o^2 - r_i^2)`

## Assumptions

- Shielding is evaluated as isotropic GCR through the full torus wall; spoke penetrations get local plugs.
- No credit is taken for HDPE's ~10 % advantage over water (conservative).
- Counter-rotating rings must carry equal angular momentum (I omega). The agricultural ring therefore gets the residential shield, 0.29 Mt more than its own 20 mSv/yr target needs; in exchange it is a full-standard refuge for the whole population.

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `M_ag_min` | Agricultural shield if sized only for its own dose target | 0.5409 | Mt |
| `M_balance` | Extra shield carried for angular-momentum balance | 0.2907 | Mt |
| `x_hab` | Total water-equivalent depth for residential target | 658.1 | g/cm2 |
| `sig_hab` | Residential shield areal density | 638.1 | g/cm2 |
| `tw_hab` | Residential water layer thickness | 6.029 | m |
| `rout_hab` | Residential ring outer radius (tube) | 18.969 | m |
| `M_hab` | Residential shield mass | 0.8315 | Mt |
| `x_ag` | Total depth for agricultural target | 658.1 | g/cm2 |
| `sig_ag` | Agricultural shield areal density | 638.1 | g/cm2 |
| `tw_ag` | Agricultural water layer thickness | 6.029 | m |
| `rout_ag` | Agricultural ring outer radius (tube) | 18.969 | m |
| `M_ag` | Agricultural shield mass | 0.8315 | Mt |
| `M_shield` | Total radiation shield mass | 1.663 | Mt |
| `water_shield` | Water held in shields (strategic reservoir) | 1.594 | Mt |
| `dM_dDose` | Shield mass saved per +1 mSv/yr relaxation (residential) | 40.049 | kt per mSv/yr |
| `worker_dose` | Typical adult annual dose (22 h residential + 2 h agricultural) | 5 | mSv/yr |
| `lifetime` | Lifetime dose over 80 years | 0.4 | Sv |
| `risk` | Excess lifetime cancer mortality (ICRP 5.5 %/Sv, LNT) | 2.2 | % |

### Table: calibration

| Case | Depth g/cm2 | Model mSv/yr | Observed / literature | Comment |
|---|---|---|---|---|
| Free space | 0 | 1,000 | ~800-1,000 (solar min, models); MSL/RAD cruise 660 near solar max | Assumption anchor |
| Thin spacecraft wall | 20 | 679 | HZETRN: 30-40 % reduction by 20 g/cm2 of H-rich material | 32 % reduction |
| Airliner, 11 km | 230 | 106.4 | ~50-70 mSv/yr at high latitude, solar min | Model ~1.5x high (conservative) |
| Sea level | 1,033 | 0.34 | ~0.3-0.4 mSv/yr cosmic component | Good agreement |

### Table: materials

| Material | Density kg/m3 | Effectiveness vs water | Areal density needed g/cm2 | Thickness m | Mass Mt (residential ring) | Notes |
|---|---|---|---|---|---|---|
| Liquid hydrogen | 70.8 | 2.2 | 290 | 40.96 | 0.805 | Best per mass, but boils off; ~14x water's volume |
| Polyethylene (HDPE) | 950 | 1.1 | 580 | 6.11 | 0.754 | Very good; structural liner; ages under radiation; flammable |
| Lithium hydride | 780 | 1.15 | 555 | 7.11 | 0.745 | Excellent; reacts with water; brittle |
| Water | 1,000 | 1 | 638 | 6.38 | 0.837 | Good; doubles as reservoir and thermal mass; self-healing; recyclable |
| CFRP / graphite | 1,600 | 0.92 | 694 | 4.33 | 0.85 | Moderate; structural |
| Aluminium | 2,700 | 0.72 | 886 | 3.28 | 1.046 | Poor at depth (fragment and neutron production) |
| Regolith / rock | 1,800 | 0.68 | 938 | 5.21 | 1.184 | Poor per mass; only sensible if mined locally |

### Table: zones

| Zone | Depth g/cm2 | Dose rate mSv/yr | Occupancy |
|---|---|---|---|
| Residential, school, medical, nursery | 658 | 5 | Continuous |
| Agricultural ring | 658 | 5 | ~2 h/day typical worker |
| Seed, gamete and data vault (core) | 1,000 | 0.43 | Unoccupied |
| Core workshops (microgravity) | 350 | 45.1 | Shift-limited: 4 h/day max |
| Spoke elevators | 250 | 92 | Minutes per day |
| EVA (suit only) | 1 | 978 | Hours per year; ~2.7 mSv per day outside |

## Engineering interpretation

- Holding the residential ring to 5 mSv/yr needs 658 g/cm2 total (638 g/cm2 of shield, i.e. 6.03 m of water behind a 0.3 m HDPE liner): 0.83 Mt for the ring.
- The agricultural ring's own 20 mSv/yr target would need only 444 g/cm2 (0.54 Mt); it carries 638 g/cm2 so the rings balance. The two shields total 1.66 Mt, the largest single item of the ship's dry mass.
- Why so thick: GCR nuclei reach tens of GeV per nucleon. Thin shields barely help, and in aluminium the fragments and neutrons they produce can even raise the dose. Only depth comparable to Earth's atmosphere (1,033 g/cm2) restores near-terrestrial levels.
- Solar particle events (near the Sun and Proxima's flares) are stopped by the first ~30-60 g/cm2, so the whole habitat is a storm shelter; no separate storm shelter is needed in the rings.
- Each 1 mSv/yr of extra allowed dose in the residential ring saves ~40 kt of shield, and therefore ~112 kt of propellant at the baseline mass ratio.
- Active magnetic shielding is not baselined: deflecting GeV protons needs ~10-20 T.m of bending power around a 470 m ring; large superconducting systems carry quench, mass and centuries-maintenance risk (TRL 2-3).

## Uncertainty and open questions

- The deep attenuation length (110-170 g/cm2) and the free-space dose (0.7-1.3 Sv/yr) together change the required shield by roughly +/-20 %; see sensitivity study.
- Biological effectiveness of chronic low-dose HZE exposure over a lifetime (and in utero) is uncertain; dose targets follow terrestrial high-background experience, not space-agency career limits.

## References

- Zeitlin C. et al. 2013, Science 340, 1080 (MSL/RAD cruise dose)
- Slaba T. et al. 2017, Life Sci. Space Res. 12 (shielding materials)
- Wilson J.W. et al. 1997, NASA TP-3682 (shielding strategies)
- NASA SP-413 (1977) Space Settlements: 4.5 t/m2 shield for 0.5 rem/yr
- ICRP Publication 103 (2007)
- Ghiassi-nejad M. et al. 2002, Health Phys. 82 (Ramsar high-background area)

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
