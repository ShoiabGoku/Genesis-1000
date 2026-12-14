# MAS-02 — Sensitivity of mass and trip time

**System:** Spacecraft architecture  
**Purpose:** Show which assumptions move departure mass and trip time most (one parameter at a time, low and high values).

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `ve` | Exhaust speed | 0.03 | c | assumption | Effective exhaust speed of pulsed D-3He fusion: c*sqrt(2*eta*f_ch*eps*f_burn) = 0.030c for eta 0.5, f_burn 0.25 (Daedalus first stage assumed 0.035c). | 0.022 – 0.036 |
| `v_cruise` | Cruise speed | 0.02 | c | design | Baseline cruise speed (selection rationale in the propulsion sheet). | 0.015 – 0.025 |
| `lam_deep` | Deep attenuation length | 140.0 | g/cm2 | assumption | Attenuation length of the hadronic-cascade component; reproduces sea-level cosmic dose (~0.3 mSv/yr at 1,033 g/cm2). | 110.0 – 170.0 |
| `dose_hab` | Habitat dose target | 5 | mSv/yr | requirement | GCR target in residential, school and medical spaces (~2x world average background; inside the range of high-background regions such as Kerala). | 3 – 10 |
| `H_free` | Free-space GCR dose | 1 | Sv/yr | assumption | Unshielded GCR effective dose outside the heliosphere (MSL/RAD cruise 0.66 Sv/yr near solar max; solar-minimum free space ~0.8-1.0). | 0.7 – 1.3 |
| `k_tank` | Tankage fraction | 0.04 | - | assumption | Cryogenic tank + insulation mass per kg of propellant. | 0.025 – 0.06 |
| `alpha_engine` | Engine specific mass | 1.000e-07 | kg/W | assumption | Engine specific mass per W of jet power (Daedalus stage-1 ~4e-8 kg/W). | 5.000e-08 – 3.000e-07 |
| `t_burn` | Burn duration | 30 | yr | design | Duration of each burn (acceleration and deceleration). | 20 – 45 |
| `eta_jet` | Nozzle efficiency | 0.5 | - | assumption | Fraction of charged-particle fusion power turned into directed jet power by the magnetic nozzle. | 0.35 – 0.65 |
| `T_shadow` | Shadow-shield temperature | 2,000 | K | design | Operating temperature of the carbon-carbon face of the aft shadow shield. | 1,700 – 2,300 |
| `f_waste_rad` | Waste-radiation fraction | 0.15 | - | assumption | Fraction of fusion power radiated isotropically as neutrons + X-rays (2-4 % n, 10-12 % bremsstrahlung). | 0.08 – 0.25 |
| `yield_factor` | Crop yield factor | 1 | - | assumption | Multiplier on NASA BPC-derived design yields (0.7 = yields 30 % below plan). | 0.7 – 1.2 |
| `led_eff` | LED efficacy | 3 | umol/J | assumption | System PPF efficacy incl. drivers (2025 horticultural LEDs 2.8-4.0 umol/J; DLC Hort. QPL). | 2.4 – 3.8 |
| `food_loss` | Food loss fraction | 0.1 | - | assumption | Harvest-to-plate losses (processing, spoilage, plate waste). | 0.05 – 0.2 |
| `eta_brayton` | Brayton efficiency | 0.28 | - | assumption | Closed He-Xe Brayton conversion efficiency at ~1,150 K turbine inlet (NASA Prometheus studies 0.2-0.3). | 0.22 – 0.33 |
| `le_birth` | Life expectancy | 82 | yr | assumption | Life expectancy at birth, high-income health care (WHO 2021 range 80-85). | 75 – 88 |
| `dist_ly` | Distance to Proxima Centauri | 4.247 | ly | data | Gaia DR3 parallax 768.07 mas (Gaia Collaboration 2023). | 4.246 – 4.247 |
| `Vk` | Family-size variance | 0.8 | - | design | Variance of lifetime family size under voluntary family-size guidance (Poisson would be ~2). | 0.4 – 2 |
| `wrs_recovery` | Water recovery | 0.98 | - | data | ISS ECLSS reached 98 % water recovery in 2023 (with Brine Processor). | 0.93 – 0.995 |
| `eps_mli` | MLI effective emittance | 0.015 | - | assumption | Effective emittance of MLI on non-radiating shield surface. | 0.008 – 0.04 |

## Governing equations

- **Method:** `rebuild the whole model with each parameter at its low and high value; all others at baseline`

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `M0_base` | Baseline departure mass | 8.596 | Mt |
| `Md_base` | Baseline dry mass | 2.179 | Mt |
| `T_base` | Baseline trip time | 242.3 | yr |

### Table: tornado

| Parameter | Unit | Low | Baseline | High | M0 at low (Mt) | M0 at high (Mt) | Dry at low (Mt) | Dry at high (Mt) | Trip at low (yr) | Trip at high (yr) |
|---|---|---|---|---|---|---|---|---|---|---|
| Exhaust speed | c | 0.022 | 0.03 | 0.036 | 14.64 | 6.77 | 2.23 | 2.16 | 242 | 242 |
| Cruise speed | c | 0.015 | 0.02 | 0.025 | 5.97 | 12.49 | 2.14 | 2.24 | 313 | 200 |
| Deep attenuation length | g/cm2 | 110.0 | 140.0 | 170.0 | 6.73 | 10.61 | 1.71 | 2.69 | 242 | 242 |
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
| Brayton efficiency | - | 0.22 | 0.28 | 0.33 | 8.60 | 8.60 | 2.18 | 2.18 | 242 | 242 |
| Life expectancy | yr | 75 | 82 | 88 | 8.60 | 8.60 | 2.18 | 2.18 | 242 | 242 |
| Distance to Proxima Centauri | ly | 4.246 | 4.247 | 4.247 | 8.60 | 8.60 | 2.18 | 2.18 | 242 | 242 |
| Family-size variance | - | 0.4 | 0.8 | 2 | 8.60 | 8.60 | 2.18 | 2.18 | 242 | 242 |
| Water recovery | - | 0.93 | 0.98 | 0.995 | 8.60 | 8.60 | 2.18 | 2.18 | 242 | 242 |
| MLI effective emittance | - | 0.008 | 0.015 | 0.04 | 8.60 | 8.60 | 2.18 | 2.18 | 242 | 242 |

## Engineering interpretation

- Largest drivers of departure mass: Exhaust speed (14.6-6.8 Mt); Cruise speed (6.0-12.5 Mt); Deep attenuation length (6.7-10.6 Mt); Habitat dose target (9.6-7.3 Mt).
- Exhaust speed and cruise speed act through the exponential rocket equation; the dose model and dose target act through the shield, which is most of the dry mass.

## Uncertainty and open questions

- One-at-a-time ranges understate combined uncertainty; a joint Monte Carlo is a Phase-9 task.

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
