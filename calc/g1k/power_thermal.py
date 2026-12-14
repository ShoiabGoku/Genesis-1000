"""Electrical power (budget, reactors, storage, distribution) and thermal control (loads, rejection, reuse)."""
import math
from .core import Sheet, SIGMA, torus_area, S_EARTH


def run(P, D):
    sheets = []
    N = P["pop_nominal"]
    hab = D["hab"]

    # ================================================================ POW-01
    s = Sheet("POW-01", "Electrical power budget and generation", "Energy",
              "Estimate continuous electrical demand by system and location, and size reactors, storage and fuel.")
    eta = s.inp("eta_brayton", "Brayton conversion efficiency", P["eta_brayton"], "-", "assumption", lo=0.22, hi=0.33)
    unit = s.inp("reactor_unit_MWe", "Power unit size", P["reactor_unit_MWe"], "MWe", "design")
    s.eq("Load roll-up", "P_avg = sum loads x (1 + distribution loss 4 %)")
    s.eq("Units", "n_op = ceil(P_peak / P_unit);  installed = n_op + 1 (N+1) ; + 1 cold-spare module")
    s.eq("Fission fuel", "m_fissioned = P_th t / (8.2e13 J/kg) ;  heavy metal = m_fissioned / burnup")
    s.eq("Battery", "E = P_critical x t_ride-through ;  m = E / (e_cell x 0.71 pack factor)")
    park_area = sum(p["got"] for p in hab["program"] if p["k"] == "park")
    loads = [  # name, W, location, critical?
        ("Crop lighting (LED)", D["ag"]["P_light"], "Agricultural ring", False),
        ("Crop environment (fans, pumps, dehumidification)", 0.08 * D["ag"]["P_light"] + 100e3, "Agricultural ring", False),
        ("Air revitalisation (CO2, O2, trace gas, ventilation)", D["ecl"]["P_eclss"], "Both rings", True),
        ("Water recovery and condensate polishing", D["water"]["P_water"], "Both rings", True),
        ("Waste processing (SCWO, bioreactors)", D["waste"]["P"], "Both rings", False),
        ("Dwellings (cooking, appliances, lighting)", 0.50e3 * N, "Residential ring", False),
        ("Public lighting incl. park 'sky' panels", 6.0 * hab["net"] + 30.0 * park_area * 14 / 24, "Residential ring", False),
        ("Manufacturing and workshops (average)", 3.0e6, "Residential ring + core", False),
        ("Computing, data centres (3 sites)", 0.6e6, "Rings + core", True),
        ("Medical centre", 0.25e6, "Residential ring", True),
        ("Education and research labs", 0.30e6, "Residential ring", False),
        ("Thermal-control pumps and heat pumps", 0.0, "Both rings", True),    # filled after thermal
        ("Ring drives (bearing losses)", 0.10e6, "Hubs", True),
        ("Propellant cryogenic conditioning", 1.5e6, "Tank farm", True),
        ("Navigation, communications, science", 0.5e6, "Forward section", True),
    ]
    # thermal pumps ~2.5 % of ring heat
    ring_heat = sum(w for n_, w, loc, c in loads if "ring" in loc.lower() or "Both" in loc) + D["ecl"]["O2_h"] * 0 + P["met_heat"] * N
    loads[11] = (loads[11][0], 0.025 * ring_heat, loads[11][2], True)
    tot = sum(w for _, w, _, _ in loads)
    P_avg = tot * 1.04
    P_peak = P_avg * 1.25
    crit = sum(w for _, w, _, c in loads if c) * 1.04 + 0.1 * D["ag"]["P_light"] * 0
    n_op = math.ceil(P_peak / (unit * 1e6))
    n_inst = n_op + 1
    s.table("loads", ["Load", "MW", "Location", "Critical"], [[n_, round(w / 1e6, 2), loc, "yes" if c else ""] for n_, w, loc, c in loads])
    s.res("P_avg", "Average electrical demand", P_avg / 1e6, "MWe")
    s.res("P_peak", "Peak demand (x1.25)", P_peak / 1e6, "MWe")
    s.res("P_pc", "Electrical power per person", P_avg / N / 1e3, "kWe/person")
    s.res("light_share", "Crop lighting share of demand", D["ag"]["P_light"] / P_avg * 100, "%")
    s.res("n_op", "Power units needed at peak", n_op, "-")
    s.res("n_inst", "Installed units (N+1)", n_inst, "-")
    s.res("P_inst", "Installed capacity", n_inst * unit, "MWe")
    P_th = P_avg / eta
    s.res("P_th", "Reactor thermal power (average)", P_th / 1e6, "MWt")
    s.res("Q_reject_reactor", "Reactor waste heat to Brayton radiators", (P_th - P_avg) / 1e6, "MWt")
    T_mis = P["mission_reserve_yr"] * 3.15576e7
    m_fis = P_th * T_mis / 8.2e13
    burnup = 0.10
    s.res("m_fissioned", "Fuel fissioned over 500-yr reserve", m_fis / 1000, "t")
    s.res("m_HM", "Heavy metal loaded (10 % FIMA burn-up, fast spectrum with breeding)", m_fis / burnup / 1000, "t")
    unit_mass = 15.0 * unit * 1e3        # 15 kg/kWe incl. reactor, shield, Brayton, radiators
    sets = math.ceil(P["mission_reserve_yr"] / 60.0)
    m_power = n_inst * unit_mass + (n_inst + 1) * unit_mass * 0.4 * (sets - 1) + m_fis / burnup * 2.5
    s.res("unit_mass", "Mass per 12 MWe unit (15 kg/kWe)", unit_mass / 1000, "t")
    s.res("m_power", "Power-section mass incl. replacement cores/vessels and fuel", m_power / 1000, "t")
    E_bat = crit / 2 * P["battery_h"]                          # per ring, Wh
    m_bat = E_bat / (P["lfp_Whkg"] * 0.71)
    s.res("P_crit", "Critical load (ship)", crit / 1e6, "MWe")
    s.res("E_bat_ring", "Battery energy per ring (8 h of half the critical load)", E_bat / 1e6, "MWh")
    s.res("m_bat", "Battery mass per ring (LFP)", m_bat / 1000, "t")
    s.table("generation", ["Element", "Choice", "Readiness"], [
        ["Main power", f"{n_inst} x {unit:.0f} MWe lithium-cooled fast reactors, UN fuel, closed He-Xe Brayton", "Terrestrial fission mature; space MW-class TRL 3-4"],
        ["Spare", "1 cold-spare power module + replacement cores and vessels every ~60 yr", "-"],
        ["Emergency", "2 x 1 MWe heat-pipe reactors per ring hub (MegaPower-class)", "TRL 4-5"],
        ["Storage", f"LFP batteries {E_bat/1e6:.0f} MWh per ring; ring-flywheel reserve (see STR-01)", "Mature"],
        ["Early mission", "Solar arrays while within ~3 AU during commissioning", "Mature"],
        ["Fusion", "Engine is self-powered during burns; fusion for ship power is not assumed", "Speculative"],
    ])
    s.note(f"Average demand is {P_avg/1e6:.1f} MWe ({P_avg/N/1e3:.0f} kWe per person); crop lighting alone is {D['ag']['P_light']/P_avg*100:.0f} %. Food is the ship's dominant energy cost.")
    s.note(f"{n_inst} power units of {unit:.0f} MWe give N+1 redundancy at the {P_peak/1e6:.1f} MWe peak; one more unit is carried as a cold spare.")
    s.note(f"Over a 500-year reserve the reactors fission ~{m_fis/1000:.0f} t of fuel; with fast-spectrum breeding (U-238 -> Pu-239) about {m_fis/burnup/1000:.0f} t of heavy metal is loaded. Fuel mass is negligible next to the shield.")
    s.unc("Space reactors above 1 MWe have never flown (largest: Soviet TOPAZ ~5 kWe; SNAP-10A 0.5 kWe). Centuries of operation require on-board fuel handling and vessel replacement.")
    s.ref("Mason L. 2001, NASA/TM-2001-210593 (space fission power scaling)")
    s.ref("Poston D. et al., LANL MegaPower and Kilopower (KRUSTY test 2018)")
    sheets.append(s)

    # ================================================================ POW-02 distribution
    d = Sheet("POW-02", "Power distribution architecture", "Energy", "Route power from reactors to every load with no single point of failure.")
    d.table("arch", ["Level", "Design", "Redundancy"], [
        ["Generation", f"{n_inst} units, each on its own rectifier", "N+1 plus cold spare"],
        ["Main transmission", "Two independent +/-6 kV DC buses (A/B) along the spine, physically separated on opposite truss faces", "Either bus carries 100 %"],
        ["Rotary interface", "3 contactless rotary transformers per hub (any 2 carry the ring), 20 kHz", "2-of-3"],
        ["Ring main", "Closed ring main around each torus, sectionalised at every sector bulkhead", "Fed from both ends"],
        ["Sector substation", "One per sector (12 per ring), 6 kV -> 400 V AC / 48 V DC", "Cross-tie to neighbours"],
        ["Critical loads", "Dual-fed from two substations + sector battery", "Uninterruptible"],
        ["Emergency", "Hub emergency reactors + batteries + ring-flywheel generation mode", "Independent of main reactors"],
        ["Monitoring", "Power-management system with protection relays, arc-fault detection, load shedding priorities 1-5", "Triple-redundant controllers"],
    ])
    d.note("Lighting for crops is the first load shed (plants tolerate days of darkness); life support, medical and computing are never shed.")
    sheets.append(d)

    # ================================================================ THR-01 thermal
    t = Sheet("THR-01", "Thermal control: loads, rejection and reuse", "Thermal",
              "Balance every heat source against radiative rejection; use the shield water as heat sink and thermal buffer.")
    eps = t.inp("eps_rad", "Radiator emittance", P["eps_rad"], "-", "data")
    emli = t.inp("eps_mli", "MLI effective emittance", P["eps_mli"], "-", "assumption", lo=0.008, hi=0.04)
    Ts = t.inp("T_shield", "Shield water temperature", P["T_shield"], "K", "design")
    Trr = t.inp("T_reactor_rad", "Brayton radiator temperature", P["T_reactor_rad"], "K", "design")
    t.eq("Ring heat", "Q_ring = sum(electrical loads in ring) + metabolic heat")
    t.eq("Radiator area on shield skin", "A_r = (Q - A_out eps_MLI sigma T^4) / ((eps - eps_MLI) sigma T^4)")
    t.eq("Thermal buffer", "dT/dt = Q_imbalance / (m_water c_p)")
    t.eq("Reactor radiators (two-sided, fin eff. 0.85)", "A = Q / (2 x 0.85 eps sigma T^4)")
    met = P["met_heat"] * N
    Q_ag = D["ag"]["P_light"] * 1.08 + 100e3 + 0.45 * (D["ecl"]["P_eclss"] + D["water"]["P_water"] + D["waste"]["P"])
    Q_hab = (P_avg - Q_ag - 1.5e6 - 0.5e6 - 0.1e6) + met
    T_skin = Ts - 5
    q_rad = eps * SIGMA * T_skin ** 4
    q_mli = emli * SIGMA * T_skin ** 4
    out = {}
    for key, Q, b in (("hab", Q_hab, D["rad"]["hab"]), ("ag", Q_ag, D["rad"]["ag"])):
        A_out = torus_area(hab["Rc"], b["r_out"])
        A_r = (Q - A_out * q_mli) / ((eps - emli) * SIGMA * T_skin ** 4)
        m_w = b["m_water"]
        buf = m_w * 4186 / (A_out * q_mli) / 86400      # days per K with radiators shuttered and zero power
        # 1 AU sunlight on the forward annulus (alpha 0.2 white coating)
        A_proj = math.pi * ((hab["Rc"] + b["r_out"]) ** 2 - (hab["Rc"] - b["r_out"]) ** 2)
        Q_sun = 0.2 * S_EARTH * A_proj
        A_r_sun = (Q + Q_sun - A_out * q_mli) / ((eps - emli) * SIGMA * T_skin ** 4)
        out[key] = dict(Q=Q, A_out=A_out, A_r=A_r, frac=A_r / A_out, buf=buf, Q_sun=Q_sun, frac_sun=A_r_sun / A_out)
        t.res(f"Q_{key}", f"Heat generated in {key} ring", Q / 1e6, "MW")
        t.res(f"A_out_{key}", f"Outer skin area, {key} ring", A_out, "m2")
        t.res(f"A_r_{key}", f"Radiator area needed on the skin, {key} ring", A_r, "m2")
        t.res(f"frac_{key}", f"Radiator fraction of skin, {key} ring (deep space)", A_r / A_out * 100, "%")
        t.res(f"frac_sun_{key}", f"Radiator fraction near a star (1 AU-equivalent)", A_r_sun / A_out * 100, "%")
        t.res(f"buf_{key}", f"Cool-down with zero power and shuttered radiators, {key} ring", buf, "days per K")
    Qr = P_th - P_avg
    A_rr = Qr / (2 * 0.85 * eps * SIGMA * Trr ** 4)
    t.res("A_reactor_rad", "Brayton radiator area (two-sided)", A_rr, "m2")
    t.res("m_reactor_rad", "Brayton radiator mass (6 kg/m2)", A_rr * 6 / 1000, "t")
    temps = [
        ["Space background", 2.7, "-"], ["Propellant tanks (3He / D2)", "2-15", "Active cryocoolers + V-groove shields"],
        ["Shield outer skin", round(T_skin), "Variable-emittance radiator panels + MLI"], ["Shield water", round(Ts), "Natural convection at 1 g + pumped loops"],
        ["Agricultural ring air", "295-301", "Per-sector setpoints (rice/fish warmest)"], ["Residential ring air", "293-297", "Per-dwelling control"],
        ["Domestic hot water", 333, "Heat pumps (COP ~3) from the agricultural loop"], ["Core module", "291-295", "Reactor waste-heat loop"],
        ["Brayton radiators", Trr, "Two-sided fins on the power section"], ["Reactor coolant outlet", 1150, "Lithium loop"],
        ["Engine shadow shield face (during burns)", P["T_shadow"], "Carbon-carbon, radiative"],
    ]
    t.table("temperatures", ["Location", "Temperature K", "Control"], temps)
    reuse = [
        ["Crop lighting heat (agricultural loop, ~30 C)", "Heat-pump hot water (60 C) for both rings; warms rice paddies and tilapia tanks (28 C); grain drying"],
        ["Reactor waste heat (~480 K Brayton cooler)", "Core module heating; SCWO feed preheat; vacuum distillation of brines; foundry preheat"],
        ["SCWO reaction heat (>600 K)", "Self-sustains the reactor; surplus to water distillation"],
        ["Shield water (283 K)", "Universal heat sink and centuries-long thermal flywheel"],
    ]
    t.table("reuse", ["Waste heat source", "Reused for"], reuse)
    t.note(f"The rings generate {Q_hab/1e6:.1f} MW (residential) and {Q_ag/1e6:.1f} MW (agricultural) of heat. Interstellar space is a 2.7 K sink, so the problem is controlled rejection: only {out['hab']['frac']*100:.1f} % and {out['ag']['frac']*100:.1f} % of each ring's outer skin must act as radiator; the rest is under MLI.")
    t.note(f"The shield water is the heat sink. With all power lost and radiators shuttered, the residential ring cools by only 1 K every {out['hab']['buf']:.0f} days, which gives months to restore heat before anything freezes.")
    t.note("No rotary fluid joint is needed for heat: each ring rejects its own heat through its own co-rotating shield skin.")
    t.note(f"Near a star (commissioning at 1 AU, orbit at Proxima b where instellation is {D['dest']['S']:.2f} S_earth) the radiator fraction rises to {out['hab']['frac_sun']*100:.0f} %; variable-emittance panels cover this.")
    t.unc("Natural convection inside 6 m water compartments and long-term biofouling of heat exchangers need full-scale testing.")
    sheets.append(t)

    D["power"] = dict(P_avg=P_avg, P_peak=P_peak, n_inst=n_inst, n_op=n_op, unit=unit, P_th=P_th, m_power=m_power,
                      m_bat=m_bat, E_bat=E_bat, loads=[dict(name=n_, MW=w / 1e6, loc=loc, crit=c) for n_, w, loc, c in loads],
                      A_reactor_rad=A_rr, m_fis=m_fis, crit=crit)
    D["thermal"] = dict(Q_hab=Q_hab, Q_ag=Q_ag, hab=out["hab"], ag=out["ag"], A_rr=A_rr, met=met)
    return sheets
