"""STR-03: 2-D finite-element frame analysis of one ring cross-section (Euler-Bernoulli beam elements, 3 DOF per node).

Model: a 2 m slice of the torus tube in its own plane (x across the tube, y toward the spin axis).
Loads per slice, in the rotating frame where 'down' is away from the spin axis:
  - cabin pressure on the hull (outward normal),
  - deck dead + live load on every deck beam (local g = omega^2 x radius from spin axis),
  - shield water weight (vertical, per projected width),
  - reaction from the hoop belts, which carry the ring's centrifugal load (distributed over the bottom 60 deg of the outer wall,
    or of the hull in the frames-only case).
Two configurations are compared:
  A  hull ring frames only (shield water hung on the hull)
  B  hull + outer tank wall joined at every frame station by a 6 mm annular web plate (the shield becomes a 6 m deep ring frame)
"""
import math
import numpy as np
from .core import Sheet

E_AL = 73.1e9
T_WEB = 0.006          # m, annular web plate thickness at each frame station (every 2 m)


def beam_k(x1, y1, x2, y2, E, A, I):
    L = math.hypot(x2 - x1, y2 - y1)
    c, s = (x2 - x1) / L, (y2 - y1) / L
    k = np.zeros((6, 6))
    a, b, d, e = E * A / L, 12 * E * I / L ** 3, 6 * E * I / L ** 2, 4 * E * I / L
    k[0, 0] = k[3, 3] = a
    k[0, 3] = k[3, 0] = -a
    k[1, 1] = k[4, 4] = b
    k[1, 4] = k[4, 1] = -b
    k[1, 2] = k[2, 1] = k[1, 5] = k[5, 1] = d
    k[4, 2] = k[2, 4] = k[4, 5] = k[5, 4] = -d
    k[2, 2] = k[5, 5] = e
    k[2, 5] = k[5, 2] = e / 2
    T = np.zeros((6, 6))
    R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    T[:3, :3] = R
    T[3:, 3:] = R
    return T.T @ k @ T, T, k, L


class Frame:
    def __init__(self):
        self.nodes = []
        self.els = []          # (n1, n2, E, A, I, c, group)
        self.F = None

    def node(self, x, y):
        for i, (a, b) in enumerate(self.nodes):
            if abs(a - x) < 1e-6 and abs(b - y) < 1e-6:
                return i
        self.nodes.append((x, y))
        return len(self.nodes) - 1

    def el(self, n1, n2, A, I, c, group):
        self.els.append((n1, n2, E_AL, A, I, c, group))

    def solve(self, loads, fixed):
        n = len(self.nodes)
        K = np.zeros((3 * n, 3 * n))
        for n1, n2, E, A, I, c, g in self.els:
            (x1, y1), (x2, y2) = self.nodes[n1], self.nodes[n2]
            kg, *_ = beam_k(x1, y1, x2, y2, E, A, I)
            dofs = [3 * n1, 3 * n1 + 1, 3 * n1 + 2, 3 * n2, 3 * n2 + 1, 3 * n2 + 2]
            K[np.ix_(dofs, dofs)] += kg
        F = np.zeros(3 * n)
        for i, fx, fy in loads:
            F[3 * i] += fx
            F[3 * i + 1] += fy
        free = [d for d in range(3 * n) if d not in fixed]
        u = np.zeros(3 * n)
        u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
        R = K @ u - F
        out = []
        for n1, n2, E, A, I, c, g in self.els:
            (x1, y1), (x2, y2) = self.nodes[n1], self.nodes[n2]
            kg, T, kl, L = beam_k(x1, y1, x2, y2, E, A, I)
            dofs = [3 * n1, 3 * n1 + 1, 3 * n1 + 2, 3 * n2, 3 * n2 + 1, 3 * n2 + 2]
            fl = kl @ (T @ u[dofs])
            N = max(abs(fl[0]), abs(fl[3])) * (1 if fl[3] > 0 else -1)
            M = max(abs(fl[2]), abs(fl[5]))
            sig = abs(fl[3]) / A + M * c / I
            out.append(dict(group=g, N=fl[3], M=M, sigma=sig))
        return u, R, out


def build_case(P, D, sandwich, n_seg=72, spacing=2.0):
    r_h = P["r_hull"]
    sh = D["rad"]["hab"]
    r_o = sh["r_wall"]
    tw = sh["t_w"]
    Rc = D["hab"]["Rc"]
    w2 = D["grav"]["omega"] ** 2
    p = P["p_cabin"] * 1e3
    fr = Frame()
    # inner ring (hull): skin 10 mm x 2 m + T-frame 400 mm deep
    t_sk = 0.0101
    A_h = t_sk * spacing + 0.0060
    I_h = 4.0e-4
    c_h = 0.25
    ang = [2 * math.pi * k / n_seg for k in range(n_seg)]       # angle from +y (toward spin axis), clockwise
    inner = [fr.node(r_h * math.sin(a), r_h * math.cos(a)) for a in ang]
    for k in range(n_seg):
        fr.el(inner[k], inner[(k + 1) % n_seg], A_h, I_h, c_h, "Hull frame")
    outer = []
    if sandwich:
        A_o = 0.008 * spacing + 0.004
        I_o = 1.5e-4
        outer = [fr.node(r_o * math.sin(a), r_o * math.cos(a)) for a in ang]
        for k in range(n_seg):
            fr.el(outer[k], outer[(k + 1) % n_seg], A_o, I_o, 0.2, "Outer tank wall frame")
        # annular web plate (t_web) at every frame station joins hull and outer wall: radial posts + shear-equivalent X diagonals
        h = r_o - r_h
        for k in range(n_seg):
            k1 = (k + 1) % n_seg
            a_arc = 2 * math.pi * (r_h + r_o) / 2 / n_seg
            fr.el(inner[k], outer[k], T_WEB * a_arc, T_WEB * a_arc ** 3 / 12, a_arc / 2, "Annular web plate (posts)")
            dlen = math.hypot(a_arc, h)
            cth = a_arc / dlen
            A_d = (1 / 2.6) * T_WEB * a_arc * dlen / (2 * h * cth ** 2)
            fr.el(inner[k], outer[k1], A_d, 1e-8, 0.0, "Annular web plate (shear)")
            fr.el(inner[k1], outer[k], A_d, 1e-8, 0.0, "Annular web plate (shear)")
    # decks: beam between hull intersection points, attached to the two nearest hull nodes by rigid-ish links
    loads = []
    deck_load = (P["deck_areal"] * 1.0 + 200.0)        # kg/m2 dead + 2 kPa live expressed as mass
    A_d, I_d, c_d = 0.016, 4.0e-3, 0.5                  # 1.0 m deep built-up deck girder per frame
    total_down = 0.0
    for d in D["hab"]["decks"]:
        y = -d["d"]                                     # deck offset is + outward (away from axis) -> y negative
        x = math.sqrt(max(r_h ** 2 - y ** 2, 0))
        nl = fr.node(-x, y)
        nr = fr.node(x, y)
        # connect each end to nearest hull nodes (two links each)
        for nn, sx in ((nl, -1), (nr, 1)):
            a0 = math.atan2(sx * x, y) % (2 * math.pi)
            k0 = int(a0 / (2 * math.pi / n_seg)) % n_seg
            for kk in (k0, (k0 + 1) % n_seg):
                fr.el(nn, inner[kk], 0.02, 2e-3, 0.3, "Deck-hull bracket")
        nseg = 8
        pts = [fr.node(-x + 2 * x * j / nseg, y) for j in range(nseg + 1)]
        pts[0], pts[-1] = nl, nr
        for j in range(nseg):
            fr.el(pts[j], pts[j + 1], A_d, I_d, c_d, f"Deck {d['deck']} girder")
        g_loc = w2 * (Rc - y)
        q = deck_load * g_loc * spacing                 # N/m along the deck
        for j in range(nseg + 1):
            trib = 2 * x / nseg * (0.5 if j in (0, nseg) else 1.0)
            loads.append((pts[j], 0.0, -q * trib))
            total_down += q * trib
    # cabin pressure on hull (outward normal), lumped at nodes
    ds_h = 2 * math.pi * r_h / n_seg
    for k, a in enumerate(ang):
        loads.append((inner[k], p * spacing * ds_h * math.sin(a), p * spacing * ds_h * math.cos(a)))
    # shield water weight: per projected width; upper half bears on the hull; lower half on the outer wall (or hull in case A)
    rho = 1000.0
    for k, a in enumerate(ang):
        xk, yk = r_h * math.sin(a), r_h * math.cos(a)
        g_loc = w2 * (Rc - yk)
        dx = abs(ds_h * math.cos(a))                    # projected horizontal width of the hull element
        Wk = rho * g_loc * tw * dx * spacing * (r_h + tw / 2) / r_h
        if yk >= 0 or not sandwich:
            loads.append((inner[k], 0.0, -Wk))
        else:
            dxo = abs(2 * math.pi * r_o / n_seg * math.cos(a))
            Wk = rho * g_loc * tw * dxo * spacing
            loads.append((outer[k], 0.0, -Wk))
        total_down += Wk
    # hull + frame + wall self-weight
    m_struct = (A_h * 2840) * 2 * math.pi * r_h / spacing * spacing
    for k, a in enumerate(ang):
        yk = r_h * math.cos(a)
        f = A_h * 2840 * ds_h * w2 * (Rc - yk)
        loads.append((inner[k], 0.0, -f))
        total_down += f
    # belt reaction: upward (toward spin axis), over the bottom +/-30 deg
    ring = outer if sandwich else inner
    rr = r_o if sandwich else r_h
    sel = [k for k, a in enumerate(ang) if abs(((a - math.pi + math.pi) % (2 * math.pi)) - math.pi) <= math.radians(30) + 1e-9]
    for k in sel:
        loads.append((ring[k], 0.0, total_down / len(sel)))
    # statically determinate support (loads are self-balanced): pin bottom node, roller at top node
    kb = n_seg // 2
    fixed = [3 * ring[kb], 3 * ring[kb] + 1, 3 * inner[0]]
    u, R, res = fr.solve(loads, fixed)
    return fr, u, R, res, total_down


def web_mass(P, D, spacing=2.0):
    sh = D["rad"]["hab"]
    A_ann = math.pi * (sh["r_wall"] ** 2 - P["r_hull"] ** 2)
    n = 2 * math.pi * D["hab"]["Rc"] / spacing
    return n * A_ann * T_WEB * P["Al_rho"]


def run(P, D):
    s = Sheet("STR-03", "Finite-element check of the ring cross-section frame", "Structure",
              "Check by 2-D frame FEA whether the hull frames can carry 6 m of shield water in a 1 g field, and size the fix.")
    s.inp("spacing", "Frame spacing (slice modelled)", 2.0, "m", "design")
    s.inp("t_w", "Shield water depth", D["rad"]["hab"]["t_w"], "m", "design", "RAD-01")
    s.inp("deck_load", "Deck dead + live load", P["deck_areal"] + 200, "kg/m2", "design")
    s.inp("I_hull", "Hull frame + skin second moment", 4.0e-4, "m4", "design", "400 mm T-frame + 2 m of 10 mm skin")
    s.eq("Element", "Euler-Bernoulli beam, 3 DOF per node, K = T^T k_local T; global K u = F")
    s.eq("Stress recovery", "sigma = |N| / A + |M| c / I")
    s.asm("Linear elastic, small deflection; slice of one frame bay; out-of-plane hoop stresses handled in STR-01.")
    s.asm("The belt reaction (the ring's centrifugal load path) is applied over the bottom 60 deg; loads are self-balanced, so supports carry ~0.")
    cases = {}
    for key, sw, lab in (("A", False, "A: hull frames only"), ("B", True, "B: deep web frames (annular web plate every 2 m)")):
        fr, u, R, res, Wt = build_case(P, D, sw)
        grp = {}
        for r_ in res:
            g = r_["group"].split(" girder")[0] if "girder" in r_["group"] else r_["group"]
            g = "Deck girders" if r_["group"].startswith("Deck ") and "girder" in r_["group"] else g
            grp[g] = max(grp.get(g, 0), r_["sigma"])
        disp = np.sqrt(u[0::3] ** 2 + u[1::3] ** 2)
        cases[key] = dict(label=lab, sig=grp, dmax=float(disp.max()), W=Wt, Rmax=float(np.abs(R).max()),
                          nodes=[[round(x, 3), round(y, 3)] for x, y in fr.nodes],
                          u=[[float(u[3 * i]), float(u[3 * i + 1])] for i in range(len(fr.nodes))],
                          els=[[a, b, g] for a, b, *_, g in fr.els], n_el=len(fr.els), n_dof=3 * len(fr.nodes))
    sa = P["Al_sigma_a"]
    rows = []
    for key in ("A", "B"):
        c = cases[key]
        for g, sg in sorted(c["sig"].items(), key=lambda kv: -kv[1]):
            rows.append([c["label"], g, round(sg / 1e6, 1), round(sa / max(sg, 1), 2), "OK" if sg <= sa else "FAILS"])
    s.table("members", ["Case", "Member group", "Peak stress MPa", "Margin (150 MPa allowable / stress)", "Check"], rows)
    A_, B_ = cases["A"], cases["B"]
    s.res("W_slice", "Downward load per 2 m slice (decks, water, structure)", B_["W"] / 1e6, "MN")
    s.res("sigA", "Peak hull-frame stress, case A", A_["sig"]["Hull frame"] / 1e6, "MPa")
    s.res("dA", "Peak deflection, case A", A_["dmax"] * 1000, "mm")
    s.res("sigB", "Peak hull-frame stress, case B", B_["sig"]["Hull frame"] / 1e6, "MPa")
    s.res("dB", "Peak deflection, case B", B_["dmax"] * 1000, "mm")
    s.res("dof", "Model size, case B", B_["n_dof"], "DOF")
    s.res("resid", "Largest support reaction (should be ~0, loads self-balanced)", B_["Rmax"] / 1e3, "kN")
    s.note(f"Case A shows the problem: hung on the hull frames alone, the ~{A_['W']/1e6:.1f} MN per 2 m slice of shield water, decks and structure bends the frames to {A_['sig']['Hull frame']/1e6:,.0f} MPa ({A_['sig']['Hull frame']/sa:.0f}x the allowable) with {A_['dmax']*1000:,.0f} mm deflection. A plain hull cannot carry its shield.")
    s.note(f"Case B is the design: at every frame station a 6 mm annular web plate joins the hull to the outer tank wall, so the shield becomes a 6 m deep ring frame (ship-style web frames). Peak hull-frame stress falls to {B_['sig']['Hull frame']/1e6:.0f} MPa and deflection to {B_['dmax']*1000:.1f} mm. The web plates also divide the water into 2 m cells along the ring, limiting leaks and slosh.")
    s.res("m_webs", "Mass of web plates per ring (added to hull mass in STR-01)", web_mass(P, D) / 1e6, "kt")
    s.note("Deck girders (1.0 m deep per frame) span wall-to-wall without columns; adding a column line at mid-span would halve their stress and is allowed for in the deck mass (300 kg/m2).")
    s.unc("A 2-D slice ignores the torus curvature (R_c / r ~ 18) and out-of-plane hoop interaction; a shell FE model of a full sector with spoke junctions is a Phase-9 task.")
    D["fe"] = dict(A=A_, B=B_)
    return s
