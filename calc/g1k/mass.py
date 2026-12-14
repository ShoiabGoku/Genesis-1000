"""General arrangement (axial stations) and the ship mass budget with propulsion closure."""
import math
from .core import Sheet, YEAR

# fixed stations (m, measured aft from the forward tip); propulsion-dependent stations are computed
ST = dict(fwd_shield=0.0, fwd0=20.0, fwd1=160.0, ringH=300.0, core0=400.0, core1=560.0, ringA=640.0,
          pwr0=760.0, pwr1=900.0, tank0=960.0)
R_FWD, R_CORE, R_TANKFARM = 24.0, 32.0, 150.0
EQ_MASS, REPL_RATE, RECYCLE = 60e3, 0.02, 0.90     # t of installed equipment, 1/yr replaced, fraction recycled


def spares_mass(P):
    """Feedstock and spares (kg) for the mission reserve: replaced mass not recovered by recycling."""
    return EQ_MASS * REPL_RATE * (1 - RECYCLE) * P["mission_reserve_yr"] * 1e3


def layout(P, D, sol):
    """Return all station/size data for the 3D model and drawings."""
    rt = R_TANKFARM / 3.0
    L_tf = sol["V_prop"] * 1.08 / (7 * math.pi * rt ** 2)
    x_ss = ST["tank0"] + L_tf + 30.0
    x_eng = x_ss + sol["L_s"]
    Dn = 100.0 * (sol["P_jet"] / 40e12) ** (1 / 3)
    L_eng = 160.0
    total = x_eng + L_eng
    f1 = sol["Mp1"] / sol["Mp"]
    rad_len = 0.8 * sol["L_s"]
    rad_w = sol["A_engrad"] / 4 / rad_len          # 4 radial droplet sheets, edge-on to the engine, two-sided
    A_rr = D["thermal"]["A_rr"]
    fin_len = 60.0
    fin_w = A_rr / 4 / fin_len if A_rr > 0 else 0        # 4 fins; A_rr is planform area (each fin radiates from both faces)
    return dict(
        stations=dict(ST, tank1=ST["tank0"] + L_tf, tank_split=ST["tank0"] + L_tf * (1 - f1), shadow=x_ss, engine=x_eng,
                      end=total),
        L_total=total, L_tankfarm=L_tf, r_tankfarm=R_TANKFARM, r_tank=rt, n_tanks=7, phase1_frac=f1,
        r_fwd=R_FWD, r_core=R_CORE, r_ss=sol["r_ss"], L_s=sol["L_s"], D_nozzle=Dn, L_engine=L_eng,
        rad_len=rad_len, rad_w=rad_w, fin_len=fin_len, fin_w=fin_w,
        d_ring=x_ss - ST["ringA"], r_ring_out=D["hab"]["Rc"] + D["rad"]["hab"]["r_out"],
        r_ring_in=D["hab"]["Rc"] - D["rad"]["hab"]["r_out"],
    )


def fixed_items(P, D):
    """Dry-mass items that do not scale with propulsion. Each: (id, name, category, location, mass kg, readiness)."""
    rm = D["str"]["rings"]
    items = []
    for k, lab, st in (("hab", "Residential ring", ST["ringH"]), ("ag", "Agricultural ring", ST["ringA"])):
        r = rm[k]
        items += [
            (f"{k}_shield", f"{lab}: radiation shield (water + HDPE + walls + MLI)", "Radiation shield", st, r["shield"], "Demonstrated materials"),
            (f"{k}_hull", f"{lab}: pressure hull, frames and shield web plates", "Ring structure", st, r["hull"], "Demonstrated"),
            (f"{k}_belt", f"{lab}: hoop belts", "Ring structure", st, r["belt"], "Demonstrated"),
            (f"{k}_spokes", f"{lab}: six spokes with elevators", "Ring structure", st, r["spokes"], "Demonstrated"),
            (f"{k}_hub", f"{lab}: rotating hub, bearing rotor, transfer locks", "Ring structure", st, r["hub"], "Development"),
            (f"{k}_decks", f"{lab}: decks and interior fit-out", "Ring interiors and contents", st, r["decks"], "Demonstrated"),
            (f"{k}_contents", f"{lab}: people, belongings, water, food stock", "Ring interiors and contents", st, r["people"] + r["water"] + r["food"], "-"),
            (f"{k}_eclss", f"{lab}: air, water and waste plants + batteries", "Life-support plants", st, r["eclss"] + r["bat"], "Demonstrated / development"),
        ]
    spine_len = ST["tank0"] - ST["fwd0"]
    m_spine = spine_len * 1900.0
    S_core = 2 * math.pi * R_CORE * (ST["core1"] - ST["core0"]) + 2 * math.pi * R_CORE ** 2
    S_fwd = 2 * math.pi * R_FWD * (ST["fwd1"] - ST["fwd0"]) + 2 * math.pi * R_FWD ** 2
    items += [
        ("spine", "Central spine: pressurised transit tube, truss, power buses, pipes", "Spine and core", (ST["fwd0"] + ST["tank0"]) / 2, m_spine, "Demonstrated"),
        ("despun", "Two despun hub interfaces: magnetic bearings, rotary transformers, rotary unions", "Spine and core", ST["ringH"], 6000e3, "Development (TRL 4-5)"),
        ("core_hull", "Core module hull (100 g/cm2 shield of stored water and consumables)", "Spine and core", (ST["core0"] + ST["core1"]) / 2, S_core * 0.015 * 2840 * 1.5 + S_core * 1000.0, "Demonstrated"),
        ("core_pod", "Core crewed workshop pod (350 g/cm2) and gene/seed/data vault (1,000 g/cm2)", "Spine and core", ST["core0"] + 60, 8.8e6 + 4.5e6, "Demonstrated"),
        ("spares", "Spares, raw-material feedstock and tools", "Spine and core", ST["core0"] + 100, spares_mass(P), "-"),
        ("food_reserve", "Strategic food reserve (2 years)", "Spine and core", ST["core0"] + 120, D["ag"]["M_reserve"], "-"),
        ("o2_n2", "LOX reserve, LN2 make-up, chlorate candles, LiOH", "Life-support plants", ST["core0"] + 140, D["ecl"]["M_lox"] + 3000e3 + D["ecl"]["M_candle"] + D["ecl"]["M_lioh"], "Demonstrated"),
        ("fwd_shield", "Forward erosion shield (5 cm Be + Whipple standoff)", "Forward section and arrival fleet", ST["fwd_shield"], 1.0e6, "Demonstrated"),
        ("fwd_section", "Forward section: command and navigation centre (shielded), comms, docking", "Forward section and arrival fleet", (ST["fwd0"] + ST["fwd1"]) / 2, S_fwd * 0.015 * 2840 * 1.5 + 8.7e6 + 1.0e6, "Demonstrated"),
        ("fleet", "Arrival fleet: 4 orbiters, 12 entry probes, 6 heavy landers with propellant, rovers", "Forward section and arrival fleet", ST["fwd0"] + 100, 4 * 20e3 + 12 * 2e3 + 6 * 1.5e6 + 0.2e6, "Development"),
        ("settlement", "Settlement cargo: habitats, ISRU plant, surface reactors, greenhouses", "Forward section and arrival fleet", ST["core0"] + 30, 20e6, "Development"),
        ("power", f"Power section: {D['power']['n_inst']} x {D['power']['unit']:.0f} MWe reactors + spare + replacement cores + fuel + radiators", "Power", (ST["pwr0"] + ST["pwr1"]) / 2, D["power"]["m_power"], "Major development (TRL 3-4)"),
        ("acs", "Attitude control: control-moment gyros, electric trim thrusters", "Spine and core", ST["pwr0"], 1.5e6, "Demonstrated"),
    ]
    return items


def budget_sheet(P, D, sol, items):
    s = Sheet("MAS-01", "Mass budget and propulsion closure", "Spacecraft architecture",
              "Roll up every item's mass and close the loop with the propellant it needs.")
    s.inp("n_items", "Fixed-mass items rolled up (each from its own sheet: shields RAD-01, rings STR-01/02, interiors HAB-01, ECLSS ECL-01, power POW-01, ...)",
          len(items), "-", "data", "Item table below; each mass comes from the sheet named in its row's category.")
    s.inp("alpha_engine", "Engine specific mass per W of jet power", P["alpha_engine"], "kg/W", "assumption",
          "Daedalus stage 1 ~4e-8 kg/W; x2.5 margin for an unbuilt engine.", 5e-8, 3e-7)
    s.inp("shadow_areal", "Shadow-shield areal mass (C-C face, LiH, tungsten)", 600.0, "kg/m2", "design", "PRP-03: neutron and gamma attenuation to the tank farm.")
    s.inp("rad_areal", "Liquid-droplet radiator areal mass", 2.0, "kg/m2", "assumption", "LDR studies (Mattick and Hertzberg) 1-5 kg/m2 including generator and collector.")
    s.inp("k_tank", "Tankage fraction", P["k_tank"], "-", "assumption", "Cryogenic tank and insulation per kg of propellant.", 0.025, 0.06)
    s.eq("Fixed dry mass", "M_fixed = sum(items independent of propulsion)")
    s.eq("Propulsion hardware", "M_engine = alpha P_jet ;  M_shadow = pi r_ss^2 x 600 kg/m2 ;  M_truss from Euler buckling ;  M_rad = 2 kg/m2 x A")
    s.eq("Closure", "iterate until M_base = M_fixed + M_propulsion-hardware converges (PRP-02 staged equations)")
    M_fixed = sum(m for *_, m, _ in items)
    rows = [[i_, n_, c_, round(st_), round(m_ / 1e3), r_] for i_, n_, c_, st_, m_, r_ in items]
    prop_items = [
        ("engine", "Fusion engine (drivers, pellet factory, magnetic nozzle, thrust structure)", "Propulsion hardware", D["layout"]["stations"]["engine"], sol["M_engine"], "Speculative (TRL 1-2)"),
        ("shadow", "Shadow shield (C-C face, LiH, tungsten)", "Propulsion hardware", D["layout"]["stations"]["shadow"], sol["M_shadow"], "Development"),
        ("truss", "Standoff truss with guys and spreaders", "Propulsion hardware", (D["layout"]["stations"]["shadow"] + D["layout"]["stations"]["engine"]) / 2, sol["M_truss"], "Demonstrated materials"),
        ("engrad", "Engine liquid-droplet radiators (1,500 K)", "Propulsion hardware", (D["layout"]["stations"]["shadow"] + D["layout"]["stations"]["engine"]) / 2, sol["M_engrad"], "Major development (TRL 3)"),
        ("tanks2", "Deceleration-phase tanks (kept)", "Tankage", D["layout"]["stations"]["tank0"], sol["Mt2"], "Development"),
    ]
    for it in prop_items:
        rows.append([it[0], it[1], it[2], round(it[3]), round(it[4] / 1e3), it[5]])
    s.table("items", ["ID", "Item", "Category", "Station m", "Mass t", "Readiness"], rows)
    cats = {}
    for _, _, c_, _, m_, _ in items + prop_items:
        cats[c_] = cats.get(c_, 0) + m_
    s.res("M_fixed", "Fixed dry mass (habitat, shields, spine, power, cargo)", M_fixed / 1e9, "Mt")
    s.res("M_prophw", "Propulsion hardware (engine, shadow shield, truss, radiators)", (sol["M_engine"] + sol["M_shadow"] + sol["M_truss"] + sol["M_engrad"]) / 1e9, "Mt")
    s.res("M_dry", "Dry mass on arrival", sol["M_dry"] / 1e9, "Mt")
    s.res("Mt1", "Acceleration-phase tanks (jettisoned after burn 1)", sol["Mt1"] / 1e9, "Mt")
    s.res("Mp1", "Acceleration propellant", sol["Mp1"] / 1e9, "Mt")
    s.res("Mp2", "Deceleration propellant", sol["Mp2"] / 1e9, "Mt")
    s.res("M0", "Departure mass", sol["M0"] / 1e9, "Mt")
    s.res("shield_frac", "Radiation shields as share of dry mass", cats["Radiation shield"] / sol["M_dry"] * 100, "%")
    s.res("L_total", "Overall length", D["layout"]["L_total"], "m")
    s.res("D_rings", "Ring diameter over shields", 2 * D["layout"]["r_ring_out"], "m")
    cat_rows = [[k, round(v / 1e6, 1), round(v / sol["M_dry"] * 100, 1)] for k, v in sorted(cats.items(), key=lambda kv: -kv[1])]
    s.table("categories", ["Category", "kt", "% of dry mass"], cat_rows)
    s.note(f"The ship's {sol['M_dry']/1e9:.2f} Mt dry mass is {cats['Radiation shield']/sol['M_dry']*100:.0f} % radiation shield. The habitat equipment that the 1,000 people actually live in is a few percent: interstellar travel is first a shielding problem, then a propulsion problem.")
    s.note(f"At the baseline mass ratio each tonne of dry mass needs {sol['M0']/sol['M_dry']-1:.2f} t of propellant, so the departure mass is {sol['M0']/1e9:.2f} Mt.")
    s.note(f"Overall length {D['layout']['L_total']/1000:.2f} km is set by the engine standoff ({sol['L_s']/1000:.2f} km) and the {D['layout']['L_tankfarm']:.0f} m tank farm (helium-3 is a very low-density liquid, {P['rho_He3']:.0f} kg/m3).")
    s.unc("Mass uncertainty is dominated by the radiation dose model and target (shield), and by fusion engine parameters (propellant and hardware). See MAS-02.")
    D["mass"] = dict(items=[dict(id=i_, name=n_, cat=c_, sta=st_, m=m_, trl=r_) for i_, n_, c_, st_, m_, r_ in items + prop_items],
                     cats=cats, M_fixed=M_fixed)
    return s
