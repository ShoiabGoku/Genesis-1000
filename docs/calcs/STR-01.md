# STR-01 — Rotating rings: loads, sizing and safety factors

**System:** Structure  
**Purpose:** Size the pressure hull, hoop members, spokes, stays and bearings of each ring and check margins.

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `Al_Fty` | Al 2219-T87 yield | 393.0 | MPa | data | MMPDS |  |
| `Al_Ftu` | Al 2219-T87 ultimate | 476.0 | MPa | data | MMPDS |  |
| `Al_sigma_a` | Allowable sustained stress | 150.0 | MPa | design |  |  |
| `CF_sigma_a` | CFRP stay allowable | 600.0 | MPa | design |  |  |
| `a_max` | Peak axial thrust acceleration | 9.005 | mm/s2 | design | PRP-02 |  |

## Governing equations

- **Pressure hull (thin-wall torus ~ cylinder for R/r ~ 18):** `t = p r / sigma_a`
- **Hoop tension in a spinning ring:** `T = m' v^2,  v = omega R_c  (m' = mass per metre of circumference)`
- **Belt area with self-weight:** `A_b = (m'_0 v^2 - sigma_a (A_hull + A_wall)) / (sigma_a - rho v^2)`
- **Spoke root tension (self + elevator):** `T = sum (m_i omega^2 r_i)`
- **Stay tension under thrust:** `T_s = M_ring a / (n_stays sin theta),  theta = atan(hub half-length / spoke length)`
- **Magnetic bearing pole area:** `A = SF F / (B^2 / 2 mu_0)`
- **Ring kinetic energy:** `E = 1/2 I omega^2 ~ 1/2 M v^2`

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `M_hab` | Rotating mass, residential ring | 0.9197 | Mt |
| `T_hab` | Hoop tension, residential ring | 1.367 | GN |
| `Ab_hab` | Hoop-belt cross-section, residential ring | 7.416 | m2 |
| `mbelt_hab` | Hoop-belt mass, residential ring | 28.385 | kt |
| `M_ag` | Rotating mass, agricultural ring | 0.9269 | Mt |
| `T_ag` | Hoop tension, agricultural ring | 1.378 | GN |
| `Ab_ag` | Hoop-belt cross-section, agricultural ring | 7.488 | m2 |
| `mbelt_ag` | Hoop-belt mass, agricultural ring | 28.659 | kt |
| `t_p` | Hull thickness from pressure alone | 8.106 | mm |
| `t_skin` | Hull skin thickness used | 10.106 | mm |
| `sigma_hull` | Hull hoop stress at 101.3 kPa | 120.3 | MPa |
| `SF_hull` | Hull safety factor on ultimate | 3.956 | - |
| `v_rim_c` | Tube-centre speed | 44.881 | m/s |
| `self_hoop` | Self-weight hoop stress of a bare Al ring (rho v^2) | 5.721 | MPa |
| `L_spoke` | Spoke length (hub to shield) | 179.5 | m |
| `spoke_T` | Spoke root tension (self-weight in spin) | 1.996 | MN |
| `spoke_sigma` | Spoke wall stress at root | 14.121 | MPa |
| `F_axial_ring` | Axial thrust load per ring | 8.282 | MN |
| `stay_T` | Stay tension (6 effective stays) | 8.375 | MN |
| `stay_A` | CFRP stay cross-section | 139.6 | cm2 |
| `p_mag` | Magnetic bearing pressure at 1.2 T | 0.573 | MPa |
| `A_brg` | Axial bearing pole area (SF 2) | 28.909 | m2 |
| `F_imb` | Radial bearing load if 70 t (all occupants) gather on one side | 0.6574 | MN |
| `E_ring` | Kinetic energy of one ring | 257.3 | MWh |
| `E_2pct` | Energy recoverable by a 2 % gravity reduction (one ring) | 5.146 | MWh |
| `t_spin` | Spin-up time with 10 MW ring drives | 1.072 | d |
| `dL` | Residual angular momentum (mass mismatch, before trim) | 6.925e+10 | N m s |
| `dM` | Ring mass mismatch (trimmed with ring water ballast) | 7.193 | kt |
| `dL_th` | Differential expansion hull vs outer wall over circumference | 0.527 | m |
| `joint` | Expansion per shield-tank joint (48 compartments) | 10.978 | mm |

### Table: safety

| Member | Margin achieved | Required | Notes |
|---|---|---|---|
| Pressure hull | 4.0 on ultimate | >= 3.0 (centuries, crewed) | Burst-before-leak; 12 sector bulkheads |
| Hoop belts | 3.2 on ultimate | >= 3.0 | Steady load; 3 redundant belt sets |
| Spokes | 34 on ultimate | >= 3.0 | Lightly loaded; act as tension ties |
| CFRP stays | 3.3 on ultimate | >= 3.0 | Stress-rupture resistant fibre |
| Magnetic bearings | 2.0 on force | >= 2.0 | Rolling-element backup engaged during burns |
| Standoff truss (buckling) | 3.0 on Euler load | >= 3.0 | Guyed with spreaders every 500 m |

### Table: concentrations

| Location | Cause | Mitigation |
|---|---|---|
| Spoke-to-hull junctions (6 per ring) | Pressure + spoke tension + shield penetration | Thickened insert ring, local water plug, crack-arrest straps |
| Hub bearing races | Thrust-phase axial load, imbalance | Magnetic bearings, segmented replaceable pads |
| Shield compartment corners | Hydrostatic 1 g head of ~6 m water (~60 kPa) | Radiused corners, baffles every 3 m |
| Sector bulkhead doors | Full 101 kPa differential if a sector is lost | Domed bulkheads, double doors |
| Standoff truss nodes and stays | Engine thrust (tens of MN) | Redundant load paths, inspection robots |
| Tank skirts in the tank farm | Thrust inertia of propellant | Distributed skirts, compliant mounts |

### Table: loadpath

| Load | Path |
|---|---|
| Thrust | Engine -> thrust structure -> guyed standoff truss -> shadow shield frame -> tank-farm keel -> power section -> spine -> hub magnetic thrust bearings -> CFRP stays -> rings |
| Spin (centrifugal) | Ring contents -> decks -> pressure hull + water tanks -> hoop belts (self-balanced; no load into the spine) |
| Pressure | 101.3 kPa carried as membrane stress in hull, spokes and hub; isolated per sector |
| Imbalance | Occupant/water movement -> ring -> radial magnetic bearings -> spine; actively trimmed by pumping ballast water between compartments |

## Engineering interpretation

- Each ring spins 0.92 Mt; the 45 m/s tube-centre speed makes the shield's centrifugal load a 1.37 GN hoop tension, carried by 7.4 m2 of Al belts (28 kt, ~3 % of ring mass).
- A co-rotating integral shield is chosen over a static shield (Stanford Torus style): at this low rim speed the belts cost only a few % of ring mass, while a static shield needs a gap-control system, a spoke slot through the shield and separate supports.
- Spokes carry little load (2.0 MN root tension); the ring is self-supporting in hoop tension. Spokes and their CFRP stays matter mainly during thrust (8.3 MN axial per ring).
- Each ring stores 257 MWh of rotational energy. Slowing both counter-rotating rings by 2 % in gravity (via the ring drives in generator mode) releases 5.1 MWh each with zero net torque on the spine: roughly an hour of the critical load, a fuel-free bridge while reactors or batteries are switched, not a power source.
- Fatigue is benign: spin loads are steady in the rotating frame; the cyclic loads are two thrust phases, rare sector pressure tests, and small occupant-motion imbalances. Creep and stress-corrosion of Al 2219 at 10-25 C are negligible at 150 MPa. Inspection by crawler robots and ultrasonic arrays.

## Uncertainty and open questions

- Shield water sloshing during thrust onset and active ballast control dynamics need simulation; the very low acceleration (milli-g) keeps loads small.

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
