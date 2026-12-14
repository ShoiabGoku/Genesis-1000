"""The full GENESIS-1000 model: runs every subsystem in dependency order and closes the mass loop.

Order: destination -> population -> gravity -> agriculture -> habitat -> life support -> radiation ->
power and thermal -> structure -> fixed dry mass -> propulsion <-> layout iteration -> mass budget ->
propulsion comparison and scenarios -> structure re-run with the real thrust -> programme sheets.
"""
import math
import copy
from .params import P_META
from . import destination, population, gravity, agriculture, habitat, lifesupport, radiation, power_thermal
from . import structure, propulsion, mass, programme, fe
from .core import Sheet, YEAR

R_SPINE = 8.0      # m, outer radius of the spine truss envelope (pressurised transit tube 4 m radius inside)


def base_params(over=None):
    P = {k: v["v"] for k, v in P_META.items()}
    if over:
        P.update(over)
    return P


def build(P, verbose=False):
    D = {}
    sheets = []
    sheets += destination.run(P, D)
    sheets += population.run(P, D)
    sheets += gravity.run(P, D)
    sheets += agriculture.run(P, D)
    sheets += habitat.run(P, D)
    sheets += lifesupport.run(P, D)
    sheets += radiation.run(P, D)
    sheets += power_thermal.run(P, D)
    structure.run(P, D, 0.007, 0.0)          # first pass: ring masses (independent of thrust)
    items = mass.fixed_items(P, D)
    M_fixed = sum(it[4] for it in items)

    r_ring = D["hab"]["Rc"] + D["rad"]["hab"]["r_out"]
    geom = dict(r_ring=r_ring, d_ring=1200.0, r_tank=mass.R_TANKFARM)
    sol = None
    for it in range(6):
        sol = propulsion.solve(P, M_fixed, geom=geom)
        if sol is None:
            raise RuntimeError("propulsion closure failed (mass ratio too high for tankage fraction)")
        lay = mass.layout(P, D, sol)
        d_new = lay["d_ring"]
        if abs(d_new - geom["d_ring"]) < 0.5:
            geom["d_ring"] = d_new
            break
        geom["d_ring"] = d_new
    sol = propulsion.solve(P, M_fixed, geom=geom)
    D["layout"] = mass.layout(P, D, sol)
    D["geom_iter"] = dict(r_ring=r_ring, d_ring=geom["d_ring"], iterations=it + 1)
    sheets.append(mass.budget_sheet(P, D, sol, items))
    sheets.append(propulsion.run_compare(P, D, sol))
    sheets += propulsion.run_scenarios(P, D, sol, M_fixed, geom)
    sheets += structure.run(P, D, sol["a1"], sol["F1"])
    sheets.append(fe.run(P, D))
    T = D["prop"]["traj"]["T_yr"]
    sheets.append(programme.config_trade(P, D))
    sheets.append(programme.maintenance(P, D, T))
    sheets.append(programme.arrival(P, D))
    sheets.append(programme.timeline(P, D, T))
    sheets.append(programme.risks(P, D))
    sheets.append(programme.decisions(P, D))
    sheets.append(programme.readiness(P, D))
    D["geometry"] = geometry(P, D)
    D["summary"] = summary(P, D)
    return D, sheets


def summary(P, D):
    b = D["prop"]["base"]
    tr = D["prop"]["traj"]
    lay = D["layout"]
    return dict(
        pop=P["pop_nominal"], R=D["grav"]["R"], rpm=D["grav"]["rpm"], g=P["g_deck1"],
        M0=b["M0"], M_dry=b["M_dry"], Mp=b["Mp"], He3=b["He3"], T_trip=tr["T_yr"], v=b["v"], ve=b["ve"], t_burn=b["tb_yr"],
        L=lay["L_total"], D_ring=2 * lay["r_ring_out"], P_avg=D["power"]["P_avg"], P_jet=b["P_jet"],
        dose=P["dose_hab"], sigma=D["rad"]["hab"]["sigma"], M_shield=D["rad"]["M_shield"], gens=tr["T_yr"] / P["gen_interval"],
        Ne=D["pop"]["Ne"], A_crop=D["ag"]["F"], kcal=D["food"]["E_pc"], L_s=b["L_s"],
    )


def geometry(P, D):
    """Every visible component with its true dimensions (m). The 3D model and the drawings read only this."""
    lay = D["layout"]
    st = lay["stations"]
    hab = D["hab"]
    Rc = hab["Rc"]
    rings = []
    for key, x, spin, name in (("hab", st["ringH"], 1, "Residential ring (Ring H)"), ("ag", st["ringA"], -1, "Agricultural ring (Ring A)")):
        sh = D["rad"][key]
        rings.append(dict(
            id=key, name=name, x=x, spin=spin, Rc=Rc, r_hull=sh["r_hull"], r_hdpe0=sh["r_hdpe0"], r_w0=sh["r_w0"], r_w1=sh["r_w1"],
            r_wall=sh["r_wall"], r_out=sh["r_out"], t_w=sh["t_w"],
            decks=[dict(deck=d["deck"], R=d["R"], d=d["d"], w=d["w"]) for d in hab["decks"]],
            n_sectors=P["n_sectors"], n_spokes=P["n_spokes"], spoke_d=P["spoke_d"], hub_r=P["hub_r"], hub_len=P["hub_len"],
            rad_frac=D["thermal"][key]["frac"],
        ))
    pw = D["power"]
    comps = [
        dict(id="fwd_shield", name="Forward erosion shield", kind="disc", x0=st["fwd_shield"], x1=st["fwd_shield"] + 4, r=R_FWD_SHIELD),
        dict(id="fwd", name="Forward section: command and navigation", kind="cyl", x0=st["fwd0"], x1=st["fwd1"], r=mass.R_FWD),
        dict(id="spine", name="Central spine", kind="cyl", x0=st["fwd1"], x1=st["tank0"], r=R_SPINE),
        dict(id="core", name="Core module: workshops, vault, stores", kind="cyl", x0=st["core0"], x1=st["core1"], r=mass.R_CORE),
        dict(id="power", name="Power section: fission reactors and Brayton units", kind="cyl", x0=st["pwr0"], x1=st["pwr1"], r=20.0),
        dict(id="tankfarm", name="Propellant tank farm (7 tanks)", kind="tanks", x0=st["tank0"], x1=st["tank1"], r=lay["r_tankfarm"], r_tank=lay["r_tank"],
             n=lay["n_tanks"], split=st["tank_split"]),
        dict(id="shadow", name="Shadow shield", kind="disc", x0=st["shadow"] - 3, x1=st["shadow"], r=lay["r_ss"]),
        dict(id="truss", name="Standoff truss", kind="truss", x0=st["shadow"], x1=st["engine"], r=15.0),
        dict(id="engrad", name="Engine liquid-droplet radiators", kind="panels", x0=st["shadow"] + 0.1 * lay["L_s"], x1=st["shadow"] + 0.9 * lay["L_s"],
             w=lay["rad_w"], n=4),
        dict(id="engine", name="D-3He fusion engine and magnetic nozzle", kind="engine", x0=st["engine"], x1=st["end"], r=lay["D_nozzle"] / 2),
        dict(id="reactor_rad", name="Brayton radiator fins (4)", kind="fins", x0=st["pwr0"] + 20, x1=st["pwr0"] + 20 + lay["fin_len"], w=lay["fin_w"], n=4),
    ]
    return dict(rings=rings, comps=comps, stations=st, L_total=lay["L_total"], r_spine=R_SPINE,
                n_reactors=pw["n_inst"], reactor_unit=pw["unit"])


R_FWD_SHIELD = 30.0


def sensitivity(P0, keys=None):
    """MAS-02: one-at-a-time sensitivity of departure mass, dry mass and trip time to every ranged parameter."""
    base, _ = build(dict(P0, _fast=True))
    b0 = (base["prop"]["base"]["M0"], base["prop"]["base"]["M_dry"], base["prop"]["traj"]["T_yr"])
    rows = []
    keys = keys or [k for k, v in P_META.items() if v.get("lo") is not None and v.get("hi") is not None]
    out = []
    for k in keys:
        meta = P_META[k]
        res = []
        for val in (meta["lo"], meta["hi"]):
            P = dict(P0, _fast=True)
            P[k] = val
            try:
                Dk, _ = build(P)
                res.append((Dk["prop"]["base"]["M0"], Dk["prop"]["base"]["M_dry"], Dk["prop"]["traj"]["T_yr"]))
            except Exception as e:      # closure failure counts as infeasible
                res.append((float("nan"), float("nan"), float("nan")))
        swing = abs(res[1][0] - res[0][0]) if not any(math.isnan(x[0]) for x in res) else float("inf")
        out.append(dict(key=k, label=meta.get("label") or k, unit=meta["unit"], v=meta["v"], lo=meta["lo"], hi=meta["hi"],
                        M0_lo=res[0][0], M0_hi=res[1][0], Md_lo=res[0][1], Md_hi=res[1][1], T_lo=res[0][2], T_hi=res[1][2], swing=swing))
    out.sort(key=lambda r: -r["swing"] if math.isfinite(r["swing"]) else -1e30)
    s = Sheet("MAS-02", "Sensitivity of mass and trip time", "Spacecraft architecture",
              "Show which assumptions move departure mass and trip time most (one parameter at a time, low and high values).")
    for r in out:
        s.inp(r["key"], r["label"], r["v"], r["unit"], P_META[r["key"]].get("kind", "assumption"), P_META[r["key"]].get("src", ""), r["lo"], r["hi"])
    s.eq("Method", "rebuild the whole model with each parameter at its low and high value; all others at baseline")
    s.res("M0_base", "Baseline departure mass", b0[0] / 1e9, "Mt")
    s.res("Md_base", "Baseline dry mass", b0[1] / 1e9, "Mt")
    s.res("T_base", "Baseline trip time", b0[2], "yr")
    for r in out:
        rows.append([r["label"], r["unit"], r["lo"], r["v"], r["hi"], f"{r['M0_lo']/1e9:.2f}", f"{r['M0_hi']/1e9:.2f}",
                     f"{r['Md_lo']/1e9:.2f}", f"{r['Md_hi']/1e9:.2f}", f"{r['T_lo']:.0f}", f"{r['T_hi']:.0f}"])
    s.table("tornado", ["Parameter", "Unit", "Low", "Baseline", "High", "M0 at low (Mt)", "M0 at high (Mt)", "Dry at low (Mt)", "Dry at high (Mt)",
                        "Trip at low (yr)", "Trip at high (yr)"], rows)
    top = [r for r in out[:4]]
    s.note("Largest drivers of departure mass: " + "; ".join(f"{r['label']} ({r['M0_lo']/1e9:.1f}-{r['M0_hi']/1e9:.1f} Mt)" for r in top) + ".")
    s.note("Exhaust speed and cruise speed act through the exponential rocket equation; the dose model and dose target act through the shield, which is most of the dry mass.")
    s.unc("One-at-a-time ranges understate combined uncertainty; a joint Monte Carlo is a Phase-9 task.")
    return s, out, b0
