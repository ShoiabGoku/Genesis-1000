# DST-01 — Destination: Proxima Centauri b

**System:** Destination  
**Purpose:** Establish the target's measured properties, derived habitability indicators and their uncertainty.

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `dist_ly` | Distance to Proxima Centauri | 4.247 | ly | data | Gaia DR3 parallax 768.07 +/- 0.05 mas |  |
| `L_star` | Proxima luminosity | 0.0015 | L_sun | data | Boyajian et al. 2012 (+/-0.00006) |  |
| `M_star` | Proxima mass | 0.1221 | M_sun | data | Mann et al. 2015; Kervella et al. 2017 |  |
| `Teff` | Proxima effective temperature | 2,980 | K | data | Ribas et al. 2017 (+/-80 K) |  |
| `R_star` | Proxima radius | 0.141 | R_sun | data | Ribas et al. 2017 (+/-0.007) |  |
| `P_b` | Proxima b orbital period | 11.187 | d | data | Anglada-Escude et al. 2016; Faria et al. 2022 |  |
| `a_b` | Proxima b semi-major axis | 0.0486 | AU | data | Faria et al. 2022 (ESPRESSO) |  |
| `msini_b` | Proxima b minimum mass m sin i | 1.07 | M_earth | data | Faria et al. 2022 (+/-0.06) |  |
| `e_b` | Proxima b eccentricity | 0.02 | - | data | Faria et al. 2022: consistent with 0 (95 % < 0.35 in 2016 data) |  |
| `A_lo` | Bond albedo, low case | 0.1 | - | assumption |  |  |
| `A_hi` | Bond albedo, high case | 0.4 | - | assumption |  |  |

## Governing equations

- **Distance:** `D = d_ly x 9.4607e15 m`
- **Instellation:** `S/S_earth = (L/L_sun) / (a/AU)^2`
- **Equilibrium temperature:** `T_eq = [S (1-A) / (f sigma)]^(1/4), f = 4 (full redistribution) or 2 (dayside only)`
- **Kepler check:** `a^3 = G (M* + m) P^2 / 4 pi^2`
- **True mass for isotropic inclination:** `P(m > m0) = sqrt(1 - (m sin i / m0)^2)  ->  median m = m sin i / sin 60 deg`
- **Rocky mass-radius (Zeng et al. 2016):** `R/R_earth ~ (M/M_earth)^0.27 for Earth-like composition`

## Assumptions

- Proxima b does not transit (Jenkins et al. 2019), so its radius, density and atmosphere are not measured.
- The planet is expected to be tidally locked or in a 3:2 spin-orbit resonance (Ribas et al. 2016).

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `D_m` | Distance | 4.017e+16 | m |
| `light_time` | One-way light time Earth-Proxima | 4.247 | yr |
| `S_b` | Instellation at Proxima b | 0.6573 | S_earth |
| `Teq_03_full` | T_eq (A=0.3, full redistribution) | 229.2 | K |
| `Teq_03_day` | T_eq (A=0.3, dayside only, tidally locked) | 272.6 | K |
| `Teq_min` | T_eq range low (A=0.4, full) | 220.6 | K |
| `Teq_max` | T_eq range high (A=0.1, dayside) | 290.3 | K |
| `a_kepler` | Kepler-check semi-major axis from P and M* | 0.0486 | AU |
| `m_median` | Median true mass (isotropic inclination) | 1.236 | M_earth |
| `m_90` | 90th-percentile true mass | 2.455 | M_earth |
| `R_rocky` | Radius if Earth-like rocky (median mass) | 1.059 | R_earth |
| `g_surface` | Surface gravity if Earth-like rocky | 1.102 | g |
| `L_SB_check` | Luminosity from R and Teff (Stefan-Boltzmann check) | 0.0014 | L_sun |

### Table: system

_Proxima / Alpha Centauri system (2026 knowledge)_

| Body | Type | Key parameters | Status |
|---|---|---|---|
| Proxima Centauri | M5.5 V red dwarf, flare star | 0.1221 M_sun, 0.141 R_sun, 0.00155 L_sun, ~4.85 Gyr | Measured |
| Proxima b | Rocky? (m sin i = 1.07 M_earth) | P 11.19 d, a 0.0486 AU, S 0.66 S_earth | Measured (RV) |
| Proxima d | Sub-Earth | m sin i 0.26 M_earth, P 5.12 d | Measured (RV, Faria 2022) |
| Proxima c | Candidate super-Earth / mini-Neptune | ~7 M_earth, P ~1,900 d | Disputed (Damasso 2020) |
| Alpha Cen A/B | G2 V + K1 V binary | ~13,000 AU (0.21 ly) from Proxima | Measured |

### Table: unknowns

| Property | Current knowledge | How it gets resolved | Mission impact |
|---|---|---|---|
| Atmosphere | Unknown; may be stripped | JWST cannot use transits; ELT/ANDES reflected-light spectroscopy (2030s) | High |
| Surface temperature | 221-290 K equilibrium, real value needs atmosphere | Thermal phase curve (JWST MIRI attempted) | High |
| Water inventory | Could have lost an Earth ocean in pre-main-sequence phase (Ribas 2016) | Spectroscopy, ship's own approach survey | High |
| Magnetic field | Unknown | Radio emission searches; in-situ magnetometer | High |
| Radius / composition | ~1.06 R_earth if rocky | Astrometry (Gaia DR4/5) gives true mass | Medium |
| Flare environment | Frequent flares; superflare 2016 | Continuous monitoring (TESS, ground) | Medium (measured) |

## Engineering interpretation

- Proxima b receives 0.66x Earth's instellation, inside the conservative habitable zone; with Bond albedo 0.1-0.4 its equilibrium temperature spans 221-290 K. Surface temperature depends on an atmosphere that may not exist.
- Habitability is unconfirmed. The red dwarf delivers ~30x Earth's EUV and ~250x its X-ray flux (Ribas et al. 2016) and frequent flares, including a 2016 superflare (Howard et al. 2018). Models show an Earth-like atmosphere could be stripped within 10-100 Myr unless replenished (Garcia-Sage et al. 2017; Airapetian et al. 2017).
- The mission is therefore designed so that the ship itself remains a viable permanent habitat if the planet is unsuitable (the 'no-go' branch of the arrival strategy).

## Uncertainty and open questions

- True mass: m sin i is measured, i is not. If the inclination is low the planet could be a super-Earth or mini-Neptune; the 90th-percentile mass for random inclination is 2.45 M_earth.
- Equilibrium temperature uncertainty is dominated by albedo and heat redistribution, not by stellar data.
- Stellar wind pressure at Proxima b is estimated at 10^3-10^4 times the solar wind at Earth (Garraffo et al. 2016); magnetospheric protection depends on an unmeasured planetary field.

## References

- Anglada-Escude G. et al. 2016, Nature 536, 437
- Faria J.P. et al. 2022, A&A 658, A115
- Ribas I. et al. 2016, A&A 596, A111
- Howard W.S. et al. 2018, ApJL 860, L30
- Garraffo C. et al. 2016, ApJL 833, L4
- Garcia-Sage K. et al. 2017, ApJL 844, L13
- Jenkins J.S. et al. 2019, MNRAS 487, 268
- Zeng L. et al. 2016, ApJ 819, 127

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
