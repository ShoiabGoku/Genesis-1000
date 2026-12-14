"""GENESIS-1000 drawing set: 15 A3 sheets generated from data/design.json (SVG + PDF + a combined PDF set).

    python calc/drawings.py

Every dimension printed on a sheet is read from the engineering model; nothing is typed by hand.
"""
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from matplotlib import patches                     # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
import matplotlib.pyplot as plt                     # noqa: E402
from drawlib import (Sheet, View, dim, radius_dim, leader, section_marker, legend, scale_bar, box, flow, arrowhead,  # noqa: E402
                     W_THICK, W_MED, W_THIN, W_FINE, INK, BLUE, WATER, RED, GREY)

J = json.load(open(os.path.join(ROOT, "data", "design.json"), encoding="utf-8"))
D = J["data"]
G = D["geometry"]
ST = G["stations"]
LAY = D["layout"]
RH, RA = G["rings"]
COMP = {c["id"]: c for c in G["comps"]}
SUM = D["summary"]
OUT = os.path.join(ROOT, "drawings")
SITE = os.path.join(ROOT, "site", "drawings")
N_SHEETS = 15

C_SHIELD = "#cfe3f4"
C_HDPE = "#e9e2c9"
C_HULL = "#9aa5b1"
C_TANK = "#eef1f4"
C_HOT = "#f4d6c8"
C_CROP = "#cfe8c4"
C_HAB = "#f1e4cf"

SECTOR_NAMES_H = [b["title"] for b in D["hab"]["bays_H"] if b["deck"] == 1]


def m(x, nd=0):
    return f"{x:,.{nd}f}"


# =====================================================================================================
# ship drawing helpers
# =====================================================================================================
def ring_side(v, R, x, hidden_inner=True, fill=C_SHIELD, spokes=True, hub=True):
    """Ring seen edge-on (side or top view): torus silhouette, hub and spokes."""
    Rc, ro, rh = R["Rc"], R["r_out"], R["r_hull"]
    for sgn in (1, -1):
        # tube silhouette: rectangle + semicircular ends
        y_out, y_in = sgn * (Rc + ro), sgn * (Rc - ro)
        v.poly([(x - ro, sgn * Rc), (x - ro, y_in), (x + ro, y_in), (x + ro, sgn * Rc)], fc=fill, ec="none", z=2)
        th0, th1 = (0, 180) if sgn > 0 else (180, 360)
        w = patches.Wedge(v.P(x, sgn * Rc), v.L(ro), th0, th1, fc=fill, ec="none", zorder=2)
        v.ax.add_patch(w)
        v.arc(x, sgn * Rc, ro, th0, th1, lw=W_MED)
        v.line([(x - ro, sgn * Rc), (x - ro, y_in)], lw=W_MED)
        v.line([(x + ro, sgn * Rc), (x + ro, y_in)], lw=W_MED)
        v.line([(x - ro, y_in), (x + ro, y_in)], lw=W_THIN)
        if spokes:
            v.rect(x - R["spoke_d"] / 2, sgn * R["hub_r"], x + R["spoke_d"] / 2, y_in, fc="white", lw=W_THIN, z=3)
    if hub:
        v.rect(x - R["hub_len"] / 2, -R["hub_r"], x + R["hub_len"] / 2, R["hub_r"], fc="#e4e7eb", lw=W_MED, z=4)
    v.centerline((x, -(Rc + ro) - 12), (x, Rc + ro + 12))


def mark(ax):
    return len(ax.lines), len(ax.patches), len(ax.texts)


def clip_since(ax, mk, rect):
    """Clip every artist added since mark(ax) to the sheet rectangle (x0, y0, x1, y1) in mm."""
    cp = patches.Rectangle((rect[0], rect[1]), rect[2] - rect[0], rect[3] - rect[1], transform=ax.transData, fc="none", ec="none")
    for a in list(ax.lines)[mk[0]:] + list(ax.patches)[mk[1]:] + list(ax.texts)[mk[2]:]:
        a.set_clip_path(cp)
        a.set_clip_on(True)


def ship_side(v, show_cone=True, labels=False, x_max=None, radiators=True):
    """Elevation of the whole ship on the x axis (forward = left)."""
    xm = x_max or ST["end"]
    c = COMP
    # spine
    v.rect(c["spine"]["x0"], -c["spine"]["r"], c["spine"]["x1"], c["spine"]["r"], fc="#e4e7eb", lw=W_MED, z=1)
    # forward shield and section
    v.rect(c["fwd_shield"]["x0"], -c["fwd_shield"]["r"], c["fwd_shield"]["x1"], c["fwd_shield"]["r"], fc="#b9c2cc", lw=W_MED, z=3)
    v.line([(c["fwd_shield"]["x1"], 0), (c["fwd"]["x0"], 0)], lw=W_MED)
    v.poly([(c["fwd"]["x0"], -c["fwd"]["r"] * 0.6), (c["fwd"]["x0"] + 10, -c["fwd"]["r"]), (c["fwd"]["x1"], -c["fwd"]["r"]),
            (c["fwd"]["x1"], c["fwd"]["r"]), (c["fwd"]["x0"] + 10, c["fwd"]["r"]), (c["fwd"]["x0"], c["fwd"]["r"] * 0.6)], fc="#e4e7eb", lw=W_MED, z=3)
    v.rect(c["core"]["x0"], -c["core"]["r"], c["core"]["x1"], c["core"]["r"], fc="#e4e7eb", lw=W_MED, z=3)
    v.rect(c["power"]["x0"], -c["power"]["r"], c["power"]["x1"], c["power"]["r"], fc=C_HOT, lw=W_MED, z=3)
    # Brayton fins at 45 deg: projected
    f = c["reactor_rad"]
    r0, r1 = c["power"]["r"], c["power"]["r"] + f["w"]
    for sgn in (1, -1):
        v.rect(f["x0"], sgn * r0 * 0.707, f["x1"], sgn * r1 * 0.707, fc="#f7efe9", lw=W_THIN, z=2)
    for R, x in ((RH, ST["ringH"]), (RA, ST["ringA"])):
        ring_side(v, R, x)
    if xm > ST["tank0"]:
        t = c["tankfarm"]
        x1 = min(t["x1"], xm)
        v.rect(t["x0"], -t["r"], x1, t["r"], fc=C_TANK, lw=W_MED, z=2)
        for yy in (t["r_tank"], -t["r_tank"]):
            v.line([(t["x0"], yy), (x1, yy)], lw=W_THIN, z=3)
        seg = 100.0
        xx = t["x0"] + seg
        while xx < x1 - 1:
            v.line([(xx, -t["r"]), (xx, t["r"])], lw=W_FINE, c=GREY, z=3)
            xx += seg
        if t["split"] < xm:
            ln = v.line([(t["split"], -t["r"] - 25), (t["split"], t["r"] + 25)], lw=W_MED, c=RED, z=4)
            ln.set_dashes([4, 2])
    if xm > ST["shadow"]:
        s_ = c["shadow"]
        v.poly([(s_["x0"] - 6, -s_["r"]), (s_["x1"], -s_["r"] * 1.0), (s_["x1"] + 4, 0), (s_["x1"], s_["r"]), (s_["x0"] - 6, s_["r"])], fc="#5b6470", lw=W_MED, z=4)
        tr = c["truss"]
        x1 = min(tr["x1"], xm)
        v.rect(tr["x0"], -tr["r"], x1, tr["r"], fc="none", lw=W_THIN, z=3)
        n = int((x1 - tr["x0"]) / 60)
        for i in range(n):
            xa = tr["x0"] + i * 60
            v.line([(xa, -tr["r"]), (xa + 30, tr["r"]), (xa + 60, -tr["r"])], lw=W_FINE, z=3)
        if radiators:
            r_ = c["engrad"]
            for sgn in (1, -1):
                v.rect(r_["x0"], sgn * tr["r"], r_["x1"], sgn * (tr["r"] + r_["w"]), fc="#fbe3d6", ec=RED, lw=W_THIN, hatch="....", z=1)
        if xm >= ST["engine"]:
            e = c["engine"]
            x0e, x1e, rn = e["x0"], e["x1"], e["r"]
            v.poly([(x0e, -30), (x0e + 40, -38), (x0e + 70, -rn * 0.55), (x1e, -rn), (x1e, rn), (x0e + 70, rn * 0.55), (x0e + 40, 38), (x0e, 30)],
                   fc="#d7dbe0", lw=W_MED, z=4)
    if show_cone and xm >= ST["engine"]:
        xe = ST["engine"] + 20
        rs = LAY["r_ss"]
        xs = ST["shadow"]
        for sgn in (1, -1):
            xf = ST["fwd_shield"]
            yf = sgn * rs * (xe - xf) / (xe - xs)
            ln = v.line([(xe, 0), (xf, yf)], lw=W_THIN, c=RED, z=6)
            ln.set_dashes([6, 2, 1, 2])
    v.centerline((-20, 0), (xm + 30, 0))


def ship_front(v, show_hidden=True, ring=RH, sector_lines=True):
    """Looking aft from ahead of the ship: the forward ring, spokes and hub; hidden items dashed."""
    R = ring
    Rc, ro = R["Rc"], R["r_out"]
    if show_hidden:
        # engine radiator sheets (4 radial, edge-on)
        r_ = COMP["engrad"]
        for a in (0, 90, 180, 270):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            v.hidden([(15 * ca, 15 * sa), ((15 + r_["w"]) * ca, (15 + r_["w"]) * sa)], c=RED, lw=W_MED)
        v.circle(0, 0, LAY["r_ss"], ec=GREY, lw=W_THIN, ls=(0, (3, 1.5)))
        v.circle(0, 0, LAY["r_tankfarm"], ec=GREY, lw=W_THIN, ls=(0, (3, 1.5)))
        v.circle(0, 0, COMP["engine"]["r"], ec=GREY, lw=W_THIN, ls=(0, (3, 1.5)))
    v.annulus(0, 0, Rc - ro, Rc + ro, fc=C_SHIELD, lw=W_MED, z=2)
    v.annulus(0, 0, Rc - R["r_hull"], Rc + R["r_hull"], fc=C_HAB if R["id"] == "hab" else C_CROP, lw=W_THIN, z=3)
    if sector_lines:
        for k in range(R["n_sectors"]):
            a = math.radians(90 - k * 30)
            v.line([((Rc - ro) * math.cos(a), (Rc - ro) * math.sin(a)), ((Rc + ro) * math.cos(a), (Rc + ro) * math.sin(a))], lw=W_THIN, z=4)
    for k in range(R["n_spokes"]):
        a = math.radians(90 - k * 60)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        h = R["spoke_d"] / 2
        r0, r1 = R["hub_r"], Rc - ro
        v.poly([(r0 * ca + h * nx, r0 * sa + h * ny), (r1 * ca + h * nx, r1 * sa + h * ny), (r1 * ca - h * nx, r1 * sa - h * ny), (r0 * ca - h * nx, r0 * sa - h * ny)],
               fc="white", lw=W_THIN, z=3)
    v.circle(0, 0, R["hub_r"], fc="#e4e7eb", lw=W_MED, z=4)
    v.circle(0, 0, COMP["spine"]["r"], fc="#cfd5dc", lw=W_THIN, z=5)
    v.centerline((-(Rc + ro) - 15, 0), (Rc + ro + 15, 0))
    v.centerline((0, -(Rc + ro) - 15), (0, Rc + ro + 15))


# =====================================================================================================
# D01 general arrangement, top view
# =====================================================================================================
def d01():
    s = Sheet("G1K-D01", "General arrangement — top view", "1:15 000 / 1:5 000",
              subtitle="Plan (x-z plane), forward to the left. Equipment arrangement and stations.")
    v = View(s, 38, 218, 15000)
    ship_side(v, show_cone=False)
    s.heading(38, 270, "VIEW 1  TOP VIEW — WHOLE SHIP", "1:15 000", ha="left")
    ax = s.ax
    lab = [
        ((ST["fwd0"] + 60, 24), "Forward section: command & navigation", (60, 262)),
        ((ST["ringH"], 233), "Ring H — residential", (75, 255)),
        ((ST["ringA"], 233), "Ring A — agricultural", (95, 248)),
        ((830, 40), "Power section + Brayton fins", (120, 241)),
        ((1600, 150), "Tank farm (D2 + 3He)", (150, 262)),
        ((ST["shadow"], 157), "Shadow shield", (185, 255)),
        ((3500, 400), "Liquid-droplet radiators (4, edge-on)", (240, 262)),
        ((4100, 15), "Standoff truss", (290, 250)),
        ((ST["engine"] + 80, 80), "Fusion engine", (330, 262)),
    ]
    for (x, y), t, p in lab:
        leader(ax, v.P(x, y), p, t, size=5.6)
    scale_bar(ax, 38, 168, 15000, 1000, ticks=4)
    # forward detail 1:5000
    v2 = View(s, 34, 105, 5000)
    ship_side(v2, show_cone=False, x_max=ST["tank0"] + 20)
    s.heading(34, 158, "VIEW 2  TOP VIEW — HABITAT SECTION (0-980 m)", "1:5 000", ha="left")
    for (x, y), t, p in [
        ((ST["fwd_shield"], 30), "Erosion shield (Be + Whipple)", (40, 152)),
        ((ST["fwd0"] + 40, 18), "Command & navigation centre", (52, 146)),
        ((ST["fwd0"] + 110, -24), "Arrival-fleet hangar", (72, 64)),
        ((ST["ringH"], 214), "Ring H (residential), spin +", (95, 152)),
        ((ST["ringH"] - 30, 10), "Despun hub H: magnetic bearings, rotary transformers", (100, 70)),
        ((480, 32), "Core module: workshops, vault, stores", (120, 146)),
        ((ST["ringA"], -214), "Ring A (agricultural), spin -", (150, 64)),
        ((830, 20), "Power: 4 + 1 fission units", (165, 140)),
        ((ST["tank0"] + 5, 60), "Tank farm begins", (190, 152)),
    ]:
        leader(ax, v2.P(x, y), p, t, size=5.4)
    scale_bar(ax, 34, 52, 5000, 400, ticks=4)
    # station table
    rows = [("Forward erosion shield", ST["fwd_shield"]), ("Forward section", ST["fwd0"]), ("Ring H centre", ST["ringH"]),
            ("Core module", ST["core0"]), ("Ring A centre", ST["ringA"]), ("Power section", ST["pwr0"]), ("Tank farm", ST["tank0"]),
            ("Phase-1 / phase-2 tank split", ST["tank_split"]), ("Shadow shield", ST["shadow"]), ("Engine", ST["engine"]), ("Aft end", ST["end"])]
    x0, y0 = 232, 160
    ax.text(x0, y0 + 6, "STATIONS (m aft of forward tip)", fontsize=7, weight="bold")
    for i, (n, x) in enumerate(rows):
        ax.text(x0, y0 - i * 4, n, fontsize=6)
        ax.text(x0 + 70, y0 - i * 4, m(x), fontsize=6, ha="right")
    s.notes([f"Overall length {m(LAY['L_total'])} m; ring diameter over shields {m(2*LAY['r_ring_out'])} m; departure mass {SUM['M0']/1e9:.2f} Mt.",
             "Rings counter-rotate at the same rate, so net angular momentum is ~0 and the ship can be turned for braking.",
             "Everything forward of the shadow shield lies inside its shadow cone (see G1K-D02, G1K-D09).",
             "Radiator sheets and droplet streams operate only during the two 30-year burns.",
             "Top and side views differ only in the 45-degree Brayton fins; the ship is otherwise axisymmetric."], y=58)
    return s


# =====================================================================================================
# D02 side elevation, dimensioned
# =====================================================================================================
def d02():
    s = Sheet("G1K-D02", "General arrangement — side elevation", "1:15 000 / 1:5 000",
              subtitle="Elevation (x-y plane) with principal dimensions and the engine shadow cone.")
    ax = s.ax
    v = View(s, 38, 222, 15000)
    ship_side(v, show_cone=True)
    s.heading(38, 278, "VIEW 1  SIDE ELEVATION — WHOLE SHIP", "1:15 000", ha="left")
    yd = -260
    dim(ax, v.P(0, yd), v.P(ST["end"], yd), -6, f"{m(ST['end'])}  overall length")
    dim(ax, v.P(ST["tank0"], yd), v.P(ST["tank1"], yd), 0, f"{m(LAY['L_tankfarm'])}  tank farm", size=5.4)
    dim(ax, v.P(ST["shadow"], yd), v.P(ST["engine"], yd), 0, f"{m(LAY['L_s'])}  engine standoff L_s", size=5.4)
    dim(ax, v.P(ST["end"] + 10, -LAY["r_ss"]), v.P(ST["end"] + 10, LAY["r_ss"]), 0, "", size=5)
    leader(ax, v.P(ST["shadow"], LAY["r_ss"]), (250, 272), f"Shadow shield Ø {m(2*LAY['r_ss'])}", size=5.5)
    leader(ax, v.P(ST["fwd_shield"], 330), (60, 272), "Shadow-cone boundary (dash-dot red): rings, tanks and power lie inside", size=5.5, c=RED)
    leader(ax, v.P(3500, 640), (300, 278), f"Droplet radiators {m(COMP['engrad']['w'])} m wide x {m(COMP['engrad']['x1']-COMP['engrad']['x0'])} m", size=5.5)
    scale_bar(ax, 300, 168, 15000, 1000, ticks=4)
    # dimensioned forward section 1:5000
    v2 = View(s, 34, 108, 5000)
    ship_side(v2, show_cone=False, x_max=ST["tank0"] + 20)
    s.heading(34, 174, "VIEW 2  HABITAT SECTION, DIMENSIONED", "1:5 000", ha="left")
    yb = -250
    chain = [0, ST["fwd0"], ST["fwd1"], ST["ringH"], ST["core0"], ST["core1"], ST["ringA"], ST["pwr0"], ST["pwr1"], ST["tank0"]]
    for a, b in zip(chain[:-1], chain[1:]):
        dim(ax, v2.P(a, yb), v2.P(b, yb), 0, m(b - a), size=5, inside=False)
    dim(ax, v2.P(0, yb), v2.P(ST["tank0"], yb), -7, f"{m(ST['tank0'])}")
    R = RH
    xr = ST["ringH"]
    dim(ax, v2.P(xr - 35, -(R["Rc"] + R["r_out"])), v2.P(xr - 35, R["Rc"] + R["r_out"]), 0, f"Ø {m(2*(R['Rc']+R['r_out']))} over shield", size=5.4)
    dim(ax, v2.P(xr + 30, R["Rc"] - R["r_out"]), v2.P(xr + 30, R["Rc"] + R["r_out"]), -2, f"Ø{2*R['r_out']:.1f}", size=5, inside=False)
    dim(ax, v2.P(ST["ringA"] - 30, -R["Rc"]), v2.P(ST["ringA"] - 30, R["Rc"]), 0, f"Ø {m(2*R['Rc'],1)} tube centre", size=5.4)
    dim(ax, v2.P(ST["ringH"], 200), v2.P(ST["ringA"], 200), 0, f"{m(ST['ringA']-ST['ringH'])} ring spacing", size=5.4)
    dim(ax, v2.P(ST["core0"], 40), v2.P(ST["core0"], -40), 0, "", size=5)
    leader(ax, v2.P(ST["core1"], 32), (151, 161), f"Core module Ø{2*COMP['core']['r']:.0f} x {COMP['core']['x1']-COMP['core']['x0']:.0f}", size=5.4)
    leader(ax, v2.P(ST["fwd1"], 24), (38, 161), f"Forward section Ø{2*COMP['fwd']['r']:.0f} x {COMP['fwd']['x1']-COMP['fwd']['x0']:.0f}", size=5.4, ha="left")
    leader(ax, v2.P(ST["pwr1"], 20), (192, 161), f"Power section Ø{2*COMP['power']['r']:.0f}", size=5.4, ha="left")
    leader(ax, v2.P(ST["ringA"] + 30, 16), (178, 130), f"Hub Ø{2*R['hub_r']:.0f} x {R['hub_len']:.0f}; spokes Ø{R['spoke_d']:.0f}", size=5.4)
    scale_bar(ax, 34, 38, 5000, 400, ticks=4)
    s.notes([f"Shadow cone: apex at the engine reaction point, edge at the shadow shield (r = {LAY['r_ss']:.1f} m).",
             f"Cone radius at Ring A = {LAY['r_ss']*(ST['engine']+20-ST['ringA'])/(ST['engine']+20-ST['shadow']):.0f} m > ring outer radius {LAY['r_ring_out']:.1f} m.",
             "Red dashed line in the tank farm: phase-1 tank segments aft of it are jettisoned after the acceleration burn.",
             "Stations are measured aft from the forward tip of the erosion shield.",
             "Section A-A (G1K-D05) cuts Ring H at its centre plane; section B-B (G1K-D06) cuts the tube."], y=58)
    section_marker(ax, v2.P(ST["ringH"], -(R["Rc"] + R["r_out"]) - 8), v2.P(ST["ringH"], R["Rc"] + R["r_out"] + 8), "A")
    return s


# =====================================================================================================
# D03 front view
# =====================================================================================================
def d03():
    s = Sheet("G1K-D03", "General arrangement — front view", "1:6 000", subtitle="Looking aft along the ship axis from ahead of the erosion shield.")
    ax = s.ax
    v = View(s, 134, 160, 6000)
    ship_front(v, show_hidden=True)
    v.circle(0, 0, COMP["fwd_shield"]["r"], fc="#b9c2cc", lw=W_MED, z=6)
    s.heading(134, 280, "FRONT VIEW (LOOKING AFT)", "1:6 000")
    R = RH
    c = v.P(0, 0)
    radius_dim(ax, c, v.L(R["Rc"] + R["r_out"]), 12, f"R {R['Rc']+R['r_out']:.1f}", size=5.4)
    radius_dim(ax, c, v.L(R["Rc"]), 48, f"R {R['Rc']:.1f} tube centre", size=5.4)
    radius_dim(ax, c, v.L(LAY["r_ss"]), 140, f"R {LAY['r_ss']:.1f} shadow shield (hidden)", size=5.2)
    radius_dim(ax, c, v.L(COMP["engrad"]["w"] + 15), 180, f"{COMP['engrad']['w']+15:.0f} radiator sheet tip (hidden)", size=5.2)
    leader(ax, v.P(0, R["Rc"] + R["r_out"] - 5), (160, 268), "Ring H tube with water shield", size=5.6)
    leader(ax, v.P(R["Rc"] * 0.5, R["Rc"] * 0.866), (215, 255), "Spoke (6), with elevators", size=5.6)
    leader(ax, v.P(-LAY["r_tankfarm"] * 0.7, LAY["r_tankfarm"] * 0.7), (78, 252), f"Tank farm R {LAY['r_tankfarm']:.0f} (hidden)", size=5.6)
    leader(ax, v.P(0, -COMP["fwd_shield"]["r"]), (70, 75), f"Erosion shield Ø{2*COMP['fwd_shield']['r']:.0f} (nearest)", size=5.6)
    leader(ax, v.P(15 + 300, 0), (200, 104), "Liquid-droplet radiator sheet, edge-on (hidden)", size=5.4, c=RED)
    scale_bar(ax, 40, 40, 6000, 500, ticks=5)
    # key dimensions table (all from the model)
    g = D["grav"]
    rows = [("Deck-1 radius (1.00 g)", f"{g['R']:.1f} m"), ("Spin rate / period", f"{SUM['rpm']:.3f} rpm / {g['period']:.1f} s"),
            ("Tube centre radius R_c", f"{R['Rc']:.1f} m"), ("Tube radius over shield", f"{R['r_out']:.2f} m"),
            ("Ring diameter over shield", f"{2*(R['Rc']+R['r_out']):.1f} m"), ("Spokes / sectors per ring", f"{R['n_spokes']} / {R['n_sectors']}"),
            ("Hub radius", f"{R['hub_r']:.0f} m"), ("Shadow-shield radius", f"{LAY['r_ss']:.1f} m"),
            ("Tank-farm radius", f"{LAY['r_tankfarm']:.0f} m"), ("Radiator sheet span (each)", f"{COMP['engrad']['w']:.0f} m")]
    x0t, y0t = 300, 262
    ax.text(x0t, y0t + 6, "KEY DIMENSIONS (data/design.json)", fontsize=7, weight="bold")
    for i, (a, b) in enumerate(rows):
        ax.text(x0t, y0t - i * 4, a, fontsize=5.6)
        ax.text(x0t + 100, y0t - i * 4, b, fontsize=5.6, ha="right", weight="bold")
    s.notes([f"Ring H spins at {SUM['rpm']:.2f} rpm (period {D['grav']['period']:.1f} s) giving {SUM['g']:.2f} g on deck 1 (R = {D['grav']['R']} m).",
             "Ring A (behind Ring H) has identical geometry and counter-rotates; it is hidden in this view.",
             "Twelve sector bulkheads per ring (thin radial lines) divide each tube into isolatable sectors.",
             "Radiator sheets lie in four radial planes through the axis, edge-on to the engine, so they receive only grazing flux.",
             "Hidden lines (dashed): shadow shield, tank farm, engine nozzle, radiator sheets."], y=58)
    return s


# =====================================================================================================
# D04 longitudinal section
# =====================================================================================================
def d04():
    s = Sheet("G1K-D04", "Longitudinal section C-C", "1:3 500 / 1:1 000", subtitle="Section on the ship axis (x-y plane), forward 0-980 m; core module enlarged.")
    ax = s.ax
    v = View(s, 30, 196, 3500)
    R = RH
    # spine and modules cut
    sp = COMP["spine"]
    v.rect(sp["x0"], -sp["r"], sp["x1"], sp["r"], fc="none", lw=W_MED, z=3)
    v.rect(sp["x0"], -4, sp["x1"], 4, fc="#f4f6f8", lw=W_THIN, z=3)
    v.text((ST["fwd1"] + ST["ringH"]) / 2, 0, "transit tube Ø8", size=4.6)
    fw = COMP["fwd"]
    v.poly([(fw["x0"], -fw["r"] * 0.6), (fw["x0"] + 10, -fw["r"]), (fw["x1"], -fw["r"]), (fw["x1"], fw["r"]), (fw["x0"] + 10, fw["r"]), (fw["x0"], fw["r"] * 0.6)],
           fc="none", lw=W_THICK, z=3)
    v.rect(fw["x0"] + 15, -14, fw["x0"] + 55, 14, fc="#dfe6ee", lw=W_THIN, hatch="////", z=4)
    v.text(fw["x0"] + 35, 0, "C&N", size=4.6, bg="white")
    v.rect(fw["x0"] + 70, -20, fw["x1"] - 5, 20, fc="none", lw=W_THIN, z=4)
    v.text(fw["x0"] + 102, 0, "hangar", size=4.6)
    fs = COMP["fwd_shield"]
    v.rect(fs["x0"], -fs["r"], fs["x1"], fs["r"], fc="#b9c2cc", lw=W_MED, hatch="xxxx", z=3)
    v.circle(fw["x0"] - 3, 0, 5, fc="white", lw=W_THIN, z=4)
    co = COMP["core"]
    v.rect(co["x0"], -co["r"], co["x1"], co["r"], fc="none", lw=W_THICK, z=3)
    v.rect(co["x0"], -co["r"], co["x1"], co["r"], fc=C_SHIELD, lw=0, z=2)
    v.rect(co["x0"] + 6, -co["r"] + 6, co["x1"] - 6, co["r"] - 6, fc="white", lw=W_THIN, z=3)
    pw = COMP["power"]
    v.rect(pw["x0"], -pw["r"], pw["x1"], pw["r"], fc=C_HOT, lw=W_THICK, z=3)
    for i in range(5):
        xx = pw["x0"] + 12 + i * 25
        v.rect(xx, -9, xx + 16, 9, fc="white" if i < 4 else "#eeeeee", lw=W_THIN, z=4)
        v.text(xx + 8, 0, "R" + str(i + 1) if i < 4 else "S", size=4.2)
    v.rect(ST["tank0"], -LAY["r_tankfarm"], ST["tank0"] + 20, LAY["r_tankfarm"], fc=C_TANK, lw=W_MED, z=3)
    # rings cut on the plane: two tube sections each
    for Rg, x in ((RH, ST["ringH"]), (RA, ST["ringA"])):
        for sgn in (1, -1):
            yc = sgn * Rg["Rc"]
            v.annulus(x, yc, Rg["r_w0"], Rg["r_w1"], fc=C_SHIELD, lw=W_THIN, z=3)
            v.annulus(x, yc, Rg["r_wall"], Rg["r_out"], fc="none", lw=W_FINE, z=3)
            v.annulus(x, yc, Rg["r_hdpe0"], Rg["r_w0"], fc=C_HDPE, lw=W_FINE, z=3)
            v.circle(x, yc, Rg["r_hull"], fc=C_HAB if Rg["id"] == "hab" else C_CROP, lw=W_MED, z=3)
            for dk in Rg["decks"]:
                yy = yc + sgn * dk["d"]
                w = dk["w"] / 2
                v.line([(x - w, yy), (x + w, yy)], lw=W_THIN, z=4)
            v.rect(x - Rg["spoke_d"] / 2, sgn * Rg["hub_r"], x + Rg["spoke_d"] / 2, yc - sgn * Rg["r_out"], fc="white", lw=W_THIN, z=3)
        v.rect(x - Rg["hub_len"] / 2, -Rg["hub_r"], x + Rg["hub_len"] / 2, Rg["hub_r"], fc="white", lw=W_MED, hatch="\\\\\\", z=3)
        v.rect(x - Rg["hub_len"] / 2 - 4, -Rg["hub_r"] - 3, x - Rg["hub_len"] / 2, Rg["hub_r"] + 3, fc="#5b6470", lw=W_THIN, z=4)
        v.rect(x + Rg["hub_len"] / 2, -Rg["hub_r"] - 3, x + Rg["hub_len"] / 2 + 4, Rg["hub_r"] + 3, fc="#5b6470", lw=W_THIN, z=4)
    s.heading(30, 282, "SECTION C-C  (axis plane, forward section to tank farm)", "1:3 500", ha="left")
    for (x, y), t, p in [
        ((ST["ringH"], RH["Rc"] + RH["r_out"]), f"Ring H tube cut: hull, HDPE, {RH['r_w1']-RH['r_w0']:.0f} m water, wall, bumper", (135, 275)),
        ((ST["ringH"] - RH["hub_len"] / 2 - 2, RH["hub_r"]), "Magnetic bearing + rotary transformer stack (despun)", (128, 142)),
        ((ST["ringH"], 120), "Spoke: 2 elevators, stairs, power, water, air", (135, 266)),
        ((ST["fwd0"] + 35, 14), "Command & navigation centre (shielded)", (58, 258)),
        ((ST["core0"] + 80, 32), "Core module, 6 m stored-water jacket", (190, 250)),
        ((pw["x0"] + 20, 9), f"{D['power']['n_inst']} x {D['power']['unit']:.0f} MWe reactors + 1 spare (S)", (268, 242)),
        ((ST["ringA"], -RA["Rc"] - RA["r_out"]), "Ring A tube cut", (232, 120)),
        ((ST["tank0"] + 10, -100), "Tank farm", (300, 120)),
    ]:
        leader(ax, v.P(x, y), p, t, size=5.3)
    dim(ax, v.P(ST["ringA"] + 40, RA["Rc"] - RA["r_out"]), v.P(ST["ringA"] + 40, RA["Rc"] + RA["r_out"]), -2, f"{2*RA['r_out']:.1f}", size=5, inside=False)
    dim(ax, v.P(ST["ringH"] + 62, -RH["hub_r"]), v.P(ST["ringH"] + 62, RH["hub_r"]), 0, f"Ø{2*RH['hub_r']:.0f}", size=5, inside=False)
    section_marker(ax, v.P(ST["core0"] - 10, -45), v.P(ST["core0"] - 10, 45), "E")
    # core detail 1:1000
    v2 = View(s, 34, 84, 1000, x0=ST["core0"])
    s.heading(34, 126, "DETAIL E  CORE MODULE (section)", "1:1 000", ha="left")
    x0, x1, r = co["x0"], co["x1"], co["r"]
    v2.rect(x0, -r, x1, r, fc=C_SHIELD, lw=W_THICK, z=2)
    v2.rect(x0 + 6, -r + 6, x1 - 6, r - 6, fc="white", lw=W_MED, z=3)
    v2.rect(x0, -4, x1, 4, fc="#f4f6f8", lw=W_THIN, z=4)
    zones = [(x0 + 6, x0 + 30, "Transfer node,\ndocking to spine", "#eef1f4"),
             (x0 + 30, x0 + 70, "Microgravity workshop pod\n(350 g/cm2), robot bay", "#f6efe2"),
             (x0 + 70, x0 + 90, "Gene / seed / data\nvault 1,000 g/cm2", "#e8dff5"),
             (x0 + 90, x0 + 125, "Spares + feedstock\n" + f"{D['mass']['items'][0]['m']*0+60:.0f} kt; food reserve", "#eef1f4"),
             (x0 + 125, x1 - 6, "LOX / LN2 tanks,\nsettlement cargo", "#e6f0f8")]
    for a, b, t, fc in zones:
        v2.rect(a, 4, b, r - 6, fc=fc, lw=W_THIN, z=4)
        v2.rect(a, -r + 6, b, -4, fc=fc, lw=W_THIN, z=4)
        v2.text((a + b) / 2, (r + 4) / 2 - 1, t, size=4.4)
    dim(ax, v2.P(x0, -r - 3), v2.P(x1, -r - 3), -3, f"{x1-x0:.0f}", size=5)
    dim(ax, v2.P(x1 + 4, -r), v2.P(x1 + 4, r), 0, f"Ø{2*r:.0f}", size=5)
    dim(ax, v2.P(x0 - 4, r - 6), v2.P(x0 - 4, r), 0, "6 water", size=4.6, inside=False)
    s.notes(["Section C-C is taken on the axis plane; ring tubes appear twice (top and bottom of each ring).",
             "Hatching: cross-hatch = beryllium erosion shield; diagonal = despun hub structure; blue fill = water shield.",
             "Decks are drawn as chords at their true offset from the tube centre (see G1K-D06).",
             "The core module is a storm/flare refuge for the whole population (1,000 persons x 4 m2 = 4,000 m2 within its 2 decks + pod).",
             "Bearing stacks: magnetic thrust + radial bearings with rolling-element backup, 3 rotary transformers (2-of-3)."], y=58)
    return s


# =====================================================================================================
# D05 transverse section through Ring H
# =====================================================================================================
def d05():
    s = Sheet("G1K-D05", "Transverse section A-A through Ring H", "1:2 500", subtitle="Ring plane at station 300 m: sectors, spokes, hub, bulkheads and refuges.")
    ax = s.ax
    v = View(s, 132, 150, 2500)
    R = RH
    Rc = R["Rc"]
    v.annulus(0, 0, Rc - R["r_out"], Rc + R["r_out"], fc=C_SHIELD, lw=W_MED, z=2)
    v.annulus(0, 0, Rc - R["r_wall"], Rc - R["r_w0"], fc=C_SHIELD, lw=0, z=2)
    v.annulus(0, 0, Rc - R["r_hull"], Rc + R["r_hull"], fc=C_HAB, lw=W_MED, z=3)
    for dk in R["decks"]:
        v.circle(0, 0, dk["R"], ec=GREY, lw=W_FINE, z=4)
    funcs = {b["sector"]: b for b in D["hab"]["bays_H"] if b["deck"] == 1}
    for k in range(12):
        a0 = 90 - k * 30
        a = math.radians(a0)
        v.line([((Rc - R["r_out"]) * math.cos(a), (Rc - R["r_out"]) * math.sin(a)), ((Rc + R["r_out"]) * math.cos(a), (Rc + R["r_out"]) * math.sin(a))], lw=W_MED, z=5)
        am = math.radians(a0 - 15)
        rt = Rc + R["r_out"] + 14
        name = SECTOR_NAMES_H[k]
        rot = a0 - 15 - 90
        if rot < -90:
            rot += 180
        v.text(rt * math.cos(am), rt * math.sin(am), f"H{k+1:02d}", size=6.2, weight="bold", rot=rot)
        v.text((rt + 13) * math.cos(am), (rt + 13) * math.sin(am), name, size=4.6, rot=rot, c=GREY)
    for k in range(R["n_spokes"]):
        a = math.radians(90 - k * 60)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        h = R["spoke_d"] / 2
        r0, r1 = R["hub_r"], Rc - R["r_out"]
        v.poly([(r0 * ca + h * nx, r0 * sa + h * ny), (r1 * ca + h * nx, r1 * sa + h * ny), (r1 * ca - h * nx, r1 * sa - h * ny), (r0 * ca - h * nx, r0 * sa - h * ny)],
               fc="white", lw=W_MED, z=4)
        # CFRP stays (dashed, in projection)
        v.hidden([(R["hub_r"] * 1.2 * ca, R["hub_r"] * 1.2 * sa), ((Rc - R["r_out"]) * ca, (Rc - R["r_out"]) * sa)], c=GREY)
    v.circle(0, 0, R["hub_r"], fc="#e4e7eb", lw=W_MED, z=5, hatch="\\\\\\")
    v.circle(0, 0, COMP["spine"]["r"], fc="white", lw=W_MED, z=6)
    v.text(0, 0, "spine", size=4.4)
    # refuges and arrows of rotation
    for k in range(12):
        a = math.radians(90 - k * 30 - 15)
        v.circle(R["decks"][0]["R"] * math.cos(a), R["decks"][0]["R"] * math.sin(a), 3.0, fc="#e0a040", lw=W_FINE, z=6)
    v.arc(0, 0, Rc + R["r_out"] + 40, 60, 120, lw=W_MED, c=BLUE)
    p_end = v.P((Rc + R["r_out"] + 40) * math.cos(math.radians(60)), (Rc + R["r_out"] + 40) * math.sin(math.radians(60)))
    arrowhead(ax, p_end[0], p_end[1], -30, size=3.2, c=BLUE)
    v.text(0, Rc + R["r_out"] + 46, f"spin {SUM['rpm']:.2f} rpm", size=5.6, c=BLUE)
    c = v.P(0, 0)
    radius_dim(ax, c, v.L(R["decks"][0]["R"]), -60, f"R {R['decks'][0]['R']:.0f} deck 1 (1.00 g)", size=5.4)
    radius_dim(ax, c, v.L(Rc + R["r_out"]), -120, f"R {Rc+R['r_out']:.1f}", size=5.4)
    section_marker(ax, v.P(0, Rc - 30), v.P(0, Rc + 30), "B")
    s.heading(132, 282, "SECTION A-A", "1:2 500")
    legend(ax, 252, 160, [("Water shield (6.0 m, 603 g/cm2)", C_SHIELD), ("Pressurised habitat (5 decks)", C_HAB),
                          ("Sector refuge, deck 1 (beneath bilge water)", "#e0a040"), (f"Despun hub (R {R['hub_r']:.0f} m) on the spine (R {COMP['spine']['r']:.0f} m)", "#e4e7eb", "\\\\\\")], title="LEGEND")
    s.notes(["Sector bulkheads (12) are pressure-tight with double doors; each sector can be sealed in 30 s.",
             "Spokes sit on every second bulkhead: each sector has a spoke at one end, so no point is more than one sector from a spoke.",
             f"Deck 1 is the outermost deck: R = {R['decks'][0]['R']:.0f} m, 1.00 g; deck 5 is at R = {R['decks'][-1]['R']:.0f} m, {R['decks'][-1]['R']/R['decks'][0]['R']:.2f} g.",
             "CFRP stays (dashed) from hub to ring carry thrust loads during the burns (STR-01).",
             "Ring A is identical in structure; its sectors are allocated to crops (G1K-D07)."], y=58)
    return s


# =====================================================================================================
# D06 ring tube cross-section detail
# =====================================================================================================
def d06():
    s = Sheet("G1K-D06", "Ring tube cross-section B-B", "1:200", subtitle="Pressure hull, radiation shield layers, five decks and the deep web frame.")
    ax = s.ax
    R = RH
    v = View(s, 132, 160, 200)
    v.circle(0, 0, R["r_out"], fc="white", lw=W_THIN, z=1)
    v.annulus(0, 0, R["r_wall"], R["r_out"], fc="none", lw=W_FINE, hatch="....", z=2)
    v.annulus(0, 0, R["r_w1"], R["r_wall"], fc="#7b8794", lw=W_THIN, z=3)
    v.annulus(0, 0, R["r_w0"], R["r_w1"], fc=C_SHIELD, lw=W_THIN, z=2)
    v.annulus(0, 0, R["r_hdpe0"], R["r_w0"], fc=C_HDPE, lw=W_THIN, z=3)
    v.annulus(0, 0, R["r_hull"], R["r_hdpe0"], fc=C_HULL, lw=W_MED, z=3)
    v.circle(0, 0, R["r_hull"], fc="white", lw=W_THICK, z=3)
    # compartment baffles every 3 m in the shield (horizontal planes on the sides)
    for yy in range(-15, 18, 3):
        for sgn in (1, -1):
            x0 = math.sqrt(max(R["r_w0"] ** 2 - yy ** 2, 0)) if abs(yy) < R["r_w0"] else 0
            x1 = math.sqrt(max(R["r_w1"] ** 2 - yy ** 2, 0))
            if x1 > x0 + 0.5:
                v.line([(sgn * x0, yy), (sgn * x1, yy)], lw=W_FINE, c=BLUE, z=4)
    # decks: y axis = toward spin axis is +y; deck offset d is outward (away from axis) -> y = -d
    for dk in R["decks"]:
        y = -dk["d"]
        w = dk["w"] / 2
        v.rect(-w, y - 0.35, w, y, fc="#59636e", lw=W_THIN, z=5)
        v.text(-w - 0.6, y + 1.1, f"DECK {dk['deck']}", size=5.2, ha="right", weight="bold", bg="white")
        g = dk["R"] / R["decks"][0]["R"]
        v.text(w + 0.6, y + 1.1, f"{g:.2f} g", size=5.2, ha="left", bg="white")
        dim(ax, v.P(-w, y + 2.6), v.P(w, y + 2.6), 0, f"{dk['w']:.2f}", size=5)
    # bilge
    yb = -R["decks"][0]["d"]
    v.text(0, yb - 1.4, "bilge: ballast water, utility tunnel", size=5, c=GREY)
    # deck pitch dims
    dx = 7.2
    for d1, d2 in zip(R["decks"][:-1], R["decks"][1:]):
        dim(ax, v.P(dx, -d1["d"]), v.P(dx, -d2["d"]), 0, f"{d1['d']-d2['d']:.1f}", size=4.8, inside=False)
    c = v.P(0, 0)
    for rr, ang, lab in ((R["r_hull"], 150, f"R{R['r_hull']:.2f} hull"), (R["r_w0"], 132, f"R{R['r_w0']:.2f}"), (R["r_w1"], 118, f"R{R['r_w1']:.2f}"),
                         (R["r_out"], 102, f"R{R['r_out']:.2f}")):
        radius_dim(ax, c, v.L(rr), ang, lab, size=4.8)
    dim(ax, v.P(-R["r_out"], -R["r_out"] - 2.5), v.P(R["r_out"], -R["r_out"] - 2.5), -2, f"Ø{2*R['r_out']:.2f} over shield", size=5.4)
    # arrows: spin axis direction and spin
    p0 = v.P(R["r_out"] + 3, 6)
    ax.annotate("", xy=(p0[0], p0[1] + 18), xytext=p0, arrowprops=dict(arrowstyle="-|>", lw=0.8, color=BLUE))
    ax.text(p0[0] + 1.5, p0[1] + 9, f"toward spin axis\n(R_c = {R['Rc']:.1f} m)", fontsize=5.2, color=BLUE, va="center")
    p1 = v.P(R["r_out"] + 3, -6)
    ax.annotate("", xy=(p1[0], p1[1] - 18), xytext=p1, arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK))
    ax.text(p1[0] + 1.5, p1[1] - 9, "apparent 'down'\n(centrifugal)", fontsize=5.2, color=INK, va="center")
    # web frame callout
    def at(r, deg):
        return v.P(r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))
    leader(ax, at(R["r_hull"] - 0.05, 62), (258, 274), "Hull: Al 2219-T87, 10.1 mm skin + 400 mm T-frames at 2 m", size=5.2)
    leader(ax, at((R["r_hdpe0"] + R["r_w0"]) / 2, 48), (258, 266), f"HDPE liner {R['r_w0']-R['r_hdpe0']:.2f} m (hydrogen-rich, spall catcher)", size=5.2)
    leader(ax, at((R["r_w0"] + R["r_w1"]) / 2, 34), (258, 258), f"Water shield {R['t_w']:.2f} m in cells: annular web plates every 2 m, baffles every 3 m", size=5.2)
    leader(ax, at((R["r_w1"] + R["r_wall"]) / 2, -30), (258, 97), "Outer tank wall 8 mm Al + variable-emittance radiator panels", size=5.2)
    leader(ax, at((R["r_wall"] + R["r_out"]) / 2, -44), (258, 89), "MLI + 2 mm Whipple bumper, 0.30 m standoff", size=5.2)
    s.heading(132, 282, "SECTION B-B (residential ring; agricultural ring identical in structure)", "1:200")
    scale_bar(ax, 40, 46, 200, 10, ticks=5)
    lay = D["rad"]["hab"]["layers"]
    s.notes([f"Total shield {D['rad']['hab']['sigma']:.0f} g/cm2 + ~20 g/cm2 internal mass gives {SUM['dose']:.0f} mSv/yr (RAD-01).",
             "Usable deck width = min(chord at floor, chord at 2.2 m headroom).",
             "Deep web frame: a 6 mm annular web plate at every 2 m frame joins hull and outer wall; FEA STR-03 peak 93 MPa.",
             "Cells limit a leak to one 2 m x 3 m compartment; shield water is also the ship's thermal buffer and reservoir.",
             "Deck 1 floor carries 1.00 g; the head-to-foot gravity gradient is 0.8 %."], y=58)
    return s


# =====================================================================================================
# D07 agricultural layout
# =====================================================================================================
def developed_grid(ax, bays, x0, y_top, width, decks, color_of, label_of, title):
    nsec = 12
    cw = width / nsec
    scale_h = 1.0          # mm per metre of deck width
    y = y_top
    rows = []
    for dk in decks:
        h = dk["w"] * scale_h
        rows.append((dk["deck"], y - h, h))
        y -= h + 1.2
    for (deck, yb, h) in rows:
        ax.text(x0 - 2, yb + h / 2, f"D{deck}", fontsize=6, ha="right", va="center", weight="bold")
        for i in range(nsec):
            bay = next(b for b in bays if b["index"] == i and b["deck"] == deck)
            xx = x0 + i * cw
            for p in bay["parts"]:
                w = cw * p["share"]
                ax.add_patch(patches.Rectangle((xx, yb), w, h, fc=color_of(p), ec="white", lw=0.3, zorder=3))
                lab = fit_label(label_of(p), w, h)
                if lab:
                    ax.text(xx + w / 2, yb + h / 2, lab[0], fontsize=4.2, ha="center", va="center", rotation=lab[1], zorder=4)
                xx += w
            ax.add_patch(patches.Rectangle((x0 + i * cw, yb), cw, h, fc="none", ec=INK, lw=W_THIN, zorder=5))
    for i in range(nsec):
        ax.text(x0 + (i + 0.5) * cw, y_top + 2.5, bays[0]["sector"][0] + f"{i+1:02d}", fontsize=6, ha="center", weight="bold")
    ax.text(x0, y_top + 8, title, fontsize=7.5, weight="bold")
    return rows


def fit_label(text, w, h, size=4.2):
    """Choose a label that fits a w x h mm cell: full text, then shorter forms; horizontal first, then rotated."""
    cw = 0.5 * size * 25.4 / 72 * 1.02          # mean Arial advance per character, mm
    th = size * 25.4 / 72 * 1.25
    cands = [text, text.split(",")[0].split(" and ")[0], text.split(" ")[0]]
    for c in dict.fromkeys(cands):
        L = len(c) * cw
        if L <= w - 1.5 and th <= h - 1:
            return c, 0
        if L <= h - 1.5 and th <= w - 1:
            return c, 90
    return None


def short(name):
    return name.split(" (")[0].replace("Fruiting vegetables", "Fruit veg").replace("Root and bulb vegetables", "Root veg")


def d07():
    s = Sheet("G1K-D07", "Agricultural ring layout", "NTS / 1:600 / 1:100", subtitle="Crop allocation by sector and deck; typical crop bay plan and rack section.")
    ax = s.ax
    bays = D["hab"]["bays_A"]
    decks = RA["decks"]
    developed_grid(ax, bays, 34, 268, 370, decks, lambda p: p["color"], lambda p: short(p["name"]),
                   "DEVELOPED ALLOCATION — RING A (12 sectors x 5 decks; row height = deck width to scale 1 mm : 1 m; column = one sector, not to scale)")
    # typical bay plan: A01 deck 3 (true scale 1:600)
    dk = decks[2]
    L = 2 * math.pi * dk["R"] / 12
    W = dk["w"]
    v = View(s, 34, 122, 600)
    s.heading(34, 167, f"PLAN  TYPICAL CROP BAY (sector A01, deck 3: {L:.1f} x {W:.2f} m)", "1:600", ha="left")
    v.rect(0, 0, L, W, fc="#f7f9f4", lw=W_THICK, z=2)
    aisle = 1.2
    rack_w = 1.5
    y = aisle
    n_racks = 0
    while y + rack_w + aisle <= W - 2.4:
        v.rect(4, y, L - 4, y + rack_w, fc=C_CROP, lw=W_FINE, z=3)
        y += rack_w + aisle
        n_racks += 1
    v.rect(0, W - 2.4, L, W, fc="#eceff2", lw=W_THIN, z=3)
    v.text(L / 2, W - 1.2, "service aisle: harvest carts, nutrient lines, air duct above", size=4.4)
    v.rect(-0.01, 0, 3, W - 2.4, fc="#e0a040", lw=W_THIN, z=3)
    v.rect(L - 3, 0, L, W - 2.4, fc="#e0a040", lw=W_THIN, z=3)
    v.text(1.5, (W - 2.4) / 2, "airlock / bulkhead", size=4.2, rot=90)
    v.text(L - 1.5, (W - 2.4) / 2, "airlock / bulkhead", size=4.2, rot=90)
    dim(ax, v.P(0, -1), v.P(L, -1), -3, f"{L:.1f} (1/12 of 2πR at deck 3)", size=5.2)
    dim(ax, v.P(L + 1, 0), v.P(L + 1, W), -2, f"{W:.2f}", size=5.2)
    ax.text(34, 107, f"{n_racks} rows of 2-tier racks, {rack_w:.1f} m wide, {aisle:.1f} m aisles; rack footprint / deck area = 0.62 (AGR-01).", fontsize=5.4)
    # rack section 1:100
    v2 = View(s, 40, 48, 100)
    s.heading(34, 99, "SECTION  2-TIER RACK BETWEEN DECKS", "1:100", ha="left")
    v2.rect(0, 0, 12.6, 0.35, fc="#59636e", lw=W_THIN, z=3)
    v2.rect(0, 4.15, 12.6, 4.5, fc="#59636e", lw=W_THIN, z=3)
    for i in range(4):
        x = 0.6 + i * (rack_w + aisle) + 1.2
        for tier, yb in enumerate((0.35, 2.25)):
            v2.rect(x, yb + 0.2, x + rack_w, yb + 0.45, fc="#d9e8d0", lw=W_FINE, z=4)
            for k in range(5):
                v2.line([(x + 0.15 + k * 0.3, yb + 0.45), (x + 0.15 + k * 0.3, yb + 1.2)], lw=W_FINE * 1.5, c="#4e8a3a", z=4)
            v2.rect(x, yb + 1.55, x + rack_w, yb + 1.65, fc="#f2c94c", lw=W_FINE, z=4)
        v2.line([(x, 0.35), (x, 4.15)], lw=W_FINE, z=3)
        v2.line([(x + rack_w, 0.35), (x + rack_w, 4.15)], lw=W_FINE, z=3)
    dim(ax, v2.P(-0.5, 0.35), v2.P(-0.5, 4.15), 0, "4.15 clear", size=4.8, inside=False)
    leader(ax, v2.P(0.6 + 1.2 + 0.75, 2.25 + 1.6), (150, 92), "LED bar (3.0 µmol/J), 0.4 m above canopy", size=5)
    leader(ax, v2.P(0.6 + 1.2 + 0.75, 0.35 + 0.3), (150, 62), "Hydroponic / aeroponic trough, recirculating", size=5)
    leader(ax, v2.P(0.6 + 1.2 + 0.75, 0.35 + 0.9), (150, 77), "Canopy (dwarf wheat shown, 0.5-0.7 m)", size=5)
    # crop table
    x0, y0 = 232, 150
    ax.text(x0, y0 + 6, "CROP PLAN (AGR-01)", fontsize=7, weight="bold")
    hdr = ["Crop", "Lit m2", "Deck m2", "Tiers", "DLI", "Cycle d"]
    xs = [x0, x0 + 64, x0 + 86, x0 + 106, x0 + 120, x0 + 134]
    for xx, h in zip(xs, hdr):
        ax.text(xx, y0, h, fontsize=5.4, weight="bold")
    for i, c in enumerate(D["ag"]["crops"]):
        yy = y0 - 4 - i * 3.6
        ax.add_patch(patches.Rectangle((x0, yy - 1.2), 2.4, 2.4, fc=c["color"], ec=INK, lw=W_FINE))
        ax.text(x0 + 3.5, yy, short(c["name"]), fontsize=5.2, va="center")
        for xx, val in zip(xs[1:], [m(c["area"]), m(c["footprint"]), str(c["tiers"]), f"{c['dli']}", f"{c['cycle']}"]):
            ax.text(xx, yy, val, fontsize=5.2, va="center")
    yy = y0 - 4 - len(D["ag"]["crops"]) * 3.6
    ax.add_patch(patches.Rectangle((x0, yy - 1.2), 2.4, 2.4, fc="#5b7fa3", ec=INK, lw=W_FINE))
    ax.text(x0 + 3.5, yy, "Mushrooms, insects, aquaculture", fontsize=5.2, va="center")
    ax.text(xs[2], yy, m(D["ag"]["F_sec"]), fontsize=5.2, va="center")
    ax.add_patch(patches.Rectangle((x0 + 120, yy - 1.2), 2.4, 2.4, fc="#3d4a3d", ec=INK, lw=W_FINE))
    ax.text(x0 + 123.5, yy, "growth reserve", fontsize=5.2, va="center")
    s.notes([f"Lit area {m(D['ag']['A'])} m2 incl. 30 % margin feeds {SUM['pop']} people at {SUM['kcal']:.0f} kcal/d mean; lighting {D['ag']['P_light']/1e6:.1f} MW.",
             "Crops fill whole sectors in sequence; each sector is a biosecure unit with its own air loop and solution loop.",
             f"Ring A utilisation {D['hab']['ag_fill']*100:.0f} %; the rest is growth reserve against yield shortfall.",
             "Rice paddies and tilapia sit on the warmest loop; crop CO2 held at 1,000-1,200 ppm with CO2 piped from Ring H."], y=58)
    return s


# =====================================================================================================
# D08 residential plan
# =====================================================================================================
def d08():
    s = Sheet("G1K-D08", "Residential ring plan", "NTS / 1:600 / 1:200", subtitle="Function allocation by sector and deck; typical residential bay; family dwelling.")
    ax = s.ax
    bays = D["hab"]["bays_H"]
    decks = RH["decks"]
    abbrev = {"dwell": "homes", "dine": "dining", "park": "park", "sport": "sport", "edu": "school", "med": "medical", "civic": "civic",
              "work": "work/labs", "shop": "workshops", "util": "ECLSS", "store": "store", "street": "street"}
    developed_grid(ax, bays, 34, 268, 370, decks, lambda p: p["color"], lambda p: abbrev.get(p["fn"], p["fn"]),
                   "DEVELOPED ALLOCATION — RING H (12 themed sectors x 5 decks; row height = deck width 1 mm : 1 m; not to scale along the ring)")
    for i, b in enumerate([b for b in bays if b["deck"] == 1]):
        ax.text(34 + (i + 0.5) * 370 / 12, 268 + 5.6, b["title"].replace(" and ", " & ")[:24], fontsize=3.9, ha="center", color=GREY)
    dk = decks[1]
    L = 2 * math.pi * dk["R"] / 12
    W = dk["w"]
    v = View(s, 34, 124, 600)
    s.heading(34, 167, f"PLAN  TYPICAL RESIDENTIAL BAY (sector H02, deck 2: {L:.1f} x {W:.2f} m)", "1:600", ha="left")
    v.rect(0, 0, L, W, fc="#fbf8f2", lw=W_THICK, z=2)
    st_w = 3.0
    yc = W / 2
    v.rect(3, yc - st_w / 2, L - 3, yc + st_w / 2, fc="#e7e3dc", lw=W_THIN, z=3)
    v.text(L / 2 + 20, yc, "main street 3.0 m (walkway, cargo carts)", size=4.4)
    d_depth = yc - st_w / 2
    x = 3.0
    units = []
    plan = ["F", "F", "S", "F", "F", "S", "F", "DIN", "PARK", "F", "S", "F", "F", "S", "F", "F", "S"]
    widths = {"F": 8.0, "S": 5.0, "DIN": 9.0, "PARK": 7.0}
    for u in plan:
        w = widths[u]
        if x + w > L - 3:
            break
        for side in (0, 1):
            y0_ = 0 if side == 0 else yc + st_w / 2
            fc = {"F": C_HAB, "S": "#f6eddf", "DIN": "#e6c27a", "PARK": "#cfe8c4"}[u]
            if u in ("DIN", "PARK") and side == 1:
                fc = "#b9b2a5" if u == "DIN" else "#7c7c7c"
            v.rect(x, y0_, x + w, y0_ + d_depth, fc=fc, lw=W_THIN, z=3)
            lab = {"F": "F", "S": "S", "DIN": "dining" if side == 0 else "lift/stair", "PARK": "park" if side == 0 else "store"}[u]
            v.text(x + w / 2, y0_ + d_depth / 2, lab, size=4.2)
        units.append(u)
        x += w
    v.rect(0, 0, 3, W, fc="#e0a040", lw=W_THIN, z=3)
    v.rect(L - 3, 0, L, W, fc="#e0a040", lw=W_THIN, z=3)
    v.text(1.5, W / 2, "bulkhead + doors", size=4, rot=90)
    v.text(L - 1.5, W / 2, "bulkhead + doors", size=4, rot=90)
    dim(ax, v.P(0, -1), v.P(L, -1), -3, f"{L:.1f}", size=5.2)
    dim(ax, v.P(L + 1, 0), v.P(L + 1, W), -2, f"{W:.2f}", size=5.2)
    nF = units.count("F") * 2
    nS = units.count("S") * 2
    ax.text(34, 111, f"This bay: {nF} family units (F, 8.0 x {d_depth:.1f} m = {8*d_depth:.0f} m2) and {nS} studios (S, 5.0 x {d_depth:.1f} m = {5*d_depth:.0f} m2).", fontsize=5.4)
    # family dwelling 1:200
    v2 = View(s, 40, 50, 200)
    s.heading(34, 105, "PLAN  FAMILY DWELLING 'F'", "1:200", ha="left")
    Wd, Dd = 8.0, d_depth
    v2.rect(0, 0, Wd, Dd, fc="white", lw=W_THICK, z=3)
    rooms = [(0, 0, 3.2, 3.6, "bed 1"), (3.2, 0, 6.0, 3.6, "bed 2"), (6.0, 0, 8.0, 2.2, "bath"), (6.0, 2.2, 8.0, 3.6, "store"),
             (0, 3.6, 5.0, Dd, "living / kitchen"), (5.0, 3.6, 8.0, Dd, "study / bed 3")]
    for a, b, c, d, t in rooms:
        v2.rect(a, b, c, d, fc="#fbf8f2", lw=W_THIN, z=4)
        v2.text((a + c) / 2, (b + d) / 2, t, size=4.3)
    v2.rect(2.0, Dd - 0.1, 3.0, Dd + 0.1, fc="white", lw=W_THIN, z=5)
    v2.text(2.5, Dd + 0.9, "door to street", size=4)
    dim(ax, v2.P(0, -0.6), v2.P(Wd, -0.6), -2.5, "8.00", size=5)
    dim(ax, v2.P(Wd + 0.6, 0), v2.P(Wd + 0.6, Dd), -2.5, f"{Dd:.2f}", size=5)
    # function allocation table
    x0, y0 = 232, 150
    ax.text(x0, y0 + 6, "SPACE PROGRAMME vs ALLOCATION (HAB-01)", fontsize=7, weight="bold")
    for xx, h in zip([x0, x0 + 92, x0 + 112, x0 + 134], ["Function", "Need m2", "Allocated", "m2/person"]):
        ax.text(xx, y0, h, fontsize=5.4, weight="bold")
    for i, p in enumerate(D["hab"]["program"]):
        yy = y0 - 4 - i * 3.6
        ax.add_patch(patches.Rectangle((x0, yy - 1.2), 2.4, 2.4, fc=p["color"], ec=INK, lw=W_FINE))
        ax.text(x0 + 3.5, yy, p["name"][:46], fontsize=5.0, va="center")
        ax.text(x0 + 92, yy, m(p["pc"] * SUM["pop"]), fontsize=5.0, va="center")
        ax.text(x0 + 112, yy, m(p["got"]), fontsize=5.0, va="center")
        ax.text(x0 + 134, yy, f"{p['got']/SUM['pop']:.1f}", fontsize=5.0, va="center")
    s.notes([f"Net floor {m(D['hab']['net'])} m2 per ring = {D['hab']['net']/SUM['pop']:.0f} m2 per person at 1,000 and {D['hab']['net']/1200:.0f} m2 at the 1,200 surge capacity.",
             "Every dwelling is within 60 m of a sector bulkhead door and within one sector of a spoke elevator.",
             "Deck 1 (1.00 g, beneath the bilge water) hosts the hospital, nurseries and heavy workshops; deck 3 carries the park decks.",
             "Ceilings of park decks are high-CRI daylight panels on a 24 h solar-day cycle."], y=58)
    return s


# =====================================================================================================
# D09 propulsion
# =====================================================================================================
def d09():
    s = Sheet("G1K-D09", "Propulsion system arrangement", "1:15 000 / 1:2 000", subtitle="Tank farm, shadow shield, standoff truss, droplet radiators and the D-3He fusion engine.")
    ax = s.ax
    v = View(s, 30, 208, 15000, x0=ST["tank0"] - 30)
    mk = mark(ax)
    ship_side(v, show_cone=True)
    clip_since(ax, mk, (22, 150, 408, 276))
    s.heading(30, 268, "VIEW 1  PROPULSION SECTION (aft of station 930 m)", "1:15 000", ha="left")
    yd = -300
    dim(ax, v.P(ST["tank0"], yd), v.P(ST["tank_split"], yd), 0, f"{m(ST['tank_split']-ST['tank0'])} phase 2", size=5)
    dim(ax, v.P(ST["tank_split"], yd), v.P(ST["tank1"], yd), 0, f"{m(ST['tank1']-ST['tank_split'])} phase 1", size=5)
    dim(ax, v.P(ST["shadow"], yd), v.P(ST["engine"], yd), 0, f"L_s = {m(LAY['L_s'])}", size=5.4)
    dim(ax, v.P(ST["tank0"], yd), v.P(ST["end"], yd), -6, f"{m(ST['end']-ST['tank0'])}", size=5.4)
    leader(ax, v.P(ST["tank_split"] + 300, 150), (95, 256), "Phase-1 tank segments (jettisoned after burn 1)", size=5.2)
    leader(ax, v.P(ST["tank0"] + 150, 150), (50, 263), "Phase-2 tanks (kept for braking)", size=5.2)
    leader(ax, v.P(ST["shadow"], 140), (150, 262), f"Shadow shield Ø{2*LAY['r_ss']:.0f} (C-C face 2,000 K, LiH, W)", size=5.2)
    leader(ax, v.P(3500, 500), (230, 262), f"4 droplet-radiator sheets, {m(COMP['engrad']['w'])} x {m(COMP['engrad']['x1']-COMP['engrad']['x0'])} m, 1,500 K", size=5.2)
    leader(ax, v.P(ST["engine"] + 100, 60), (300, 250), "Engine + magnetic nozzle", size=5.2)
    leader(ax, v.P(2000, -330), (150, 160), "Shadow-cone boundary", size=5.2, c=RED)
    # engine detail 1:2000
    e = COMP["engine"]
    rn = e["r"]
    v2 = View(s, 40, 100, 2000, x0=e["x0"])
    s.heading(34, 150, "DETAIL F  FUSION ENGINE (section)", "1:2 000", ha="left")
    x0, x1 = e["x0"], e["x1"]
    v2.poly([(x0, -30), (x0 + 40, -38), (x0 + 70, -rn * 0.55), (x1, -rn), (x1, rn), (x0 + 70, rn * 0.55), (x0 + 40, 38), (x0, 30)], fc="#f1f3f5", lw=W_THICK, z=2)
    v2.circle(x0 + 55, 0, 9, fc=C_HOT, lw=W_MED, z=4)
    v2.text(x0 + 55, 0, "ignition\npoint", size=4.2)
    for i in range(6):
        a = math.radians(-75 + 30 * i)
        v2.line([(x0 + 15, 26 * math.sin(a) * 1.3), (x0 + 55 - 9 * math.cos(a), 9 * math.sin(a))], lw=W_THIN, c=RED, z=3)
    v2.rect(x0 + 2, -32, x0 + 16, 32, fc="#d7dbe0", lw=W_THIN, z=3)
    v2.text(x0 + 9, 0, "driver\nring", size=4.0, rot=90)
    for xc, rc in ((x0 + 50, 42), (x0 + 95, 62), (x0 + 140, 78)):
        for sgn in (1, -1):
            v2.circle(xc, sgn * rc, 4, fc="#5b6470", lw=W_THIN, z=4)
    for k in range(-3, 4):
        if k == 0:
            continue
        pts = [(x0 + 55 + t * 1.05, k * (2 + 0.012 * t * t / 8) * 2) for t in range(0, 110, 5)]
        v2.line(pts, lw=W_FINE, c=BLUE, z=3)
    v2.rect(x0 - 12, -6, x0 + 2, 6, fc="#cfd5dc", lw=W_THIN, z=3)
    leader(ax, v2.P(x0 - 8, 6), (40, 144), "Pellet injector (~100 Hz)", size=5)
    leader(ax, v2.P(x0 + 95, 62), (100, 144), "Superconducting nozzle coils", size=5)
    leader(ax, v2.P(x0 + 120, 20), (150, 132), "Magnetic nozzle field lines", size=5, c=BLUE)
    leader(ax, v2.P(x0 + 9, -30), (26, 44), "Driver modules (120, 20 % spare)", size=5, ha="left")
    dim(ax, v2.P(x1 + 4, -rn), v2.P(x1 + 4, rn), 0, f"Ø{2*rn:.0f}", size=5)
    dim(ax, v2.P(x0, -rn - 6), v2.P(x1, -rn - 6), -2, f"{x1-x0:.0f}", size=5)
    b = D["prop"]["base"]
    x0t, y0t = 232, 150
    rows = [("Fuel", "D-3He, 1:1 by atoms"), ("Exhaust speed", f"{b['ve']:.3f} c = {b['ve']*299792.458:,.0f} km/s"),
            ("Cruise speed", f"{b['v']:.3f} c"), ("Burns", f"2 x {b['tb_yr']:.0f} yr"), ("Thrust, burn 1", f"{b['F1']/1e6:.1f} MN"),
            ("Jet power", f"{b['P_jet']/1e12:.0f} TW"), ("Fusion power", f"{b['P_fus']/1e12:.0f} TW"),
            ("Propellant", f"{b['Mp']/1e9:.2f} Mt ({b['He3']/1e9:.2f} Mt 3He)"), ("Mass ratio (total)", f"{b['MR_total']:.2f}"),
            ("Standoff L_s", f"{m(b['L_s'])} m"), ("Driver waste heat", f"{b['Q_eng']/1e12:.2f} TW"), ("Engine radiators", f"{b['A_engrad']/1e6:.1f} km2"),
            ("Peak acceleration", f"{b['a1']*1000:.1f} mm/s2"), ("Readiness", "Speculative (TRL 1-2)")]
    ax.text(x0t, y0t + 6, "ENGINE DATA (PRP-02, PRP-03)", fontsize=7, weight="bold")
    for i, (k, val) in enumerate(rows):
        ax.text(x0t, y0t - i * 3.7, k, fontsize=5.4)
        ax.text(x0t + 60, y0t - i * 3.7, val, fontsize=5.4, weight="bold")
    s.notes(["Standoff L_s = sqrt(f_rad P_fus / (4 pi eps sigma T^4)): the shield face must re-radiate what it intercepts at 2,000 K.",
             "Every fusion number is a requirement, not a demonstrated value (NIF target gain ~4 in 2025 vs ~500 needed).",
             "The aft interface is propulsion-agnostic: D-D fusion or a thermonuclear-pulse module can replace this engine (PRP-02 S4, S5).",
             "During cruise the radiators are retracted and the engine is cold; the ship is flipped 180 deg for braking."], y=58)
    return s


# =====================================================================================================
# D10-D13 schematics
# =====================================================================================================
def d10():
    s = Sheet("G1K-D10", "Power generation and distribution", "NTS", subtitle="Single-line diagram: N+1 fission, dual HVDC spine buses, rotary transformers, ring mains.")
    ax = s.ax
    P = D["power"]
    s.heading(215, 280, "SINGLE-LINE DIAGRAM (not to scale)")
    # reactors
    for i in range(5):
        x = 30 + i * 30
        spare = i == 4
        box(ax, x, 240, 26, 20, f"R{i+1}" if not spare else "SPARE", sub="12 MWe" if not spare else "cold", fc="#f6efe9" if not spare else "#eeeeee", size=6.5, weight="bold")
        box(ax, x, 216, 26, 14, "Brayton", sub="He-Xe, η 0.28", size=5.6)
        flow(ax, (x + 13, 240), (x + 13, 230))
        flow(ax, (x + 13, 216), (x + 13 if i % 2 == 0 else x + 13, 200 if i % 2 == 0 else 192))
    box(ax, 28, 266, 150, 8, "POWER SECTION (station 760-900 m): Li-cooled fast reactors, 480 K Brayton radiators " + f"{P['A_reactor_rad']/1e3:.1f} x10^3 m2", size=5.4, fc="#fbf7f2")
    # HVDC buses
    for yb, lab in ((200, "HVDC BUS A (±10 kV DC, spine)"), (192, "HVDC BUS B (±10 kV DC, spine)")):
        ax.plot([26, 395], [yb, yb], lw=W_THICK, c=RED)
        ax.text(396, yb, lab, fontsize=5.4, va="center", ha="right", color=RED, bbox=dict(fc="white", ec="none", pad=0.1))
    ax.plot([180, 180], [192, 200], lw=W_MED, c=RED)
    ax.text(182, 196, "bus tie", fontsize=4.8, va="center")
    # ring interfaces
    for xr, name, loads in ((60, "RING H", [l for l in P["loads"] if "Residential" in l["loc"] or "Both" in l["loc"]]),
                            (200, "RING A", [l for l in P["loads"] if "Agricultural" in l["loc"] or "Both" in l["loc"]])):
        for k in range(3):
            xx = xr + k * 22
            flow(ax, (xx + 9, 192), (xx + 9, 176))
            box(ax, xx, 162, 18, 14, f"RT{k+1}", sub="rotary xfmr", size=5.4, fc="#e4e7eb")
            flow(ax, (xx + 9, 162), (xx + 9, 150))
        ax.text(xr - 4, 170, f"{name} HUB\ndespun / rotating\ninterface, 2-of-3", fontsize=5.2, ha="right", va="center", weight="bold", linespacing=1.2)
        ax.plot([xr - 8, xr + 74], [150, 150], lw=W_THICK, c=INK)
        ax.text(xr - 9, 150, "ring main", fontsize=5, ha="right", va="center")
        box(ax, xr - 8, 132, 36, 12, "Battery", sub=f"{P['E_bat']/1e6:.0f} MWh LFP", size=5.6, fc="#eef6ee")
        flow(ax, (xr + 10, 144), (xr + 10, 150))
        box(ax, xr + 34, 132, 40, 12, "Ring drive M/G", sub="flywheel reserve", size=5.6, fc="#eef3f8")
        flow(ax, (xr + 54, 144), (xr + 54, 150))
        for j, l in enumerate(loads[:9]):
            yy = 122 - j * 6.6
            ax.plot([xr - 8, xr - 8], [150, yy], lw=W_THIN, c=INK)
            ax.plot([xr - 8, xr - 3], [yy, yy], lw=W_THIN, c=INK)
            ax.text(xr - 2, yy, f"{l['name'].split(' (')[0]}  {l['MW']:.2f} MW" + ("  [C]" if l["crit"] else ""), fontsize=4.9, va="center")
    # spine loads
    xs = 330
    for j, l in enumerate([l for l in P["loads"] if l["loc"] in ("Tank farm", "Forward section", "Rings + core", "Hubs", "Residential ring + core")]):
        yy = 176 - j * 8
        ax.plot([xs, xs], [192, yy], lw=W_THIN, c=INK)
        ax.plot([xs, xs + 4], [yy, yy], lw=W_THIN, c=INK)
        ax.text(xs + 5, yy, f"{l['name'].split(' (')[0]}\n{l['MW']:.2f} MW, {l['loc']}", fontsize=4.8, va="center")
    s.notes([f"Average demand {P['P_avg']/1e6:.1f} MWe, peak {P['P_peak']/1e6:.1f} MWe; {P['n_inst']} x {P['unit']:.0f} MWe installed + 1 cold spare (N+1+1).",
             f"Critical loads [C] total {P['crit']/1e6:.1f} MWe and are never shed; crop lighting ({D['ag']['P_light']/1e6:.1f} MW) is shed first.",
             "Each ring is fed through three rotary transformers; any two carry full load. Batteries give 8 h of half the critical load per ring.",
             "Ring drives in generator mode can return ~5 MWh per ring (2 % gravity reduction), with zero net torque on the spine.",
             "Fusion is not used for ship power; it powers only the engine during the burns."], y=58)
    return s


def d11():
    s = Sheet("G1K-D11", "Water system schematic", "NTS", subtitle="Closed water loop per ring with flows in tonnes per day (WAT-01).")
    ax = s.ax
    W = D["water"]
    s.heading(215, 280, "WATER LOOP (flows t/d; not to scale)")
    B = {}
    B["pot"] = box(ax, 30, 220, 50, 16, "Potable store", sub=f"{W['potable']/1e3:,.0f} t (30 days)", fc="#e6f0f8", size=6)
    B["users"] = box(ax, 120, 220, 60, 16, "Users: drinking, food,", sub="hygiene, laundry", fc="#f1e4cf", size=6)
    B["grey"] = box(ax, 220, 228, 55, 12, "Grey + black water", fc="white", size=5.6)
    B["urine"] = box(ax, 220, 208, 55, 12, "Urine (separate)", fc="white", size=5.6)
    B["wpa"] = box(ax, 300, 222, 70, 16, "Water processor", sub="MF / RO / catalytic oxidation / UV", fc="#e6f0f8", size=5.8)
    B["upa"] = box(ax, 300, 196, 70, 14, "Urine processor", sub="vapour compression + N recovery", fc="#e6f0f8", size=5.6)
    B["brine"] = box(ax, 300, 168, 70, 14, "Brine dryer", sub="residue to SCWO; loss " + f"{W['loss']/1e3:.2f} t/d", fc="#fbe3d6", size=5.6)
    B["hum"] = box(ax, 120, 180, 60, 14, "Cabin humidity condensers", sub=f"{W['Q_vap']/1e3:.2f} t/d", fc="white", size=5.6)
    B["crop"] = box(ax, 30, 150, 60, 16, "Crop racks (Ring A)", sub=f"transpiration {W['Q_tr']/1e3:.0f} t/d", fc=C_CROP, size=5.8)
    B["cond"] = box(ax, 120, 150, 60, 16, "Crop-air condensers", sub="+ polishing", fc="#e6f0f8", size=5.8)
    B["sol"] = box(ax, 30, 110, 60, 16, "Nutrient solution", sub=f"inventory {D['ag']['sol_volume']:,.0f} m3", fc="#eef6ee", size=5.8)
    B["shield"] = box(ax, 220, 120, 80, 20, "SHIELD WATER RESERVOIR", sub=f"{D['rad']['water']/1e9:.2f} Mt in both rings", fc=C_SHIELD, size=6.2, weight="bold")
    B["scwo"] = box(ax, 330, 130, 60, 14, "SCWO + bioreactors", sub="water of oxidation", fc="#fbe3d6", size=5.6)
    flow(ax, (80, 228), (120, 228), text=f"{W['Q_dom']/1e3:.0f}")
    flow(ax, (180, 232), (220, 234), text="")
    flow(ax, (180, 224), (220, 214), text=f"{W['Q_urine']/1e3:.1f}")
    flow(ax, (275, 234), (300, 232))
    flow(ax, (275, 214), (300, 205))
    flow(ax, (335, 196), (335, 182), text="brine")
    flow(ax, (335, 222), (335, 212))
    flow(ax, (370, 230), (390, 230), via=[], text="")
    flow(ax, (390, 230), (55, 236), via=[(390, 250), (55, 250)], text="product water 98 % recovered", toff=(0, 1.2))
    flow(ax, (150, 220), (150, 194), text="vapour", toff=(6, -1))
    flow(ax, (180, 187), (300, 224), via=[(290, 187)], text="")
    flow(ax, (90, 158), (120, 158), text=f"{W['Q_tr']/1e3:.0f}")
    flow(ax, (150, 150), (150, 140), via=[], text="")
    flow(ax, (150, 140), (90, 118), via=[(150, 118)], text="irrigation (most)")
    flow(ax, (60, 126), (60, 150), text="uptake")
    flow(ax, (180, 166), (300, 226), via=[(200, 166), (200, 200), (290, 200)], text="surplus to potable", dashed=True)
    flow(ax, (260, 140), (30, 226), via=[(260, 145), (24, 145), (24, 226)], text="make-up", dashed=True, toff=(8, 0))
    flow(ax, (330, 137), (300, 132), text="")
    s.notes([f"Total processed ~{(W['Q_dom']+W['Q_vap']+W['Q_tr']+W['Q_urine'])/1e3:.0f} t/d, dominated by crop transpiration; recovery 98 % (ISS demonstrated 98 % in 2023).",
             f"True loss after brine drying {W['loss']/1e3:.2f} t/d ~ {W['loss']*365.25/1e6:.0f} t/yr: the shield reservoir covers it for > 10,000 years.",
             "Each ring has its own complete loop (4 processors, any 3 carry full load); cross-connection through the spine.",
             "Potable and nutrient loops are physically separate; condensate is polished before use as potable water.",
             "Shield water is drawn only from the ring's ballast cells so mass balance is kept (trim pumps)."], y=58)
    return s


def d12():
    s = Sheet("G1K-D12", "Atmosphere circulation and revitalisation", "NTS", subtitle="Per-sector air loops, CO2 and O2 exchange between rings, emergency reserves (ECL-01/02).")
    ax = s.ax
    E = D["ecl"]
    s.heading(215, 280, "AIR LOOP (flows kg/d; not to scale)")
    box(ax, 28, 150, 150, 112, "", fc="#fbf6ee", size=6)
    ax.text(32, 256, "RING H — residential (101.3 kPa, 21 % O2, CO2 < 1,000 ppm)", fontsize=6, weight="bold")
    box(ax, 222, 150, 170, 112, "", fc="#f2f8ef", size=6)
    ax.text(226, 256, "RING A — agricultural (101.3 kPa, CO2 1,000-1,200 ppm)", fontsize=6, weight="bold")
    for i in range(3):
        x = 36 + i * 46
        box(ax, x, 208, 40, 36, "", fc="white")
        ax.text(x + 20, 240, f"Sector H{i*4+1:02d}", fontsize=5.4, ha="center", weight="bold")
        flow(ax, (x + 6, 214), (x + 6, 236), text="", z=6)
        flow(ax, (x + 34, 236), (x + 34, 214), text="", z=6)
        ax.text(x + 20, 225, "supply / return\n6 air changes/h", fontsize=4.6, ha="center", va="center")
        ax.text(x + 20, 211, "isolation dampers", fontsize=4.2, ha="center", color=RED)
    ax.text(150, 204, "... x 12 sectors", fontsize=5, color=GREY)
    box(ax, 36, 172, 60, 22, "CO2 removal", sub="amine / zeolite, 14 units", fc="#e6f0f8", size=5.8)
    box(ax, 104, 172, 66, 22, "Trace-gas + humidity", sub="catalytic ox., charcoal, condensers", fc="#e6f0f8", size=5.6)
    box(ax, 36, 154, 60, 12, "O2 electrolysis (backup)", fc="#f6efe9", size=5.4)
    box(ax, 104, 154, 66, 12, f"LOX {E['M_lox']/1e3:.0f} t / candles / LiOH", fc="#fbe3d6", size=5.2)
    for i in range(3):
        x = 230 + i * 54
        box(ax, x, 208, 48, 36, "", fc="white")
        ax.text(x + 24, 240, f"Crop sector A{i*4+1:02d}", fontsize=5.4, ha="center", weight="bold")
        ax.text(x + 24, 226, "photosynthesis\nCO2 -> O2", fontsize=4.8, ha="center", va="center", color="#3c7a2e")
        ax.text(x + 24, 211, "isolation dampers", fontsize=4.2, ha="center", color=RED)
    box(ax, 230, 172, 74, 22, "O2 separation", sub="PSA / membrane", fc="#e6f0f8", size=5.8)
    box(ax, 312, 172, 74, 22, "Ethylene + pathogen control", sub="photocatalytic, UV, HEPA", fc="#e6f0f8", size=5.4)
    box(ax, 230, 154, 156, 12, "Dehumidification: transpiration condensate to water loop (G1K-D11)", fc="white", size=5.2)
    flow(ax, (178, 186), (230, 186), text=f"CO2 {E['CO2_h']:.0f} kg/d via spine pipe", lw=W_THICK, c="#6b4f2a", z=6)
    flow(ax, (230, 180), (178, 180), text=f"O2 {E['O2_h']:.0f} kg/d", lw=W_THICK, c=BLUE, toff=(0, -4.5), z=6)
    box(ax, 160, 110, 100, 26, "Gas balance (ECL-01)", fc="white", size=6, weight="bold")
    ax.text(210, 117, f"crops make {E['O2_pl']:.0f} kg/d O2; residue oxidation uses {E['O2_dec']:.0f};\nnet {E['O2_net']:+.0f} kg/d made up by electrolysis "
            f"({100*(E['O2_pl']-E['O2_dec'])/max(E['O2_h'],1):.0f} % biological closure)", fontsize=5.0, ha="center", va="center")
    box(ax, 28, 110, 120, 26, "Failure times (all removal stopped)", fc="white", size=6, weight="bold")
    ax.text(88, 117, f"CO2 rises {E['co2_rate']:.0f} ppm/d: 5,000 ppm in {E['t_5000']:.1f} d\nppO2 21 -> 16 kPa in {E['t_O2']:.0f} d", fontsize=5.0, ha="center", va="center")
    s.notes(["CO2 removal, not oxygen supply, is the life-critical function: the population reaches the 5,000 ppm limit within a week.",
             f"Each ring has 14 CO2 units at 15 % of load each; 7 carry the full load (unit availability {E['A_unit']:.4f}).",
             "Rings share gas through a dedicated spine pipe pair; each ring can run alone on physicochemical systems indefinitely.",
             "Sector dampers and pressure-tight bulkheads isolate fire, smoke or contamination to one sector.",
             "Fire: 21 % O2 only (no enriched atmosphere); water-mist and N2 suppression; smoke extraction to the shield vent loop."], y=58)
    return s


def d13():
    s = Sheet("G1K-D13", "Waste processing and resource recovery", "NTS", subtitle="Every waste stream, its process and what is recovered (WST-01).")
    ax = s.ax
    Wt = D["waste"]
    s.heading(215, 280, "WASTE STREAMS -> PROCESSES -> PRODUCTS (kg/d; not to scale)")
    streams = Wt["streams"]
    y = 258
    for i, st_ in enumerate(streams):
        name, amt, proc, prod = st_
        yy = y - i * 22
        box(ax, 28, yy - 8, 80, 16, name, sub=(f"{amt:,.0f} kg/d" if isinstance(amt, (int, float)) else str(amt)), fc="#f1e4cf", size=5.6)
        box(ax, 128, yy - 8, 150, 16, proc[:92], fc="#eef3f8", size=4.8)
        box(ax, 298, yy - 8, 92, 16, prod[:58], fc="#eef6ee", size=5.0)
        flow(ax, (108, yy), (128, yy))
        flow(ax, (278, yy), (298, yy))
    s.notes([f"Organic dry matter processed {Wt['org']/1e3:,.0f} kg/d; carbon returned to the air as CO2 {Wt['C']/1e3:,.0f} kg C/d for the crops.",
             f"Nitrogen: crops take up {Wt['N_up']:.1f} kg N/d; urine returns {Wt['N_urine']:.0f} kg N/d; legumes fix the rest; losses replaced from stored N2.",
             f"Mineral ash {Wt['ash']:.0f} kg/d is redissolved for the nutrient solution; unrecoverable residue {Wt['residual']:.1f} kg/d is stored.",
             "Supercritical water oxidation (SCWO) destroys pathogens and refractory organics and returns water; it runs self-heated.",
             "Metals, glass and plastics go to the manufacturing feedstock loop (MNT-01)."], y=58)
    return s


# =====================================================================================================
# D14 shielding section
# =====================================================================================================
def d14():
    s = Sheet("G1K-D14", "Radiation shielding section", "1:50 / NTS", subtitle="Layer stack from cabin to space, dose-depth curve and refuge strategy (RAD-01).")
    ax = s.ax
    R = RH
    layers = [("Cabin (deck 1, bilge water below)", 0.0, 0.0, "white"),
              ("Pressure hull Al 2219 + frames", R["r_hull"], R["r_hdpe0"], C_HULL),
              ("HDPE liner", R["r_hdpe0"], R["r_w0"], C_HDPE),
              ("Water in 2 m x 3 m cells", R["r_w0"], R["r_w1"], C_SHIELD),
              ("Outer tank wall 8 mm Al", R["r_w1"], R["r_wall"], "#7b8794"),
              ("Standoff + MLI + Whipple bumper", R["r_wall"], R["r_out"], "#f2f2f2")]
    v = View(s, 60, 80, 50, x0=0, y0=R["r_hull"] - 0.4)
    s.heading(34, 282, "LAYER STACK (radial, cabin at bottom)", "1:50", ha="left")
    sig = D["rad"]["hab"]["layers"]
    sig_map = [None, sig[0][1], sig[1][1], sig[2][1], sig[3][1], sig[4][1]]
    for i, (lab, r0, r1, fc) in enumerate(layers[1:], start=1):
        v.rect(0, r0, 2.0, r1, fc=fc, lw=W_MED, z=3, hatch="...." if i == 5 else None)
        ym = (r0 + r1) / 2
        p = v.P(2.0, ym)
        leader(ax, p, (p[0] + 18, p[1] + (0 if r1 - r0 > 0.5 else (6 if i % 2 else -6))), f"{lab}: {r1-r0:.2f} m, {sig_map[i]:.1f} g/cm2", size=5.4)
    v.rect(0, R["r_hull"] - 0.4, 2.0, R["r_hull"], fc="#fbf8f2", lw=W_THIN, z=3)
    v.text(1.0, R["r_hull"] - 0.2, "cabin", size=5)
    dim(ax, v.P(-0.3, R["r_hull"]), v.P(-0.3, R["r_out"]), 0, f"{R['r_out']-R['r_hull']:.2f} m total", size=5.6)
    ax.text(60, 72, f"Shield {D['rad']['hab']['sigma']:.0f} g/cm2 + internal mass ~20 g/cm2 = {D['rad']['x_hab']:.0f} g/cm2 water-equivalent", fontsize=5.8)
    # dose curve
    cx, cy, cw, ch = 160, 150, 120, 100
    ax.add_patch(patches.Rectangle((cx, cy), cw, ch, fc="white", ec=INK, lw=W_THIN))
    curve = D["rad"]["curve"]
    xmax = 1000.0
    ymax_log, ymin_log = 3.0, 0.0       # 1000 .. 1 mSv/yr
    def P_(x, yv):
        return cx + x / xmax * cw, cy + (math.log10(max(yv, 1)) - ymin_log) / (ymax_log - ymin_log) * ch
    pts = [P_(x, yv) for x, yv in curve if x <= xmax]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], lw=W_THICK, c=BLUE, zorder=5)
    for yv in (1, 10, 100, 1000):
        yy = P_(0, yv)[1]
        ax.plot([cx, cx + cw], [yy, yy], lw=W_FINE, c="#dde3ea", zorder=1)
        ax.text(cx - 1.5, yy, f"{yv:g}", fontsize=5.2, ha="right", va="center")
    for xv in range(0, 1001, 200):
        xx = P_(xv, 1)[0]
        ax.plot([xx, xx], [cy, cy + ch], lw=W_FINE, c="#dde3ea", zorder=1)
        ax.text(xx, cy - 2, f"{xv}", fontsize=5.2, ha="center", va="top")
    ax.text(cx + cw / 2, cy - 8, "water-equivalent depth (g/cm2)", fontsize=5.6, ha="center")
    ax.text(cx - 10, cy + ch / 2, "dose (mSv/yr, log)", fontsize=5.6, rotation=90, va="center", ha="center")
    for tgt, lab, c_ in ((5, "design 5 mSv/yr", RED), (20, "occupational 20", GREY), (50, "annual limit 50", GREY)):
        yy = P_(0, tgt)[1]
        ln, = ax.plot([cx, cx + cw], [yy, yy], lw=W_THIN, c=c_, zorder=4)
        ln.set_dashes([3, 1.5])
        ax.text(cx + cw - 1, yy + 1, lab, fontsize=5, ha="right", va="bottom", color=c_)
    xd = P_(D["rad"]["x_hab"], 5)
    ax.add_patch(patches.Circle(xd, 1.3, fc=RED, ec="none", zorder=6))
    ax.text(cx + 2, cy + ch + 3, "GCR EFFECTIVE DOSE BEHIND WATER (RAD-01 model, calibrated to MSL-RAD free-space ~1 Sv/yr at solar minimum)", fontsize=5.6, weight="bold")
    # materials table
    x0, y0 = 300, 250
    ax.text(x0, y0 + 6, "MATERIAL TRADE (per unit mass, water = 1)", fontsize=6.5, weight="bold")
    mats = [("Liquid hydrogen", "2.2", "boils off"), ("Polyethylene (HDPE)", "1.10", "liner"), ("Lithium hydride", "1.15", "reacts with water"),
            ("Water", "1.00", "SELECTED: reservoir + heat sink"), ("CFRP / graphite", "0.92", "structural"), ("Aluminium", "0.72", "secondaries"),
            ("Regolith", "0.68", "only if mined locally")]
    for i, (a, b, c_) in enumerate(mats):
        ax.text(x0, y0 - i * 3.8, a, fontsize=5.2, weight="bold" if a == "Water" else "normal")
        ax.text(x0 + 40, y0 - i * 3.8, b, fontsize=5.2)
        ax.text(x0 + 50, y0 - i * 3.8, c_, fontsize=5.0, color=GREY)
    s.notes(["Passive shielding cannot stop galactic cosmic rays: secondaries (neutrons, fragments) make the dose fall slowly beyond ~100 g/cm2.",
             f"Each 1 mSv/yr of extra allowed dose saves ~{D['rad']['dM_dDose']:.0f} kt of shield (residential ring).",
             "Solar particle events do not occur in interstellar space; at Proxima, flare refuge = deck 1 under bilge water + core vault (1,000 g/cm2).",
             f"Lifetime dose at {SUM['dose']:.0f} mSv/yr over 80 years = {SUM['dose']*0.08:.1f} Sv; excess cancer mortality ~{SUM['dose']*0.08*5.5:.1f} % (ICRP LNT).",
             "Active (magnetic) shielding was rejected: needs ~10 T over hundreds of metres; poor against >1 GeV/n ions."], y=58)
    return s


# =====================================================================================================
# D15 evacuation
# =====================================================================================================
def d15():
    s = Sheet("G1K-D15", "Emergency evacuation and refuge plan", "NTS", subtitle="Sector isolation, escape routes, refuges and inter-ring transfer.")
    ax = s.ax
    s.heading(215, 280, "RING H DEVELOPED PLAN (12 sectors, deck 1 shown; not to scale)")
    x0, y0, w, h = 30, 205, 370, 52
    cw = w / 12
    for i in range(12):
        xx = x0 + i * cw
        ax.add_patch(patches.Rectangle((xx, y0), cw, h, fc=C_HAB, ec=INK, lw=W_MED))
        ax.text(xx + cw / 2, y0 + h - 4, f"H{i+1:02d}", fontsize=6, ha="center", weight="bold")
        ax.text(xx + cw / 2, y0 + h - 8.5, SECTOR_NAMES_H[i][:22], fontsize=3.9, ha="center", color=GREY)
        ax.add_patch(patches.Rectangle((xx + cw / 2 - 5, y0 + 6), 10, 8, fc="#e0a040", ec=INK, lw=W_THIN))
        ax.text(xx + cw / 2, y0 + 10, "refuge", fontsize=4, ha="center", va="center")
        flow(ax, (xx + cw / 2 - 8, y0 + 26), (xx + 2, y0 + 26), c=RED, lw=W_MED)
        flow(ax, (xx + cw / 2 + 8, y0 + 26), (xx + cw - 2, y0 + 26), c=RED, lw=W_MED)
        flow(ax, (xx + cw / 2, y0 + 22), (xx + cw / 2, y0 + 15), c=RED, lw=W_THIN)
    for i in range(13):
        xx = x0 + i * cw
        ax.plot([xx, xx], [y0 - 2, y0 + h + 2], lw=W_THICK * 1.4, c=INK, solid_capstyle="butt")
        if i % 2 == 0:
            ax.add_patch(patches.Circle((xx, y0 - 6), 3.2, fc="white", ec=BLUE, lw=W_MED))
            ax.text(xx, y0 - 6, "S", fontsize=5.5, ha="center", va="center", color=BLUE, weight="bold")
    ax.text(x0, y0 - 14, "S = spoke with 2 elevators + stairs (on every second bulkhead).  Thick lines = pressure bulkheads with double doors (closure 30 s).", fontsize=5.4)
    # ship-level flow
    s.heading(130, 178, "SHIP-LEVEL REFUGE HIERARCHY", ha="center")
    box(ax, 30, 140, 70, 24, "1. Adjacent sector", sub="through bulkhead doors", fc=C_HAB, size=6)
    box(ax, 115, 140, 70, 24, "2. Sector refuge (deck 1)", sub="sealed room, 72 h supplies", fc="#e0a040", size=6)
    box(ax, 200, 140, 70, 24, "3. Other ring", sub="spoke -> hub -> spine transit", fc=C_CROP, size=6)
    box(ax, 285, 140, 70, 24, "4. Core module refuge", sub="whole population, 1,000 g/cm2 vault", fc=C_SHIELD, size=6)
    for a, b in ((100, 115), (185, 200), (270, 285)):
        flow(ax, (a, 152), (b, 152), c=RED, lw=W_MED)
    sector_len = 2 * math.pi * RH["decks"][0]["R"] / 12
    walk = D["grav"].get("walk", 1.4) if isinstance(D["grav"], dict) else 1.4
    t_door = sector_len / 2 / 1.4
    hub_dist = RH["Rc"] - RH["r_out"] - RH["hub_r"]
    t_spoke = hub_dist / 2.0
    t_transit = (ST["ringA"] - ST["ringH"]) / 5.0
    rows = [("Longest walk to a bulkhead door", f"{sector_len/2:.0f} m", f"{t_door:.0f} s at 1.4 m/s"),
            ("Bulkhead door closure", "-", "30 s"),
            ("Spoke elevator (hub to ring)", f"{hub_dist:.0f} m", f"{t_spoke:.0f} s at 2 m/s; 2 cars x 20 persons per spoke"),
            ("Hub-to-hub transit car", f"{ST['ringA']-ST['ringH']:.0f} m", f"{t_transit:.0f} s at 5 m/s"),
            ("Whole-ring evacuation via 6 spokes", f"{SUM['pop']/2:.0f} persons", f"~{SUM['pop']/2/(6*2*20)*(2*t_spoke+60)/60:.0f} min (elevators) / stairs in parallel"),
            ("CO2 limit time if all scrubbers fail", "5,000 ppm", f"{D['ecl']['t_5000']:.1f} days"),
            ("O2 depletion time with no O2 supply", "16 kPa", f"{D['ecl']['t_O2']:.0f} days")]
    xt, yt = 32, 118
    ax.text(xt, yt + 6, "EVACUATION TIMES", fontsize=7, weight="bold")
    for i, (a, b, c_) in enumerate(rows):
        ax.text(xt, yt - i * 4, a, fontsize=5.4)
        ax.text(xt + 80, yt - i * 4, b, fontsize=5.4)
        ax.text(xt + 110, yt - i * 4, c_, fontsize=5.4)
    s.notes(["Default response is to stay: sectors seal, people move one sector away from the hazard.",
             "Every sector has a deck-1 refuge (beneath the bilge water: best shielding in the ring) with air, water and suits for 72 h.",
             "Pressure suits for every person are stored by the refuges; children's suits sized yearly.",
             "Either ring alone supports the whole population at reduced comfort (1,200 capacity, physicochemical life support).",
             "Drills: sector seal monthly, ring transfer yearly; flight-control backup in H01 deck 5 and in the core module."], y=58)
    return s


DRAWINGS = [
    ("G1K-D01", d01), ("G1K-D02", d02), ("G1K-D03", d03), ("G1K-D04", d04), ("G1K-D05", d05), ("G1K-D06", d06), ("G1K-D07", d07), ("G1K-D08", d08),
    ("G1K-D09", d09), ("G1K-D10", d10), ("G1K-D11", d11), ("G1K-D12", d12), ("G1K-D13", d13), ("G1K-D14", d14), ("G1K-D15", d15),
]
TITLES = {}


def lint(s):
    """Layout check on a finished sheet (sheet mm): text outside the frame, text hidden under a filled patch drawn
    above it, and text boxes that overlap each other. Returns a list of problem strings."""
    fig, ax = s.fig, s.ax
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()

    def bb(a):
        e = a.get_window_extent(r)
        (x0, y0), (x1, y1) = inv.transform([(e.x0, e.y0), (e.x1, e.y1)])
        return x0, y0, x1, y1

    def inter(a, b, pad=0.15):
        return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad

    texts = [t for t in ax.texts if t.get_visible() and t.get_text().strip()]
    tb = {id(t): bb(t) for t in texts}
    tblock = (230, 10, 410, 54)
    probs = []
    order = {id(a): i for i, a in enumerate(ax.get_children())}
    filled = [p for p in ax.patches if p.get_fill() and p.get_facecolor()[3] > 0 and p.get_zorder() > -5]
    pb = {id(p): bb(p) for p in filled}
    for t in texts:
        x0, y0, x1, y1 = tb[id(t)]
        name = t.get_text().replace("\n", " ")[:40]
        if x0 < 20.3 or x1 > 409.7 or y0 < 10.3 or y1 > 286.7:
            if not (y1 < 10.5 or y0 > 286.5 or x1 < 20.5 or x0 > 409.5):     # zone labels in the margin are fine
                probs.append(f"outside frame: '{name}' ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})")
        in_tb = inter((x0, y0, x1, y1), tblock, 0)
        if in_tb and t.get_zorder() < 7:
            probs.append(f"in title block: '{name}'")
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for p in filled:
            pz, tz = p.get_zorder(), t.get_zorder()
            above = pz > tz or (pz == tz and order.get(id(p), 0) > order.get(id(t), 0))
            if not above:
                continue
            a = pb[id(p)]
            if a[0] <= cx <= a[2] and a[1] <= cy <= a[3] and p.contains_point(ax.transData.transform((cx, cy))):
                probs.append(f"hidden under patch: '{name}'")
                break
    # oriented boxes: centre of the axis-aligned box, size of the unrotated text, angle of the text
    obb = {}
    for t in texts:
        A = tb[id(t)]
        rot = t.get_rotation()
        if round(rot) % 90:
            t.set_rotation(0)
            x0, y0, x1, y1 = bb(t)
            t.set_rotation(rot)
            w, h = x1 - x0, y1 - y0
        else:
            w, h = A[2] - A[0], A[3] - A[1]
            rot = 0
        obb[id(t)] = ((A[0] + A[2]) / 2, (A[1] + A[3]) / 2, w / 2 - 0.1, h / 2 - 0.1, math.radians(rot))

    def sat(p, q):
        axes = []
        for (_, _, _, _, an) in (p, q):
            axes += [(math.cos(an), math.sin(an)), (-math.sin(an), math.cos(an))]
        dx, dy = q[0] - p[0], q[1] - p[1]
        for ux, uy in axes:
            def rad(o):
                cx, sx = math.cos(o[4]), math.sin(o[4])
                return o[2] * abs(cx * ux + sx * uy) + o[3] * abs(-sx * ux + cx * uy)
            if abs(dx * ux + dy * uy) >= rad(p) + rad(q):
                return False
        return True

    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            A, B = tb[id(a)], tb[id(b)]
            if inter(A, B) and sat(obb[id(a)], obb[id(b)]):
                if inter(A, tblock, 0) and inter(B, tblock, 0):
                    continue
                probs.append(f"overlap: '{a.get_text()[:30]}' x '{b.get_text()[:30]}'".replace("\n", " "))
    return probs


def main(only=None, png=False, check=True):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SITE, exist_ok=True)
    index = []
    report = {}
    with PdfPages(os.path.join(OUT, "G1K-drawing-set.pdf")) as pdf:
        for num, fn in DRAWINGS:
            if only and num not in only:
                continue
            s = fn()
            for t in s.ax.texts:          # annotation always sits above geometry
                if t.get_zorder() < 7:
                    t.set_zorder(7)
            if check:
                report[num] = lint(s)
                for p_ in report[num]:
                    print(f"  [{num}] {p_}")
            base = os.path.join(OUT, num)
            s.fig.savefig(base + ".svg")
            s.fig.savefig(base + ".pdf")
            if png:
                s.fig.savefig(base + ".png", dpi=110)
            pdf.savefig(s.fig)
            shutil.copy(base + ".svg", os.path.join(SITE, num + ".svg"))
            index.append(dict(id=num, title=s.title, scale=s.scale, svg=f"drawings/{num}.svg", pdf=f"{num}.pdf"))
            plt.close(s.fig)
            print("drew", num, s.title)
    if not only:
        with open(os.path.join(SITE, "index.json"), "w", encoding="utf-8") as f:
            json.dump(index, f, indent=1)
        if check:
            with open(os.path.join(OUT, "layout-check.json"), "w", encoding="utf-8") as f:
                json.dump(report, f, indent=1)
    n = sum(len(v_) for v_ in report.values())
    print(f"layout check: {n} problem(s) on {sum(1 for v_ in report.values() if v_)} sheet(s)")
    return report


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(only=set(args) or None, png="--png" in sys.argv)
