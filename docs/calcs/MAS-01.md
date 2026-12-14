# MAS-01 — Mass budget and propulsion closure

**System:** Spacecraft architecture  
**Purpose:** Roll up every item's mass and close the loop with the propellant it needs.

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `n_items` | Fixed-mass items rolled up (each from its own sheet: shields RAD-01, rings STR-01/02, interiors HAB-01, ECLSS ECL-01, power POW-01, ...) | 29 | - | data | Item table below; each mass comes from the sheet named in its row's category. |  |
| `alpha_engine` | Engine specific mass per W of jet power | 1.000e-07 | kg/W | assumption | Daedalus stage 1 ~4e-8 kg/W; x2.5 margin for an unbuilt engine. | 5.000e-08 – 3.000e-07 |
| `shadow_areal` | Shadow-shield areal mass (C-C face, LiH, tungsten) | 600.0 | kg/m2 | design | PRP-03: neutron and gamma attenuation to the tank farm. |  |
| `rad_areal` | Liquid-droplet radiator areal mass | 2 | kg/m2 | assumption | LDR studies (Mattick and Hertzberg) 1-5 kg/m2 including generator and collector. |  |
| `k_tank` | Tankage fraction | 0.04 | - | assumption | Cryogenic tank and insulation per kg of propellant. | 0.025 – 0.06 |

## Governing equations

- **Fixed dry mass:** `M_fixed = sum(items independent of propulsion)`
- **Propulsion hardware:** `M_engine = alpha P_jet ;  M_shadow = pi r_ss^2 x 600 kg/m2 ;  M_truss from Euler buckling ;  M_rad = 2 kg/m2 x A`
- **Closure:** `iterate until M_base = M_fixed + M_propulsion-hardware converges (PRP-02 staged equations)`

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `M_fixed` | Fixed dry mass (habitat, shields, spine, power, cargo) | 2.019 | Mt |
| `M_prophw` | Propulsion hardware (engine, shadow shield, truss, radiators) | 0.0774 | Mt |
| `M_dry` | Dry mass on arrival | 2.179 | Mt |
| `Mt1` | Acceleration-phase tanks (jettisoned after burn 1) | 0.1673 | Mt |
| `Mp1` | Acceleration propellant | 4.183 | Mt |
| `Mp2` | Deceleration propellant | 2.066 | Mt |
| `M0` | Departure mass | 8.596 | Mt |
| `shield_frac` | Radiation shields as share of dry mass | 76.305 | % |
| `L_total` | Overall length | 4,867 | m |
| `D_rings` | Ring diameter over shields | 466.9 | m |

### Table: items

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
| ag_contents | Agricultural ring: people, belongings, water, food stock | Ring interiors and contents | 640 | 5,017 | - |
| ag_eclss | Agricultural ring: air, water and waste plants + batteries | Life-support plants | 640 | 2,693 | Demonstrated / development |
| spine | Central spine: pressurised transit tube, truss, power buses, pipes | Spine and core | 490 | 1,786 | Demonstrated |
| despun | Two despun hub interfaces: magnetic bearings, rotary transformers, rotary unions | Spine and core | 300 | 6,000 | Development (TRL 4-5) |
| core_hull | Core module hull (100 g/cm2 shield of stored water and consumables) | Spine and core | 480 | 41,071 | Demonstrated |
| core_pod | Core crewed workshop pod (350 g/cm2) and gene/seed/data vault (1,000 g/cm2) | Spine and core | 460 | 13,300 | Demonstrated |
| spares | Spares, raw-material feedstock and tools | Spine and core | 500 | 60,000 | - |
| food_reserve | Strategic food reserve (2 years) | Spine and core | 520 | 422 | - |
| o2_n2 | LOX reserve, LN2 make-up, chlorate candles, LiOH | Life-support plants | 540 | 3,206 | Demonstrated |
| fwd_shield | Forward erosion shield (5 cm Be + Whipple standoff) | Forward section and arrival fleet | 0 | 1,000 | Demonstrated |
| fwd_section | Forward section: command and navigation centre (shielded), comms, docking | Forward section and arrival fleet | 90 | 11,280 | Demonstrated |
| fleet | Arrival fleet: 4 orbiters, 12 entry probes, 6 heavy landers with propellant, rovers | Forward section and arrival fleet | 120 | 9,304 | Development |
| settlement | Settlement cargo: habitats, ISRU plant, surface reactors, greenhouses | Forward section and arrival fleet | 430 | 20,000 | Development |
| power | Power section: 4 x 12 MWe reactors + spare + replacement cores + fuel + radiators | Power | 830 | 3,970 | Major development (TRL 3-4) |
| acs | Attitude control: control-moment gyros, electric trim thrusters | Spine and core | 760 | 1,500 | Demonstrated |
| engine | Fusion engine (drivers, pellet factory, magnetic nozzle, thrust structure) | Propulsion hardware | 4,707 | 17,869 | Speculative (TRL 1-2) |
| shadow | Shadow shield (C-C face, LiH, tungsten) | Propulsion hardware | 2,294 | 46,759 | Development |
| truss | Standoff truss with guys and spreaders | Propulsion hardware | 3,500 | 3,271 | Demonstrated materials |
| engrad | Engine liquid-droplet radiators (1,500 K) | Propulsion hardware | 3,500 | 9,502 | Major development (TRL 3) |
| tanks2 | Deceleration-phase tanks (kept) | Tankage | 960 | 82,637 | Development |

### Table: categories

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

## Engineering interpretation

- The ship's 2.18 Mt dry mass is 76 % radiation shield. The habitat equipment that the 1,000 people actually live in is a few percent: interstellar travel is first a shielding problem, then a propulsion problem.
- At the baseline mass ratio each tonne of dry mass needs 2.94 t of propellant, so the departure mass is 8.60 Mt.
- Overall length 4.87 km is set by the engine standoff (2.41 km) and the 1304 m tank farm (helium-3 is a very low-density liquid, 70 kg/m3).

## Uncertainty and open questions

- Mass uncertainty is dominated by the radiation dose model and target (shield), and by fusion engine parameters (propellant and hardware). See MAS-02.

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
