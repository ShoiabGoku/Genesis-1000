"""Radiation protection: GCR dose-depth model, shield sizing per ring, materials trade, layer build-up."""
import math
from .core import Sheet, torus_shell_volume, torus_area

# relative shielding effectiveness per g/cm2 at depth, water = 1 (ordering from HZETRN studies: Slaba et al. 2017; Wilson et al.)
MATERIALS = [
    ("Liquid hydrogen", 70.8, 2.2, "Best per mass, but boils off; ~14x water's volume"),
    ("Polyethylene (HDPE)", 950, 1.10, "Very good; structural liner; ages under radiation; flammable"),
    ("Lithium hydride", 780, 1.15, "Excellent; reacts with water; brittle"),
    ("Water", 1000, 1.00, "Good; doubles as reservoir and thermal mass; self-healing; recyclable"),
    ("CFRP / graphite", 1600, 0.92, "Moderate; structural"),
    ("Aluminium", 2700, 0.72, "Poor at depth (fragment and neutron production)"),
    ("Regolith / rock", 1800, 0.68, "Poor per mass; only sensible if mined locally"),
]


def dose(x, P):
    """GCR effective dose rate (Sv/yr) behind x g/cm2 of water-equivalent shielding."""
    return P["H_free"] * (P["f_fast"] * math.exp(-x / P["lam_fast"]) + (1 - P["f_fast"]) * math.exp(-x / P["lam_deep"]))


def x_for(target_Sv, P):
    lo, hi = 0.0, 5000.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if dose(mid, P) > target_Sv:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def shield_build(sigma_req, P, Rc):
    """Layer build-up outward from the pressure hull. Returns radii (m), masses (kg)."""
    r0 = P["r_hull"]
    hull_t = 0.30                    # skin + frames envelope
    hull_sig = 3.4                   # g/cm2 (12 mm Al 2219 equivalent incl. frames)
    hdpe_t = P["hdpe_t"]
    hdpe_sig = hdpe_t * 95.0         # g/cm2
    wall_sig = 2.3                   # 8 mm Al outer tank wall
    mli_sig = 1.0                    # MLI + Whipple bumper
    water_sig = max(sigma_req - hull_sig - hdpe_sig - wall_sig - mli_sig, 0.0)
    t_w = water_sig / 100.0          # m of water
    r_hdpe0 = r0 + hull_t
    r_w0 = r_hdpe0 + hdpe_t
    r_w1 = r_w0 + t_w
    r_wall = r_w1 + 0.04
    r_out = r_wall + 0.30            # Whipple standoff + bumper
    m_hdpe = torus_shell_volume(Rc, r_hdpe0, r_w0) * 950
    m_water = torus_shell_volume(Rc, r_w0, r_w1) * 1000
    m_wall = torus_shell_volume(Rc, r_w1, r_wall) * 2840 * 0.20      # 8 mm wall in a 40 mm envelope incl. stiffeners
    m_mli = torus_area(Rc, r_out) * 2.0 + torus_area(Rc, r_out) * 0.5 * 5.4   # MLI 2 kg/m2 + Al bumper 2 mm on the forward half
    return dict(r_hull=r0, r_hdpe0=r_hdpe0, r_w0=r_w0, r_w1=r_w1, r_wall=r_wall, r_out=r_out, t_w=t_w, sigma=sigma_req,
                m_hdpe=m_hdpe, m_water=m_water, m_wall=m_wall, m_mli=m_mli,
                m_total=m_hdpe + m_water + m_wall + m_mli,
                layers=[("Pressure hull (Al 2219 + frames)", hull_sig), ("HDPE liner", hdpe_sig), ("Water", water_sig),
                        ("Outer tank wall", wall_sig), ("MLI + Whipple bumper", mli_sig)])


def run(P, D):
    s = Sheet("RAD-01", "Galactic cosmic radiation shielding", "Radiation",
              "Size the passive shield of each ring for its dose target and quantify mass and limits.")
    Hf = s.inp("H_free", "Unshielded interstellar GCR effective dose", P["H_free"], "Sv/yr", "assumption", "MSL/RAD; solar-min models", 0.7, 1.3)
    s.inp("f_fast", "Fast-attenuating fraction", P["f_fast"], "-", "assumption")
    s.inp("lam_fast", "Fast attenuation length", P["lam_fast"], "g/cm2", "assumption")
    s.inp("lam_deep", "Deep (cascade) attenuation length", P["lam_deep"], "g/cm2", "assumption", lo=110, hi=170)
    cred = s.inp("internal_credit", "Internal self-shielding credit", P["internal_credit"], "g/cm2", "assumption")
    th = s.inp("dose_hab", "Residential-ring dose target", P["dose_hab"], "mSv/yr", "requirement", lo=3, hi=10)
    ta = s.inp("dose_ag", "Agricultural-ring dose target", P["dose_ag"], "mSv/yr", "design")
    s.eq("Dose-depth model", "H(x) = H_0 [f e^(-x/lambda_f) + (1-f) e^(-x/lambda_d)]   (x in g/cm2 water-equivalent)")
    s.eq("Required areal density", "solve H(x_req) = H_target ;  shield sigma = x_req - internal credit")
    s.eq("Water layer", "t_w = (sigma - hull - HDPE - wall - MLI) / (100 g/cm2 per m)")
    s.eq("Shield mass (Pappus)", "M = rho 2 pi^2 R_c (r_o^2 - r_i^2)")
    s.asm("Shielding is evaluated as isotropic GCR through the full torus wall; spoke penetrations get local plugs.")
    s.asm("No credit is taken for HDPE's ~10 % advantage over water (conservative).")

    calib = [
        ["Free space", 0, round(dose(0, P) * 1000), "~800-1,000 (solar min, models); MSL/RAD cruise 660 near solar max", "Assumption anchor"],
        ["Thin spacecraft wall", 20, round(dose(20, P) * 1000), "HZETRN: 30-40 % reduction by 20 g/cm2 of H-rich material", f"{(1-dose(20,P)/dose(0,P))*100:.0f} % reduction"],
        ["Airliner, 11 km", 230, round(dose(230, P) * 1000, 1), "~50-70 mSv/yr at high latitude, solar min", "Model ~1.5x high (conservative)"],
        ["Sea level", 1033, round(dose(1033, P) * 1000, 2), "~0.3-0.4 mSv/yr cosmic component", "Good agreement"],
    ]
    s.table("calibration", ["Case", "Depth g/cm2", "Model mSv/yr", "Observed / literature", "Comment"], calib)

    Rc = D["hab"]["Rc"]
    xh = x_for(th / 1000, P)
    xa_min = x_for(ta / 1000, P)
    bh = shield_build(xh - cred, P, Rc)
    ba_min = shield_build(xa_min - cred, P, Rc)
    if P["balance_rings"]:
        # equal-mass counter-rotating rings: the agricultural shield is raised to the residential build
        xa, ba = xh, dict(bh)
        s.asm("Counter-rotating rings must carry equal angular momentum (I omega). The agricultural ring therefore gets the residential shield, "
              f"{(bh['m_total']-ba_min['m_total'])/1e9:.2f} Mt more than its own {ta:.0f} mSv/yr target needs; in exchange it is a full-standard refuge for the whole population.")
        s.res("M_ag_min", "Agricultural shield if sized only for its own dose target", ba_min["m_total"] / 1e9, "Mt")
        s.res("M_balance", "Extra shield carried for angular-momentum balance", (bh["m_total"] - ba_min["m_total"]) / 1e9, "Mt")
    else:
        xa, ba = xa_min, ba_min
    s.res("x_hab", "Total water-equivalent depth for residential target", xh, "g/cm2")
    s.res("sig_hab", "Residential shield areal density", bh["sigma"], "g/cm2")
    s.res("tw_hab", "Residential water layer thickness", bh["t_w"], "m")
    s.res("rout_hab", "Residential ring outer radius (tube)", bh["r_out"], "m")
    s.res("M_hab", "Residential shield mass", bh["m_total"] / 1e9, "Mt")
    s.res("x_ag", "Total depth for agricultural target", xa, "g/cm2")
    s.res("sig_ag", "Agricultural shield areal density", ba["sigma"], "g/cm2")
    s.res("tw_ag", "Agricultural water layer thickness", ba["t_w"], "m")
    s.res("rout_ag", "Agricultural ring outer radius (tube)", ba["r_out"], "m")
    s.res("M_ag", "Agricultural shield mass", ba["m_total"] / 1e9, "Mt")
    s.res("M_shield", "Total radiation shield mass", (bh["m_total"] + ba["m_total"]) / 1e9, "Mt")
    s.res("water_shield", "Water held in shields (strategic reservoir)", (bh["m_water"] + ba["m_water"]) / 1e9, "Mt")

    # marginal mass of dose
    b6 = shield_build(x_for((th + 1) / 1000, P) - cred, P, Rc)
    dM = (bh["m_total"] - b6["m_total"]) / 1e6
    s.res("dM_dDose", "Shield mass saved per +1 mSv/yr relaxation (residential)", dM, "kt per mSv/yr")

    mats = []
    for name, rho, eff, note in MATERIALS:
        sig = bh["sigma"] / eff
        t = sig * 10 / rho                    # g/cm2 -> kg/m2 = x10; / rho -> m
        m = torus_shell_volume(Rc, P["r_hull"] + 0.3, P["r_hull"] + 0.3 + t) * rho / 1e9
        mats.append([name, rho, eff, round(sig), round(t, 2), round(m, 3), note])
    s.table("materials", ["Material", "Density kg/m3", "Effectiveness vs water", "Areal density needed g/cm2", "Thickness m", "Mass Mt (residential ring)", "Notes"], mats)

    zones = [
        ["Residential, school, medical, nursery", round(xh), th, "Continuous"],
        ["Agricultural ring", round(xa), round(dose(xa, P) * 1000, 1), "~2 h/day typical worker"],
        ["Seed, gamete and data vault (core)", 1000, round(dose(1000 + 0, P) * 1000, 2), "Unoccupied"],
        ["Core workshops (microgravity)", 350, round(dose(350, P) * 1000, 1), "Shift-limited: 4 h/day max"],
        ["Spoke elevators", 250, round(dose(250, P) * 1000), "Minutes per day"],
        ["EVA (suit only)", 1, round(dose(1, P) * 1000), "Hours per year; ~2.7 mSv per day outside"],
    ]
    s.table("zones", ["Zone", "Depth g/cm2", "Dose rate mSv/yr", "Occupancy"], zones)

    worker = 22 / 24 * th + 2 / 24 * dose(xa, P) * 1000
    s.res("worker_dose", "Typical adult annual dose (22 h residential + 2 h agricultural)", worker, "mSv/yr")
    s.res("lifetime", "Lifetime dose over 80 years", worker * 80 / 1000, "Sv")
    s.res("risk", "Excess lifetime cancer mortality (ICRP 5.5 %/Sv, LNT)", worker * 80 / 1000 * 5.5, "%")

    s.note(f"Holding the residential ring to {th:.0f} mSv/yr needs {xh:.0f} g/cm2 total ({bh['sigma']:.0f} g/cm2 of shield, i.e. {bh['t_w']:.2f} m of water behind a 0.3 m HDPE liner): {bh['m_total']/1e9:.2f} Mt for the ring.")
    s.note(f"The agricultural ring's own {ta:.0f} mSv/yr target would need only {ba_min['sigma']:.0f} g/cm2 ({ba_min['m_total']/1e9:.2f} Mt); it carries {ba['sigma']:.0f} g/cm2 so the rings balance. The two shields total {(bh['m_total']+ba['m_total'])/1e9:.2f} Mt, the largest single item of the ship's dry mass.")
    s.note("Why so thick: GCR nuclei reach tens of GeV per nucleon. Thin shields barely help, and in aluminium the fragments and neutrons they produce can even raise the dose. Only depth comparable to Earth's atmosphere (1,033 g/cm2) restores near-terrestrial levels.")
    s.note("Solar particle events (near the Sun and Proxima's flares) are stopped by the first ~30-60 g/cm2, so the whole habitat is a storm shelter; no separate storm shelter is needed in the rings.")
    s.note(f"Each 1 mSv/yr of extra allowed dose in the residential ring saves ~{dM:,.0f} kt of shield, and therefore ~{dM*2.8:,.0f} kt of propellant at the baseline mass ratio.")
    s.note("Active magnetic shielding is not baselined: deflecting GeV protons needs ~10-20 T.m of bending power around a 470 m ring; large superconducting systems carry quench, mass and centuries-maintenance risk (TRL 2-3).")
    s.unc("The deep attenuation length (110-170 g/cm2) and the free-space dose (0.7-1.3 Sv/yr) together change the required shield by roughly +/-20 %; see sensitivity study.")
    s.unc("Biological effectiveness of chronic low-dose HZE exposure over a lifetime (and in utero) is uncertain; dose targets follow terrestrial high-background experience, not space-agency career limits.")
    for r in ("Zeitlin C. et al. 2013, Science 340, 1080 (MSL/RAD cruise dose)", "Slaba T. et al. 2017, Life Sci. Space Res. 12 (shielding materials)",
              "Wilson J.W. et al. 1997, NASA TP-3682 (shielding strategies)", "NASA SP-413 (1977) Space Settlements: 4.5 t/m2 shield for 0.5 rem/yr",
              "ICRP Publication 103 (2007)", "Ghiassi-nejad M. et al. 2002, Health Phys. 82 (Ramsar high-background area)"):
        s.ref(r)

    curve = [[x, round(dose(x, P) * 1000, 3)] for x in range(0, 1201, 10)]
    D["rad"] = dict(x_hab=xh, x_ag=xa, hab=bh, ag=ba, M_shield=bh["m_total"] + ba["m_total"], curve=curve, worker=worker,
                    dM_dDose=dM, water=bh["m_water"] + ba["m_water"])
    return [s]
