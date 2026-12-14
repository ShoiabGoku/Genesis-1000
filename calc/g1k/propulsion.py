"""Propulsion: architecture comparison, mission scenarios with mass closure, trajectory, engine standoff.

Physics used
  Relativistic rocket (single burn from rest):  v/c = tanh( (ve/c) ln MR )   ->  MR = exp( (c/ve) atanh(v/c) )
  Accelerate + decelerate:                       MR_total = MR_1 x MR_2 (staged: phase-1 tanks dropped)
  Jet power and thrust:                          P = F ve / 2 ;  mdot = F / ve
  Fusion power:                                  P_fus = P_jet / (eta_nozzle f_charged)
  Shadow-shield standoff (radiative limit):      f_rad P_fus / (4 pi L^2) = eps sigma T^4
"""
import math
from .core import Sheet, C, YEAR, LY, SIGMA, AU

FUELS = {
    "D-3He": dict(eps=0.00391, f_ch=0.95, f_rad=0.15, note="18.35 MeV per 5.03 u; 3He scarce"),
    "D-D (catalysed)": dict(eps=0.00384, f_ch=0.62, f_rad=0.45, note="43.2 MeV per 6 D; 38 % of energy in neutrons"),
    "D-T": dict(eps=0.00375, f_ch=0.20, f_rad=0.82, note="80 % of energy in 14.1 MeV neutrons; tritium must be bred"),
}


def mr_phase(v, ve):
    """Mass ratio to reach speed v (fractions of c) from rest with exhaust speed ve (fraction of c)."""
    return math.exp(math.atanh(v) / ve)


def shadow_standoff(P_fus, f_rad, T, eps=0.85):
    return math.sqrt(f_rad * P_fus / (4 * math.pi * eps * SIGMA * T ** 4))


def truss_mass(F, L, a=15.0, seg=500.0, sig=150e6, E=73.1e9, rho=2840.0):
    """Guyed compression truss: area from strength and from Euler buckling of each spreader segment."""
    A = max(F / sig, 6.0 * F * seg ** 2 / (math.pi ** 2 * E * a ** 2))
    return A * rho * L * 1.3, A


def solve(P, M_base_fixed, v=None, ve=None, t_burn=None, fuel="D-3He", f_rad=None, k_tank=None, geom=None, iters=60):
    """Close the propulsion mass loop. Returns a dict with masses, powers and standoff geometry.
    M_base_fixed: dry mass that does not depend on propulsion (habitat, shields, spine, power, cargo) [kg]."""
    v = v if v is not None else P["v_cruise"]
    ve = ve if ve is not None else P["ve"]
    tb = (t_burn if t_burn is not None else P["t_burn"]) * YEAR
    fu = FUELS[fuel]
    f_rad = f_rad if f_rad is not None else (P["f_waste_rad"] if fuel == "D-3He" else fu["f_rad"])
    k = k_tank if k_tank is not None else P["k_tank"]
    f_ch = P["f_charged"] if fuel == "D-3He" else fu["f_ch"]
    geom = geom or dict(r_ring=235.0, d_ring=1200.0, r_tank=150.0)
    MR = mr_phase(v, ve)
    vec = ve * C
    M_eng = M_ss = M_tr = M_rad = 0.0
    for _ in range(iters):
        M_base = M_base_fixed + M_eng + M_ss + M_tr + M_rad
        den = 1 - k * (MR - 1)
        if den <= 0:
            return None
        M2 = M_base / den                # dry mass at end of deceleration incl. decel tanks
        Mp2 = M2 * (MR - 1)
        Mstart2 = M2 * MR                # mass at start of deceleration
        Mend1 = Mstart2 / den            # end of acceleration, before dropping phase-1 tanks
        Mp1 = Mend1 * (MR - 1)
        M0 = Mend1 * MR
        Mt1 = k * Mp1
        F1 = Mp1 * vec / tb
        Pj = 0.5 * F1 * vec
        Pf = Pj / (P["eta_jet"] * f_ch)
        L_s = shadow_standoff(Pf, f_rad, P["T_shadow"])
        r_ss = 1.05 * max(geom["r_ring"] * L_s / (L_s + geom["d_ring"]), geom["r_tank"])
        # driver recirculation and its waste heat (ICF target gain G, driver efficiency, MHD/inductive recovery)
        G, eta_d, eta_rec = 500.0, 0.35, 0.70
        P_drv = Pf / G
        Q_eng = P_drv * (1 / eta_d - 1) + (P_drv / eta_d) * (1 / eta_rec - 1)
        A_rad = Q_eng / (2 * 0.85 * SIGMA * 1500.0 ** 4)
        new = (P["alpha_engine"] * Pj, math.pi * r_ss ** 2 * 600.0, truss_mass(F1, L_s)[0], A_rad * 2.0)
        if abs(sum(new) - (M_eng + M_ss + M_tr + M_rad)) < 1e-6 * M0:
            M_eng, M_ss, M_tr, M_rad = new
            break
        M_eng, M_ss, M_tr, M_rad = new
    Mp_total = Mp1 + Mp2
    w3 = 3.016 / (3.016 + 2.014 * P["D_He3_ratio"]) if fuel == "D-3He" else 0.0
    rho_mix = 1 / (w3 / P["rho_He3"] + (1 - w3) / P["rho_D2"]) if fuel == "D-3He" else P["rho_D2"]
    return dict(v=v, ve=ve, tb_yr=tb / YEAR, fuel=fuel, MR=MR, MR_total=M0 / M2, M0=M0, M_dry=M2, Mp1=Mp1, Mp2=Mp2, Mp=Mp_total,
                Mt1=Mt1, Mt2=k * Mp2, M_engine=M_eng, M_shadow=M_ss, M_truss=M_tr, M_engrad=M_rad, M_base=M_base_fixed,
                F1=F1, F2=Mp2 * vec / tb, P_jet=Pj, P_fus=Pf, L_s=L_s, r_ss=r_ss, Q_eng=Q_eng, A_engrad=A_rad, f_rad=f_rad,
                He3=Mp_total * w3, D=Mp_total * (1 - w3), V_prop=Mp_total / rho_mix, rho_prop=rho_mix,
                E_jet=0.5 * Mp_total * vec ** 2, E_fus=0.5 * Mp_total * vec ** 2 / (P["eta_jet"] * f_ch),
                a0=F1 / M0, a1=F1 / Mend1, P_jet2=0.5 * (Mp2 * vec / tb) * vec)


def trajectory(sol, dist_m, n=2000):
    """Integrate the burn phases at constant thrust (Newtonian; gamma < 1.0005 at these speeds) and the coast."""
    ve = sol["ve"] * C
    tb = sol["tb_yr"] * YEAR

    def burn(M0, Mp, F, v0, sign):
        mdot = F / ve
        dt = tb / n
        x = 0.0
        v = v0
        m = M0
        pts = []
        for i in range(n):
            a = F / m * sign
            x += v * dt + 0.5 * a * dt * dt
            v += a * dt
            m -= mdot * dt
            if i % 20 == 0:
                pts.append((i * dt, x, v))
        return x, v, pts
    M0 = sol["M0"]
    x1, v1, p1 = burn(M0, sol["Mp1"], sol["F1"], 0.0, 1)
    Mstart2 = sol["M_dry"] + sol["Mp2"]
    # deceleration thrust chosen so the burn ends at v = 0 after tb: F2 = Mp2 ve / tb
    x2, v2, p2 = burn(Mstart2, sol["Mp2"], sol["F2"], v1, -1)
    coast = dist_m - x1 - x2
    t_coast = coast / v1
    T = 2 * tb + t_coast
    series = []
    for t, x, v in p1:
        series.append((t / YEAR, x / LY, v / C))
    series.append(((tb + t_coast * 0.5) / YEAR, (x1 + coast * 0.5) / LY, v1 / C))
    for t, x, v in p2:
        series.append(((tb + t_coast + t) / YEAR, (x1 + coast + x) / LY, v / C))
    series.append((T / YEAR, dist_m / LY, max(v2, 0) / C))
    return dict(x1=x1, x2=x2, v_cruise=v1, v_end=v2, t_coast=t_coast, T=T, T_yr=T / YEAR, coast_ly=coast / LY,
                series=[[round(a, 3), round(b, 5), round(c, 6)] for a, b, c in series])


def run_compare(P, D, base):
    """PRP-01: the seven architectures, evaluated against the same closed baseline dry mass."""
    s = Sheet("PRP-01", "Propulsion architecture comparison", "Propulsion",
              "Compare seven propulsion families for a ~Mt-class crewed ship to Proxima Centauri, with acceleration and braking.")
    Mdry = base["M_dry"]
    Dm = D["dest"]["D_m"]
    s.inp("M_dry", "Closed baseline dry mass", Mdry / 1e9, "Mt", "design", "MAS-01")
    s.inp("MR_cap", "Practical total mass-ratio ceiling for comparison", 10, "-", "assumption")
    s.eq("Rocket equation (relativistic)", "v = c tanh((ve/c) ln MR) ;  with braking each phase gets sqrt(MR_total)")
    s.eq("Trip time (coast-dominated)", "T ~ D / v_cruise + t_burn")
    s.eq("Jet energy", "E = 1/2 M_p ve^2")
    s.eq("Photon sail", "F = 2 P / c  ->  P = M a c / 2")
    rows = []
    out = []
    fams = [
        ("Chemical (LOX/LH2)", 4.4e3, "Demonstrated (TRL 9)", "No: >100,000 years"),
        ("Nuclear thermal (solid core H2)", 9.0e3, "Ground-tested NERVA (TRL 6)", "No: ~100,000 years"),
        ("Nuclear electric (ion / MPD)", 1.0e5, "Ion flight-proven; MW-class TRL 3-4", "No: ~10,000 years and ~100 GWe"),
        ("Nuclear pulse (thermonuclear, Orion-class)", 0.01 * C, "Physics demonstrated; prohibited by PTBT 1963 / OST 1967 (TRL 2-3)", "Fallback: ~400-900 years"),
        ("Fusion, D-D catalysed (ICF)", 0.02 * C, "Ignition 2022 (NIF); propulsion TRL 1-2", "Possible: ~250-450 years; neutron heat severe"),
        ("Fusion, D-3He (ICF, magnetic nozzle)", 0.03 * C, "Propulsion TRL 1-2; 3He supply TRL 1", "Baseline: ~250 years"),
        ("Antimatter (beamed-core pion)", 0.33 * C, "~1e-9 g/yr produced (TRL 1)", "No: needs ~1e8 kg of antiprotons"),
        ("Laser-driven light sail", C, "Gram-scale concept (Breakthrough Starshot) TRL 2", "No: ~10^4 TW laser for decades; braking unsolved"),
    ]
    for name, ve, trl, verdict in fams:
        vec = ve / C
        if name.startswith("Laser"):
            a = 0.005
            Plaser = Mdry * a * C / 2
            v = 0.1
            T = Dm / (v * C) / YEAR
            rows.append([name, "photons", "-", "n/a (no propellant)", f"{v:.2f} c (flyby only)", f"{T:,.0f}", f"{Plaser/1e12:,.0f} TW laser", trl, verdict])
            out.append(dict(name=name, ve=1.0, v=v, T=T, trl=trl, verdict=verdict))
            continue
        if name.startswith("Antimatter"):
            v = 0.10
            MR1 = mr_phase(v, vec)
            Mp = Mdry * (MR1 ** 2 - 1)
            T = Dm / (v * C) / YEAR + 10
            rows.append([name, f"{ve/1e3:,.0f}", f"{ve/9.80665:,.0f}", f"{MR1**2:.2f}", f"{v:.2f} c", f"{T:,.0f}", f"~{Mp/2/1e9:,.1f} Mt antimatter", trl, verdict])
            out.append(dict(name=name, ve=vec, v=v, T=T, trl=trl, verdict=verdict))
            continue
        vmax = math.tanh(vec * math.log(math.sqrt(10)))
        T = Dm / (vmax * C) / YEAR
        Ej = 0.5 * Mdry * (10 - 1) * ve ** 2
        tb = 30 * YEAR
        Pj = Ej / 2 / tb
        rows.append([name, f"{ve/1e3:,.1f}", f"{ve/9.80665:,.0f}", "10", f"{vmax*C/1e3:,.1f} km/s ({vmax:.4f} c)", f"{T:,.0f}", f"{Pj/1e12:,.3g} TW jet (30-yr burns)", trl, verdict])
        out.append(dict(name=name, ve=vec, v=vmax, T=T, trl=trl, verdict=verdict))
    s.table("compare", ["Architecture", "Exhaust speed km/s", "Isp s", "MR total", "Best cruise speed", "Trip years", "Power / special need", "Readiness", "Verdict"], rows,
            f"All rows carry the same {Mdry/1e9:.2f} Mt closed dry mass and must brake at Proxima (except the light sail row).")
    sel = [
        ["Trip shorter than ~10 generations", "Only fusion and thermonuclear pulse qualify"],
        ["Must brake at destination", "Rules out laser sails (no practical braking for a Mt ship) and magnetic-sail-only braking (drag ~1 kN, see PRP-02)"],
        ["Fuel obtainable at Mt scale", "Antimatter impossible; D-3He needs outer-planet 3He mining (major development); D-D needs only seawater deuterium"],
        ["Waste heat and neutrons", "D-3He puts ~3 % of energy in neutrons vs 38 % for D-D: ~3-4x shorter shadow-shield standoff for the same jet power"],
        ["Legality", "Thermonuclear pulse propulsion violates current treaties; retained only as a documented fallback"],
    ]
    s.table("selection", ["Criterion", "Consequence"], sel)
    s.note("Chemical, nuclear-thermal and nuclear-electric rockets cannot reach Proxima within any human timescale for a Mt-class ship: the rocket equation caps cruise speed at about one exhaust speed.")
    s.note("Selected baseline: pulsed inertial-confinement fusion burning deuterium-helium-3, with a magnetic nozzle. This is NOT an existing capability. It is the least speculative architecture that can carry 1,000 people to Proxima and stop there within ~10 generations.")
    s.note("The ship's aft interface is propulsion-agnostic, so the habitat design stands whether fusion (D-3He or D-D) or a thermonuclear-pulse module is eventually fitted.")
    s.unc("Every fusion number (exhaust speed, target gain, rep-rate, nozzle efficiency) is a requirement, not a demonstrated value. NIF reached target gain ~4 (2025) at one shot per day; the engine needs gain ~500 at ~100 Hz-class rates for decades.")
    for r in ("Bond A. et al. 1978, 'Project Daedalus final report', JBIS supplement", "Dyson F.J. 1968, Physics Today 21(10), 41 'Interstellar transport'",
              "Long K.F. 2012, 'Deep Space Propulsion', Springer", "Forward R.L. 1984, J. Spacecraft 21(2), 187 (staged laser sail)",
              "Frisbee R.H. 2003, AIAA 2003-4676 'How to build an antimatter rocket for interstellar missions'",
              "Zubrin R., Andrews D. 1991, J. Spacecraft 28(2), 197 (magnetic sails)", "Abu-Shawareb H. et al. 2024, PRL 132, 065102 (NIF target gain > 1)"):
        s.ref(r)
    D["prop_compare"] = out
    return s


def solve_closed(P, M_fixed, geom, **kw):
    """solve() with the ring-to-shadow-shield distance re-closed for this scenario's tank-farm length,
    the same geometry iteration model.build applies to the baseline."""
    from .mass import ST, R_TANKFARM
    g = dict(geom)
    rt = R_TANKFARM / 3.0
    for _ in range(8):
        so = solve(P, M_fixed, geom=g, **kw)
        if so is None:
            return None
        d_new = ST["tank0"] + so["V_prop"] * 1.08 / (7 * math.pi * rt ** 2) + 30.0 - ST["ringA"]
        done = abs(d_new - g["d_ring"]) < 0.5
        g["d_ring"] = d_new
        if done:
            break
    return solve(P, M_fixed, geom=g, **kw)


def run_scenarios(P, D, base, M_fixed, geom):
    """PRP-02 / PRP-03: baseline mission, scenarios, trajectory, braking, engine standoff."""
    Dm = D["dest"]["D_m"]
    sh = []
    s = Sheet("PRP-02", "Mission scenarios and trajectory", "Propulsion",
              "Close mass, energy and trip time for the baseline and alternative propulsion scenarios.")
    s.inp("v_cruise", "Baseline cruise speed", P["v_cruise"], "c", "design", lo=0.015, hi=0.025)
    s.inp("ve", "Exhaust speed (D-3He ICF)", P["ve"], "c", "assumption", lo=0.022, hi=0.036)
    s.inp("t_burn", "Burn duration (each phase)", P["t_burn"], "yr", "design", lo=20, hi=45)
    s.inp("eta_jet", "Nozzle efficiency", P["eta_jet"], "-", "assumption", lo=0.35, hi=0.65)
    s.inp("k_tank", "Tankage fraction", P["k_tank"], "-", "assumption", lo=0.025, hi=0.06)
    s.eq("Phase mass ratio", "MR = exp(atanh(v/c) / (ve/c))")
    s.eq("Staged closure", "M_dry = M_base / (1 - k (MR-1));  M_end,1 = M_dry MR / (1 - k (MR-1));  M_0 = M_end,1 MR")
    s.eq("Thrust for burn time t_b", "F = M_p ve / t_b ;  P_jet = F ve / 2 ;  P_fus = P_jet / (eta f_ch)")
    s.eq("M0 x T optimum", "minimise exp(2v/ve) / v  ->  v* = ve / 2")
    tr = trajectory(base, Dm)
    s.res("MR_phase", "Mass ratio per phase", base["MR"], "-")
    s.res("M0", "Departure mass", base["M0"] / 1e9, "Mt")
    s.res("M_dry", "Dry mass on arrival", base["M_dry"] / 1e9, "Mt")
    s.res("Mp", "Total propellant", base["Mp"] / 1e9, "Mt")
    s.res("He3", "Helium-3 required", base["He3"] / 1e9, "Mt")
    s.res("Dfuel", "Deuterium required", base["D"] / 1e9, "Mt")
    s.res("V_prop", "Propellant volume", base["V_prop"], "m3")
    s.res("F1", "Acceleration-phase thrust", base["F1"] / 1e6, "MN")
    s.res("a0", "Initial acceleration", base["a0"] * 1000, "mm/s2")
    s.res("a1", "Acceleration at end of burn 1", base["a1"] * 1000, "mm/s2")
    s.res("P_jet", "Jet power (burn 1)", base["P_jet"] / 1e12, "TW")
    s.res("P_fus", "Fusion power (burn 1)", base["P_fus"] / 1e12, "TW")
    s.res("E_jet", "Total jet energy", base["E_jet"], "J")
    s.res("E_world", "Jet energy in years of 2024 world primary energy (6.2e20 J/yr)", base["E_jet"] / 6.2e20, "yr")
    s.res("x_burn1", "Distance covered in burn 1", tr["x1"] / LY, "ly")
    s.res("coast", "Coast distance", tr["coast_ly"], "ly")
    s.res("t_coast", "Coast duration", tr["t_coast"] / YEAR, "yr")
    s.res("T_trip", "Total trip time (Earth frame)", tr["T_yr"], "yr")
    gamma = 1 / math.sqrt(1 - base["v"] ** 2)
    s.res("dilation", "Time dilation gained over the coast", (1 - 1 / gamma) * tr["t_coast"] / 86400, "days")
    s.res("generations", "Generations born aboard (30-yr interval)", tr["T_yr"] / P["gen_interval"], "-")

    # scenario set
    scen_defs = [
        ("S1", "Fusion fast", dict(v=0.030, ve=0.030, t_burn=30, fuel="D-3He")),
        ("S2", "Fusion baseline", dict(v=P["v_cruise"], ve=P["ve"], t_burn=P["t_burn"], fuel="D-3He")),
        ("S3", "Fusion economy (M0 x T optimum)", dict(v=0.015, ve=0.030, t_burn=30, fuel="D-3He")),
        ("S4", "D-D fusion fallback (no 3He)", dict(v=0.010, ve=0.020, t_burn=40, fuel="D-D (catalysed)")),
        ("S5", "Thermonuclear pulse fallback", dict(v=0.005, ve=0.010, t_burn=40, fuel="D-D (catalysed)", f_rad=0.05)),
    ]
    scen = []
    rows = []
    for sid, name, kw in scen_defs:
        so = solve_closed(P, M_fixed, geom, **kw)
        if so is None:
            continue
        t2 = trajectory(so, Dm)
        scen.append(dict(id=sid, name=name, sol={k_: v_ for k_, v_ in so.items()}, T=t2["T_yr"], series=t2["series"]))
        rows.append([sid, name, so["fuel"], f"{so['v']:.3f}", f"{so['ve']:.3f}", round(so["MR"] ** 2, 2), round(so["M0"] / 1e9, 2), round(so["Mp"] / 1e9, 2),
                     round(so["He3"] / 1e9, 2), round(so["P_jet"] / 1e12, 1), round(so["L_s"] / 1000, 2), round(t2["T_yr"])])
    s.table("scenarios", ["ID", "Scenario", "Fuel", "Cruise (c)", "ve (c)", "MR total", "M0 (Mt)", "Propellant (Mt)", "3He (Mt)", "Jet power (TW)", "Standoff (km)", "Trip (yr)"], rows)
    s.note(f"Baseline: accelerate for {base['tb_yr']:.0f} years to {base['v']:.3f} c, coast {tr['t_coast']/YEAR:.0f} years, decelerate for {base['tb_yr']:.0f} years. Arrival after {tr['T_yr']:.0f} years, about {tr['T_yr']/P['gen_interval']:.1f} generations.")
    s.note(f"The ship leaves with {base['M0']/1e9:.2f} Mt and arrives with {base['M_dry']/1e9:.2f} Mt; {base['Mp']/1e9:.2f} Mt of fusion fuel is burned, releasing {base['E_jet']:.2e} J of jet energy, about {base['E_jet']/6.2e20:,.0f} years of today's world primary energy use.")
    s.note("Why 0.02 c and not the M0 x T optimum (v = ve/2 = 0.015 c): the optimum ignores that closed-ecosystem, institutional and component-wear risks grow faster than linearly with time. 0.02 c costs ~40 % more departure mass and saves ~80 years (~3 generations).")
    s.note(f"Acceleration never exceeds {base['a1']*1000:.1f} mm/s2 (~{base['a1']/9.80665*1000:.2f} milli-g): the axial load tilts the apparent floor by {math.degrees(math.atan(base['a1']/9.80665)):.3f} deg, imperceptible to the crew.")
    s.note("Braking: a magnetic sail (100 km loop) at 0.02 c in a 0.1 /cm3 medium gives ~1-2 kN of drag, ~10^-6 of the deceleration needed for this mass; braking must be propulsive.")
    s.note(f"Relativity is a small correction at {base['v']:.2f} c (gamma = {gamma:.5f}, {((1-1/gamma)*tr['t_coast']/86400):.0f} days of time dilation over the coast), but energy grows with v^2: 0.1 c would need 25x the baseline jet energy and a mass ratio ~{mr_phase(0.1, P['ve'])**2:,.0f}.")
    s.unc("Trip time is most sensitive to cruise speed and exhaust speed; see the sensitivity study (MAS-02).")
    sh.append(s)

    # navigation / targeting facts
    nav = Sheet("PRP-04", "Navigation and targeting", "Propulsion", "Aim for where Proxima will be, and navigate across 4 light-years.")
    mu = 3.853            # arcsec/yr proper motion (Gaia DR3 ~3.85)
    vr = -22.2            # km/s radial velocity
    d_pc = D["dest"]["d_ly"] / 3.26156
    vt = 4.74047 * mu * d_pc
    Tt = tr["T_yr"]
    lateral = vt * 1e3 * Tt * YEAR / AU
    radial = vr * 1e3 * Tt * YEAR / AU
    nav.inp("mu", "Proxima proper motion", mu, "arcsec/yr", "data", "Gaia DR3")
    nav.inp("vr", "Proxima radial velocity", vr, "km/s", "data", "Kervella et al. 2017")
    nav.eq("Transverse velocity", "v_t = 4.74 mu d_pc  (km/s)")
    nav.res("vt", "Proxima transverse velocity", vt, "km/s")
    nav.res("v_rel", "Velocity to match at arrival", math.hypot(vt, vr), "km/s")
    nav.res("lateral", "Proxima's sideways drift during the trip", lateral, "AU")
    nav.res("radial", "Change in Proxima's distance during the trip", radial, "AU")
    nav.res("dist_err", "Distance uncertainty from Gaia parallax (+/-0.05 mas)", D["dest"]["d_ly"] * 0.05 / 768.07 * LY / AU, "AU")
    nav.table("nav", ["Phase", "Method", "Accuracy"], [
        ["Departure", "Deep Space Network ranging + optical navigation", "km"],
        ["Cruise", "Star trackers + parallax of nearby stars + X-ray pulsar timing (XNAV)", "~1,000-10,000 km"],
        ["Approach (last ~0.1 ly)", "Ship's 10 m telescope resolves Proxima b (1.7 arcsec at 6,000 AU); engine gimbal steers during the 30-yr braking burn", "Planetary-orbit insertion"],
        ["Earth link", "1 MW-class optical transmitter, 10 m aperture; 4.25-yr one-way delay", "Kbit/s-class at Proxima (est.)"],
    ])
    nav.note(f"Over {Tt:.0f} years Proxima moves ~{lateral:,.0f} AU sideways and ~{abs(radial):,.0f} AU closer, so the ship aims at its future position; the {math.hypot(vt,vr):.0f} km/s velocity match is under 0.6 % of the braking delta-v.")
    sh.append(nav)

    # engine standoff and heat
    e = Sheet("PRP-03", "Fusion engine: standoff, shadow shield and waste heat", "Propulsion",
              "Size the distance between the engine and everything it must not cook, and the engine's heat rejection.")
    e.inp("f_waste_rad", "Isotropic waste radiation (n + X-ray) fraction", base["f_rad"], "-", "assumption", lo=0.08, hi=0.25)
    e.inp("T_shadow", "Shadow-shield face temperature", P["T_shadow"], "K", "design", lo=1700, hi=2300)
    e.inp("G", "ICF target gain required", 500, "-", "assumption", "NIF achieved ~4 by 2025")
    e.inp("eta_driver", "Driver efficiency", 0.35, "-", "assumption")
    e.eq("Standoff", "L = sqrt(f_rad P_fus / (4 pi eps sigma T^4))")
    e.eq("Shield radius", "r_ss = 1.05 max(r_ring L / (L + d_ring), r_tank)")
    e.eq("Driver waste heat", "Q = (P_fus/G)(1/eta_d - 1) + (P_fus/G/eta_d)(1/eta_rec - 1)")
    e.eq("Engine radiator (1,500 K liquid-droplet, two-sided)", "A = Q / (2 eps sigma T^4)")
    e.res("L_s", "Engine-to-shadow-shield standoff", base["L_s"], "m")
    e.res("r_ss", "Shadow-shield radius", base["r_ss"], "m")
    e.res("M_shadow", "Shadow-shield mass (600 kg/m2: C-C face, LiH, W)", base["M_shadow"] / 1e6, "kt")
    e.res("Q_shadow", "Heat re-radiated by the shadow shield", 0.85 * SIGMA * P["T_shadow"] ** 4 * math.pi * base["r_ss"] ** 2 / 1e9, "GW")
    e.res("M_truss", "Standoff truss mass", base["M_truss"] / 1e6, "kt")
    e.res("Q_eng", "Engine driver waste heat", base["Q_eng"] / 1e12, "TW")
    e.res("A_engrad", "Engine radiator area", base["A_engrad"] / 1e6, "km2")
    e.res("M_engrad", "Engine radiator mass (2 kg/m2)", base["M_engrad"] / 1e6, "kt")
    e.res("M_engine", "Engine mass (alpha x P_jet)", base["M_engine"] / 1e6, "kt")
    e.note(f"The engine radiates {base['f_rad']*base['P_fus']/1e12:.0f} TW of neutrons and X-rays in every direction. At {P['T_shadow']:.0f} K a carbon-carbon face can re-radiate {0.85*SIGMA*P['T_shadow']**4/1e3:.0f} kW/m2, which fixes the shadow shield {base['L_s']/1000:.2f} km ahead of the engine. Everything else (tanks, power section, rings) sits in its shadow.")
    e.note(f"Driver recirculation is the hidden heat problem: even at target gain 500 the drivers and energy recovery reject {base['Q_eng']/1e12:.1f} TW, which needs {base['A_engrad']/1e6:.1f} km2 of 1,500 K liquid-droplet radiators along the standoff truss.")
    e.note("These two numbers, not the rocket equation, set the ship's length. D-D fuel would raise the waste-radiation fraction from ~0.15 to ~0.45 and lengthen the standoff by ~1.7x.")
    e.unc("Neutron and bremsstrahlung fractions, target gain and driver efficiency are each uncertain by factors of 2-3: this is the least mature subsystem on the ship.")
    sh.append(e)

    D["prop"] = dict(base=base, traj=tr, scenarios=scen, nav=dict(vt=vt, lateral=lateral, radial=radial))
    return sh
