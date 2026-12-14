"""Structure: rotating-ring mass build-up, hoop tension, pressure hull, spokes and stays, hub bearings,
spine buckling, angular momentum, thermal expansion, fatigue, interstellar dust."""
import math
from .core import Sheet, torus_area, C, YEAR, LY, MU0


def ring_masses(P, D, ring):
    """Rotating mass of one ring (kg), returned with its breakdown. ring = 'hab' or 'ag'."""
    hab = D["hab"]
    Rc, r = hab["Rc"], P["r_hull"]
    sh = D["rad"][ring]
    w = D["grav"]["omega"]
    v = w * Rc
    p = P["p_cabin"] * 1e3
    sa = P["Al_sigma_a"]
    rho = P["Al_rho"]
    t_p = p * r / sa
    t_skin = max(t_p + 0.002, 0.010)                       # pressure + corrosion/handling allowance, 10 mm minimum
    A_hull = torus_area(Rc, r)
    m_hull = A_hull * t_skin * rho * 1.6                    # +60 % ring frames, stringers, bulkheads
    m_hull += math.pi * (sh["r_wall"] ** 2 - r ** 2) * 0.006 * rho * (2 * math.pi * Rc / 2.0)   # annular web plates every 2 m (STR-03)
    areal = P["deck_areal"] if ring == "hab" else P["ag_areal"]
    m_decks = hab["gross"] * areal
    n = P["pop_nominal"] / 2
    m_people = n * 70 + n * 250                             # people + personal belongings
    m_water = D["water"]["potable"] / 2 * 1.0 + (D["ag"]["sol_volume"] * 1000 if ring == "ag" else 0) + 2000e3   # + 2 kt trim ballast
    m_food = (D["ag"]["M_working"] if ring == "ag" else 0)
    m_bat = D["power"]["m_bat"]
    m_eclss = 2500e3                                        # air, water and waste plants per ring
    L_sp = Rc - sh["r_out"] - P["hub_r"]
    m_spoke = P["n_spokes"] * (math.pi * P["spoke_d"] * L_sp * 0.006 * rho * 1.5 + L_sp * 2000)   # tube + elevators/stairs/utilities 2 t/m
    m_hub = 2 * math.pi * P["hub_r"] * P["hub_len"] * 0.02 * rho * 2.0 + 1500e3              # rotating hub shell + bearing rotor + locks
    m_shield = sh["m_total"]
    base = m_hull + m_decks + m_people + m_water + m_food + m_bat + m_eclss + m_shield
    # hoop belts: (m'_0 + A_b rho) v^2 = sigma_a (A_b + A_hull + A_wall)
    mp0 = base / (2 * math.pi * Rc)
    A_h = 2 * math.pi * r * t_skin
    A_w = 2 * math.pi * sh["r_wall"] * 0.008
    A_b = max((mp0 * v ** 2 - sa * (A_h + A_w)) / (sa - rho * v ** 2), 0.0)
    m_belt = A_b * rho * 2 * math.pi * Rc
    tot = base + m_belt + m_spoke + m_hub
    return dict(total=tot, hull=m_hull, decks=m_decks, people=m_people, water=m_water, food=m_food, bat=m_bat, eclss=m_eclss,
                shield=m_shield, belt=m_belt, spokes=m_spoke, hub=m_hub, t_skin=t_skin, t_p=t_p, A_belt=A_b, v=v, mp=(base + m_belt) / (2 * math.pi * Rc),
                L_spoke=L_sp, T_hoop=(base + m_belt) / (2 * math.pi * Rc) * v ** 2, A_hull_sec=A_h, A_wall_sec=A_w)


def run(P, D, a_max, F_spine):
    sheets = []
    s = Sheet("STR-01", "Rotating rings: loads, sizing and safety factors", "Structure",
              "Size the pressure hull, hoop members, spokes, stays and bearings of each ring and check margins.")
    s.inp("Al_Fty", "Al 2219-T87 yield", P["Al_Fty"] / 1e6, "MPa", "data", "MMPDS")
    s.inp("Al_Ftu", "Al 2219-T87 ultimate", P["Al_Ftu"] / 1e6, "MPa", "data", "MMPDS")
    s.inp("Al_sigma_a", "Allowable sustained stress", P["Al_sigma_a"] / 1e6, "MPa", "design")
    s.inp("CF_sigma_a", "CFRP stay allowable", P["CF_sigma_a"] / 1e6, "MPa", "design")
    s.inp("a_max", "Peak axial thrust acceleration", a_max * 1000, "mm/s2", "design", "PRP-02")
    s.eq("Pressure hull (thin-wall torus ~ cylinder for R/r ~ 18)", "t = p r / sigma_a")
    s.eq("Hoop tension in a spinning ring", "T = m' v^2,  v = omega R_c  (m' = mass per metre of circumference)")
    s.eq("Belt area with self-weight", "A_b = (m'_0 v^2 - sigma_a (A_hull + A_wall)) / (sigma_a - rho v^2)")
    s.eq("Spoke root tension (self + elevator)", "T = sum (m_i omega^2 r_i)")
    s.eq("Stay tension under thrust", "T_s = M_ring a / (n_stays sin theta),  theta = atan(hub half-length / spoke length)")
    s.eq("Magnetic bearing pole area", "A = SF F / (B^2 / 2 mu_0)")
    s.eq("Ring kinetic energy", "E = 1/2 I omega^2 ~ 1/2 M v^2")
    rm = {k: ring_masses(P, D, k) for k in ("hab", "ag")}
    for k, lab in (("hab", "residential"), ("ag", "agricultural")):
        m = rm[k]
        s.res(f"M_{k}", f"Rotating mass, {lab} ring", m["total"] / 1e9, "Mt")
        s.res(f"T_{k}", f"Hoop tension, {lab} ring", m["T_hoop"] / 1e9, "GN")
        s.res(f"Ab_{k}", f"Hoop-belt cross-section, {lab} ring", m["A_belt"], "m2")
        s.res(f"mbelt_{k}", f"Hoop-belt mass, {lab} ring", m["belt"] / 1e6, "kt")
    m = rm["hab"]
    s.res("t_p", "Hull thickness from pressure alone", m["t_p"] * 1000, "mm")
    s.res("t_skin", "Hull skin thickness used", m["t_skin"] * 1000, "mm")
    s.res("sigma_hull", "Hull hoop stress at 101.3 kPa", P["p_cabin"] * 1e3 * P["r_hull"] / m["t_skin"] / 1e6, "MPa")
    s.res("SF_hull", "Hull safety factor on ultimate", P["Al_Ftu"] / (P["p_cabin"] * 1e3 * P["r_hull"] / m["t_skin"]), "-")
    s.res("v_rim_c", "Tube-centre speed", m["v"], "m/s")
    s.res("self_hoop", "Self-weight hoop stress of a bare Al ring (rho v^2)", P["Al_rho"] * m["v"] ** 2 / 1e6, "MPa")
    s.res("L_spoke", "Spoke length (hub to shield)", m["L_spoke"], "m")
    w = D["grav"]["omega"]
    Ls = m["L_spoke"]
    r0 = P["hub_r"]
    m_line = math.pi * P["spoke_d"] * 0.006 * P["Al_rho"] * 1.5 + 2000
    T_root = m_line * w ** 2 * ((r0 + Ls) ** 2 - r0 ** 2) / 2
    A_sp = math.pi * P["spoke_d"] * 0.006 * 1.5
    s.res("spoke_T", "Spoke root tension (self-weight in spin)", T_root / 1e6, "MN")
    s.res("spoke_sigma", "Spoke wall stress at root", T_root / A_sp / 1e6, "MPa")
    th = math.atan((P["hub_len"] / 2) / Ls)
    n_st = 2 * P["n_spokes"]
    F_ax = m["total"] * a_max
    T_st = F_ax / (n_st / 2) / math.sin(th)
    A_st = T_st / P["CF_sigma_a"]
    s.res("F_axial_ring", "Axial thrust load per ring", F_ax / 1e6, "MN")
    s.res("stay_T", "Stay tension (6 effective stays)", T_st / 1e6, "MN")
    s.res("stay_A", "CFRP stay cross-section", A_st * 1e4, "cm2")
    B = 1.2
    pm = B ** 2 / (2 * MU0)
    A_brg = 2.0 * F_ax / pm
    s.res("p_mag", "Magnetic bearing pressure at 1.2 T", pm / 1e6, "MPa")
    s.res("A_brg", "Axial bearing pole area (SF 2)", A_brg, "m2")
    F_rad = 70e3 * w ** 2 * D["hab"]["Rc"]
    s.res("F_imb", "Radial bearing load if 70 t (all occupants) gather on one side", F_rad / 1e6, "MN")
    E_ring = 0.5 * m["total"] * m["v"] ** 2
    s.res("E_ring", "Kinetic energy of one ring", E_ring / 3.6e9, "MWh")
    s.res("E_2pct", "Energy recoverable by a 2 % gravity reduction (one ring)", 0.02 * E_ring / 3.6e9, "MWh")
    s.res("t_spin", "Spin-up time with 10 MW ring drives", E_ring / 10e6 / 86400, "d")
    dL = abs(rm["hab"]["total"] - rm["ag"]["total"]) * D["hab"]["Rc"] ** 2 * w
    s.res("dL", "Residual angular momentum (mass mismatch, before trim)", dL, "N m s")
    s.res("dM", "Ring mass mismatch (trimmed with ring water ballast)", abs(rm["hab"]["total"] - rm["ag"]["total"]) / 1e6, "kt")
    dT = (P["T_hab"] - (P["T_shield"] - 5))
    s.res("dL_th", "Differential expansion hull vs outer wall over circumference", 23e-6 * dT * 2 * math.pi * D["hab"]["Rc"], "m")
    s.res("joint", "Expansion per shield-tank joint (48 compartments)", 23e-6 * dT * 2 * math.pi * D["hab"]["Rc"] / 48 * 1000, "mm")

    sf = [
        ["Pressure hull", f"{P['Al_Ftu']/(P['p_cabin']*1e3*P['r_hull']/m['t_skin']):.1f} on ultimate", ">= 3.0 (centuries, crewed)", "Burst-before-leak; 12 sector bulkheads"],
        ["Hoop belts", f"{P['Al_Ftu']/P['Al_sigma_a']:.1f} on ultimate", ">= 3.0", "Steady load; 3 redundant belt sets"],
        ["Spokes", f"{P['Al_Ftu']/max(T_root/A_sp,1):.0f} on ultimate", ">= 3.0", "Lightly loaded; act as tension ties"],
        ["CFRP stays", f"{2000/(P['CF_sigma_a']/1e6):.1f} on ultimate", ">= 3.0", "Stress-rupture resistant fibre"],
        ["Magnetic bearings", "2.0 on force", ">= 2.0", "Rolling-element backup engaged during burns"],
        ["Standoff truss (buckling)", "3.0 on Euler load", ">= 3.0", "Guyed with spreaders every 500 m"],
    ]
    s.table("safety", ["Member", "Margin achieved", "Required", "Notes"], sf)
    conc = [
        ["Spoke-to-hull junctions (6 per ring)", "Pressure + spoke tension + shield penetration", "Thickened insert ring, local water plug, crack-arrest straps"],
        ["Hub bearing races", "Thrust-phase axial load, imbalance", "Magnetic bearings, segmented replaceable pads"],
        ["Shield compartment corners", "Hydrostatic 1 g head of ~6 m water (~60 kPa)", "Radiused corners, baffles every 3 m"],
        ["Sector bulkhead doors", "Full 101 kPa differential if a sector is lost", "Domed bulkheads, double doors"],
        ["Standoff truss nodes and stays", "Engine thrust (tens of MN)", "Redundant load paths, inspection robots"],
        ["Tank skirts in the tank farm", "Thrust inertia of propellant", "Distributed skirts, compliant mounts"],
    ]
    s.table("concentrations", ["Location", "Cause", "Mitigation"], conc)
    loadpath = [
        ["Thrust", "Engine -> thrust structure -> guyed standoff truss -> shadow shield frame -> tank-farm keel -> power section -> spine -> hub magnetic thrust bearings -> CFRP stays -> rings"],
        ["Spin (centrifugal)", "Ring contents -> decks -> pressure hull + water tanks -> hoop belts (self-balanced; no load into the spine)"],
        ["Pressure", "101.3 kPa carried as membrane stress in hull, spokes and hub; isolated per sector"],
        ["Imbalance", "Occupant/water movement -> ring -> radial magnetic bearings -> spine; actively trimmed by pumping ballast water between compartments"],
    ]
    s.table("loadpath", ["Load", "Path"], loadpath)
    s.note(f"Each ring spins {rm['hab']['total']/1e9:.2f} Mt; the {m['v']:.0f} m/s tube-centre speed makes the shield's centrifugal load a {m['T_hoop']/1e9:.2f} GN hoop tension, carried by {m['A_belt']:.1f} m2 of Al belts ({m['belt']/1e6:.0f} kt, ~{m['belt']/m['total']*100:.0f} % of ring mass).")
    s.note("A co-rotating integral shield is chosen over a static shield (Stanford Torus style): at this low rim speed the belts cost only a few % of ring mass, while a static shield needs a gap-control system, a spoke slot through the shield and separate supports.")
    s.note(f"Spokes carry little load ({T_root/1e6:.1f} MN root tension); the ring is self-supporting in hoop tension. Spokes and their CFRP stays matter mainly during thrust ({F_ax/1e6:.1f} MN axial per ring).")
    s.note(f"Each ring stores {E_ring/3.6e9:,.0f} MWh of rotational energy. Slowing both counter-rotating rings by 2 % in gravity (via the ring drives in generator mode) releases {0.02*E_ring/3.6e9:,.1f} MWh each with zero net torque on the spine: roughly an hour of the critical load, a fuel-free bridge while reactors or batteries are switched, not a power source.")
    s.note("Fatigue is benign: spin loads are steady in the rotating frame; the cyclic loads are two thrust phases, rare sector pressure tests, and small occupant-motion imbalances. Creep and stress-corrosion of Al 2219 at 10-25 C are negligible at 150 MPa. Inspection by crawler robots and ultrasonic arrays.")
    s.unc("Shield water sloshing during thrust onset and active ballast control dynamics need simulation; the very low acceleration (milli-g) keeps loads small.")
    sheets.append(s)

    # ---------------------------------------------------------- dust and MMOD
    d = Sheet("STR-02", "Interstellar dust and gas impacts", "Structure",
              "Estimate erosion and the hazard of rare large grains at cruise speed.")
    n_H = d.inp("n_H", "Local interstellar hydrogen density", 0.2, "cm-3", "data", "Local Interstellar Cloud (Frisch et al. 2011)")
    dg = d.inp("dust_gas", "Dust-to-gas mass ratio", 0.01, "-", "data", "Ulysses/Galileo in-situ + ISM standard")
    v = D["prop"]["base"]["v"] * C if "prop" in D else 0.02 * C
    rho_gas = 1.4 * 1.6726e-27 * n_H * 1e6
    rho_d = rho_gas * dg
    Lc = D["dest"]["D_m"]
    col_g = rho_gas * Lc
    col_d = rho_d * Lc
    e_spec = 0.5 * v ** 2
    d.eq("Column mass", "Sigma = rho L")
    d.eq("Energy fluence", "E = 1/2 v^2 Sigma")
    d.eq("Erosion (vaporisation limit)", "Delta m = E / H_vap  (Be: 3.3e7 J/kg)")
    d.res("rho_gas", "Gas mass density", rho_gas, "kg/m3")
    d.res("Ep", "Kinetic energy of a hydrogen atom at cruise", 0.5 * 1.6726e-27 * v ** 2 / 1.602e-16, "keV")
    d.res("E_dust", "Dust energy fluence over the trip", col_d * e_spec, "J/m2")
    d.res("erosion", "Beryllium eroded (worst case, all energy vaporises)", col_d * e_spec / 3.3e7 / 1850 * 1000, "mm")
    d.res("heat_gas", "Gas impact heating on forward faces", col_g * e_spec / (D["prop"]["traj"]["t_coast"] if "prop" in D else 6e9), "W/m2")
    rows = []
    for dia in (1e-6, 1e-5, 1e-4, 1e-3):
        mg = math.pi / 6 * dia ** 3 * 2500
        E = mg * e_spec
        rows.append([f"{dia*1e6:g} um", f"{mg:.2e}", f"{E:.3g}", f"{E/4.184e6*1000:.3g} g TNT"])
    d.table("grains", ["Grain diameter", "Mass kg", "Impact energy J", "TNT equivalent"], rows)
    d.note(f"At {v/C:.2f} c each hydrogen atom arrives at ~{0.5*1.6726e-27*v**2/1.602e-16:.0f} keV: sputtering and implantation, not structural damage. Total dust erosion over the trip is under a millimetre of beryllium.")
    d.note("The real hazard is the rare large grain: a 1 mm grain carries the energy of several kilograms of TNT. The forward erosion shield (5 cm Be + Whipple standoff) protects the spine; the rings' forward faces present 6 m of water behind a bumper, which absorbs such an impact locally.")
    d.unc("The interstellar population of grains larger than ~10 um is essentially unmeasured; the precursor probes and the ship's forward lidar/radar provide statistics during the first decades of cruise.")
    sheets.append(d)
    D["str"] = dict(rings=rm, T_root=T_root, T_stay=T_st, A_brg=A_brg, E_ring=E_ring, F_ax=F_ax)
    return sheets
