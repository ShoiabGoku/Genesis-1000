"""Baseline parameter set for GENESIS-1000.

Each entry: value, unit, kind, source/justification, and (lo, hi) for the uncertain ones.
kind = data | requirement | design | assumption
Only entries with lo/hi take part in the sensitivity study (run_all.py).
Change a value here, rerun `python calc/run_all.py`, and every sheet, drawing, the 3D model
and the website update together.
"""

P_META = {}


def p(key, v, unit, kind, src, lo=None, hi=None, label=None):
    P_META[key] = dict(v=v, unit=unit, kind=kind, src=src, lo=lo, hi=hi, label=label or key)


# ---------------------------------------------------------------- mission requirements
p("pop_nominal", 1000, "persons", "requirement", "Mission requirement: ~1,000 people.")
p("pop_capacity", 1200, "persons", "design", "+20 % surge capacity for demographic swings and refuge use.")
p("mission_reserve_yr", 500, "yr", "design",
  "Closed-loop life support designed for indefinite operation; spares and fission fuel sized for 500 yr so slower propulsion scenarios remain survivable.")

# ---------------------------------------------------------------- destination
p("dist_ly", 4.2465, "ly", "data", "Gaia DR3 parallax 768.07 mas (Gaia Collaboration 2023).", 4.2462, 4.2468, "Distance to Proxima Centauri")

# ---------------------------------------------------------------- artificial gravity
p("g_deck1", 1.00, "g", "requirement", "1 g is the only gravity level with evidence for normal pregnancy, child development and lifelong bone/muscle health.")
p("rpm_max", 2.0, "rpm", "design", "Hall (2006) comfort chart: <=2 rpm needs no vestibular adaptation for an untrained, all-ages population.")
p("head_h", 1.8, "m", "assumption", "Adult head height above the floor.")
p("walk_v", 1.4, "m/s", "assumption", "Normal walking speed.")
p("climb_v", 0.5, "m/s", "assumption", "Ladder / stair radial speed.")

# ---------------------------------------------------------------- habitat geometry
p("r_hull", 12.0, "m", "design", "Pressure-hull inner radius of each torus tube (same tooling for both rings).")
p("deck_pitch", 4.5, "m", "design", "Floor-to-floor: 3.3 m clear height + 1.2 m structure and services plenum.")
p("n_decks", 5, "-", "design", "Five decks fit a 24 m tube with >=2.2 m headroom (deck 5: 10.9 m wide, 0.92 g). The first iteration used 4 decks and left the agricultural ring 104 % full.")
p("bilge", 2.5, "m", "design", "Depth below deck 1: keel structure, ballast/trim water, utility trunks.")
p("headroom", 2.2, "m", "design", "Minimum standing headroom used to define usable deck width.")
p("net_factor", 0.86, "-", "assumption", "Net usable / gross deck area (walls, shafts, stairs, bulkheads).")
p("n_sectors", 12, "-", "design", "Pressure-tight 30 deg sectors per ring with bulkhead doors.")
p("n_spokes", 6, "-", "design", "Six pressurised spokes per ring (one per two sectors).")
p("spoke_d", 5.0, "m", "design", "Spoke tube diameter: two elevator cars + stair + utility trunks.")
p("hub_r", 16.0, "m", "design", "Rotating hub radius.")
p("hub_len", 60.0, "m", "design", "Rotating hub length (bearing span and transfer locks).")

# ---------------------------------------------------------------- population
p("le_birth", 82.0, "yr", "assumption", "Life expectancy at birth, high-income health care (WHO 2021 range 80-85).", 75.0, 88.0, "Life expectancy")
p("gen_interval", 30.0, "yr", "assumption", "Mean maternal age at birth (Fenner 2005: human generation interval 26-33 yr).")
p("Vk", 0.8, "-", "design", "Variance of lifetime family size under voluntary family-size guidance (Poisson would be ~2).", 0.4, 2.0, "Family-size variance")
p("donor_bank", 10000, "donors", "design", "Cryopreserved gamete/embryo bank donors used to refresh genetic diversity.")

# ---------------------------------------------------------------- nutrition / agriculture
p("food_loss", 0.10, "-", "assumption", "Harvest-to-plate losses (processing, spoilage, plate waste).", 0.05, 0.20, "Food loss fraction")
p("ag_margin", 0.30, "-", "design", "Growing-area margin for crop failure, pests, turnaround and research plots.")
p("led_eff", 3.0, "umol/J", "assumption", "System PPF efficacy incl. drivers (2025 horticultural LEDs 2.8-4.0 umol/J; DLC Hort. QPL).", 2.4, 3.8, "LED efficacy")
p("yield_factor", 1.0, "-", "assumption", "Multiplier on NASA BPC-derived design yields (0.7 = yields 30 % below plan).", 0.7, 1.2, "Crop yield factor")
p("rack_fraction", 0.62, "-", "design", "Rack footprint / deck area (aisles for people and robotic carts).")
p("sol_vol", 25.0, "L/m2", "assumption", "Nutrient-solution inventory per m2 of growing area (NFT/deep-water mix).")

# ---------------------------------------------------------------- life support
p("o2_adult", 0.816, "kg/d", "data", "NASA BVAD 2018 nominal crew member O2 consumption.")
p("co2_adult", 1.04, "kg/d", "data", "NASA BVAD 2018 nominal CO2 production.")
p("met_heat", 137.0, "W", "data", "BVAD 2018: 11.8 MJ/day metabolic heat per crew member.")
p("kcal_per_LO2", 4.825, "kcal/L", "data", "Caloric equivalent of O2 for RQ ~0.87 (Weir 1949).")
p("RQ", 0.87, "-", "assumption", "Respiratory quotient for a plant-rich mixed diet.")
p("p_cabin", 101.325, "kPa", "design", "Sea-level pressure, 21 % O2: no fire-risk penalty, known baseline for pregnancy, children and crops.")
p("co2_limit_ppm", 1000, "ppm", "design", "Habitat CO2 target (ISS ops limit ~2.6 mmHg ~3,400 ppm; cognition effects reported above ~1,000 ppm).")
p("o2_reserve_days", 90, "d", "design", "Stored O2 (LOX) for the whole population with zero production.")
p("candle_days", 30, "d", "design", "Chlorate-candle O2 + LiOH CO2 absorbent stored in refuges, no power needed.")

p("water_domestic", 60.0, "L/person/d", "design", "Earth-comfort domestic use (EU households ~120 L; ISS ~11 L).")
p("wrs_recovery", 0.98, "-", "data", "ISS ECLSS reached 98 % water recovery in 2023 (with Brine Processor).", 0.93, 0.995, "Water recovery")
p("condensate_recovery", 0.995, "-", "assumption", "Recovery of crop transpiration as condensate.")
p("potable_reserve_d", 30, "d", "design", "Potable reserve tanks (separate from shield water).")

# ---------------------------------------------------------------- radiation
p("H_free", 1.00, "Sv/yr", "assumption",
  "Unshielded GCR effective dose outside the heliosphere (MSL/RAD cruise 0.66 Sv/yr near solar max; solar-minimum free space ~0.8-1.0).",
  0.70, 1.30, "Free-space GCR dose")
p("f_fast", 0.45, "-", "assumption", "Fraction of dose removed in the first tens of g/cm2 (HZE fragmentation, low-energy primaries).")
p("lam_fast", 25.0, "g/cm2", "assumption", "Attenuation length of the fast component.")
p("lam_deep", 140.0, "g/cm2", "assumption",
  "Attenuation length of the hadronic-cascade component; reproduces sea-level cosmic dose (~0.3 mSv/yr at 1,033 g/cm2).",
  110.0, 170.0, "Deep attenuation length")
p("internal_credit", 20.0, "g/cm2", "assumption", "Average self-shielding from hull, decks, equipment and people.")
p("dose_hab", 5.0, "mSv/yr", "requirement",
  "GCR target in residential, school and medical spaces (~2x world average background; inside the range of high-background regions such as Kerala).",
  3.0, 10.0, "Habitat dose target")
p("dose_ag", 20.0, "mSv/yr", "design", "Agricultural ring (part-time occupancy; equals the ICRP occupational 5-yr average limit).")
p("balance_rings", True, "-", "design", "Equal-mass counter-rotating rings (net angular momentum ~0).")
p("hdpe_t", 0.30, "m", "design", "Inner HDPE liner thickness (hydrogen-rich, also spall liner).")

# ---------------------------------------------------------------- structure / materials
p("Al_Fty", 393e6, "Pa", "data", "Al 2219-T87 yield strength (MMPDS).")
p("Al_Ftu", 476e6, "Pa", "data", "Al 2219-T87 ultimate strength (MMPDS).")
p("Al_rho", 2840.0, "kg/m3", "data", "Al 2219 density.")
p("Al_E", 73.1e9, "Pa", "data", "Al 2219 Young's modulus.")
p("Al_sigma_a", 150e6, "Pa", "design", "Allowable sustained stress for centuries of service: ~Ftu/3.2, Fty/2.6.")
p("CF_sigma_a", 600e6, "Pa", "design", "Allowable stress for CFRP stays (30 % of 2 GPa UTS; carbon fibre has excellent stress-rupture life).")
p("CF_rho", 1600.0, "kg/m3", "data", "CFRP density.")
p("deck_areal", 300.0, "kg/m2", "assumption", "Decks + interior fit-out + furniture + equipment per m2 of gross deck (light-steel buildings 300-600).")
p("ag_areal", 340.0, "kg/m2", "assumption", "Ag deck: racks, LED arrays, solution, substrate, plants per m2 of gross deck.")

# ---------------------------------------------------------------- thermal
p("T_hab", 295.0, "K", "design", "Habitat air temperature (22 C).")
p("T_shield", 283.0, "K", "design", "Shield-water mean temperature (10 C): heat sink and radiator.")
p("eps_rad", 0.90, "-", "data", "IR emittance of radiator coatings (e.g. Z-93 type white paint).")
p("eps_mli", 0.015, "-", "assumption", "Effective emittance of MLI on non-radiating shield surface.", 0.008, 0.04, "MLI effective emittance")
p("T_reactor_rad", 480.0, "K", "design", "Mean temperature of Brayton heat-rejection radiators.")
p("eta_brayton", 0.28, "-", "assumption", "Closed He-Xe Brayton conversion efficiency at ~1,150 K turbine inlet (NASA Prometheus studies 0.2-0.3).", 0.22, 0.33, "Brayton efficiency")

# ---------------------------------------------------------------- power
p("reactor_unit_MWe", 12.0, "MWe", "design", "Electrical output per fission power unit.")
p("battery_h", 8.0, "h", "design", "Battery ride-through for critical loads in each ring.")
p("lfp_Whkg", 160.0, "Wh/kg", "data", "LFP cell-level specific energy (2025 commercial).")

# ---------------------------------------------------------------- propulsion (baseline: D-3He ICF)
p("v_cruise", 0.020, "c", "design", "Baseline cruise speed (selection rationale in the propulsion sheet).", 0.015, 0.025, "Cruise speed")
p("t_burn", 30.0, "yr", "design", "Duration of each burn (acceleration and deceleration).", 20.0, 45.0, "Burn duration")
p("ve", 0.030, "c", "assumption",
  "Effective exhaust speed of pulsed D-3He fusion: c*sqrt(2*eta*f_ch*eps*f_burn) = 0.030c for eta 0.5, f_burn 0.25 (Daedalus first stage assumed 0.035c).",
  0.022, 0.036, "Exhaust speed")
p("eta_jet", 0.50, "-", "assumption", "Fraction of charged-particle fusion power turned into directed jet power by the magnetic nozzle.", 0.35, 0.65, "Nozzle efficiency")
p("f_charged", 0.95, "-", "assumption", "Fraction of D-3He fusion power in charged particles (D-D side reactions give the rest as neutrons).")
p("f_waste_rad", 0.15, "-", "assumption", "Fraction of fusion power radiated isotropically as neutrons + X-rays (2-4 % n, 10-12 % bremsstrahlung).", 0.08, 0.25, "Waste-radiation fraction")
p("T_shadow", 2000.0, "K", "design", "Operating temperature of the carbon-carbon face of the aft shadow shield.", 1700.0, 2300.0, "Shadow-shield temperature")
p("k_tank", 0.04, "-", "assumption", "Cryogenic tank + insulation mass per kg of propellant.", 0.025, 0.06, "Tankage fraction")
p("alpha_engine", 1.0e-7, "kg/W", "assumption", "Engine specific mass per W of jet power (Daedalus stage-1 ~4e-8 kg/W).", 5e-8, 3e-7, "Engine specific mass")
p("rho_D2", 195.0, "kg/m3", "data", "Solid deuterium density at ~15 K.")
p("rho_He3", 70.0, "kg/m3", "data", "Liquid helium-3, sub-cooled to ~2 K.")
p("D_He3_ratio", 1.0, "-", "design", "D : 3He atom ratio in the fuel pellets.")
p("ice_shield_frac", 0.0, "-", "design", "Placeholder: no propellant used as radiation shield in the baseline.")
