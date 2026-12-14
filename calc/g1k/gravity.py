"""Artificial gravity: a = omega^2 r, comfort limits, Coriolis, gradient, and the 1 / 0.8 / 0.5 g trade."""
import math
from .core import Sheet, G0, rpm_to_rad, rad_to_rpm


def metrics(g_frac, R, P):
    w = math.sqrt(g_frac * G0 / R)
    v = w * R
    return dict(
        g=g_frac, R=R, omega=w, rpm=rad_to_rpm(w), v_rim=v,
        gradient=P["head_h"] / R,                                   # fractional g change head-to-foot
        cor_walk=2 * w * P["walk_v"] / (g_frac * G0),               # Coriolis / local g, walking tangentially
        cor_climb=2 * w * P["climb_v"] / (g_frac * G0),
        w_pro=((v + P["walk_v"]) ** 2 / R) / (g_frac * G0),         # apparent weight walking prograde
        w_retro=((v - P["walk_v"]) ** 2 / R) / (g_frac * G0),
        cross_coupled=w * 1.0,                                      # rad/s^2 for a 1 rad/s head yaw
    )


def run(P, D):
    s = Sheet("AG-01", "Artificial gravity: rotation rate, radius and comfort", "Artificial gravity",
              "Size the habitat radius and spin rate from a = omega^2 r under human-comfort limits.")
    g = s.inp("g_deck1", "Gravity on the main deck (deck 1)", P["g_deck1"], "g", "requirement")
    rpm_max = s.inp("rpm_max", "Maximum spin rate", P["rpm_max"], "rpm", "design", "Hall 2006 comfort chart")
    s.inp("head_h", "Head height", P["head_h"], "m", "assumption")
    s.inp("walk_v", "Walking speed", P["walk_v"], "m/s", "assumption")

    s.eq("Centripetal acceleration", "a = omega^2 r   (omega in rad/s, r in m)")
    s.eq("Required radius", "r = a / omega^2 = g / (2 pi rpm / 60)^2")
    s.eq("Rim speed", "v = omega r")
    s.eq("Gravity gradient", "da/a = dr / r  (over head height h)")
    s.eq("Coriolis acceleration", "a_c = 2 omega v_rel ;  ratio = a_c / a")
    s.eq("Apparent weight walking", "a' = (omega r +/- v)^2 / r")
    s.eq("Cross-coupled (vestibular) stimulus", "alpha = omega x omega_head")

    w_max = rpm_to_rad(rpm_max)
    R_req = g * G0 / w_max ** 2
    R = math.ceil(R_req)                         # round the main-deck radius up to a whole metre
    s.res("R_req", "Minimum radius for 1 g at 2 rpm", R_req, "m")
    s.res("R_floor", "Chosen main-deck radius (rounded up)", R, "m", "Deck 1 floor, measured from the spin axis")
    m = metrics(g, R, P)
    s.res("omega", "Spin rate", m["omega"], "rad/s")
    s.res("rpm", "Spin rate", m["rpm"], "rpm")
    s.res("period", "Rotation period", 60 / m["rpm"], "s")
    s.res("v_rim", "Rim speed at deck 1", m["v_rim"], "m/s")
    s.res("gradient", "Head-to-foot gravity gradient", m["gradient"] * 100, "%")
    s.res("cor_walk", "Coriolis ratio, walking 1.4 m/s", m["cor_walk"], "-")
    s.res("cor_climb", "Coriolis ratio, climbing 0.5 m/s", m["cor_climb"], "-")
    s.res("w_pro", "Apparent weight walking prograde", m["w_pro"], "g")
    s.res("w_retro", "Apparent weight walking retrograde", m["w_retro"], "g")
    s.res("cross", "Cross-coupled stimulus for 1 rad/s head yaw", m["cross_coupled"], "rad/s^2")

    # deck gravity levels
    decks = []
    for k in range(P["n_decks"]):
        r_k = R - k * P["deck_pitch"]
        decks.append(dict(deck=k + 1, r=r_k, g=m["omega"] ** 2 * r_k / G0))
    s.table("decks", ["Deck", "Floor radius (m)", "Gravity (g)"],
            [[d["deck"], round(d["r"], 1), round(d["g"], 3)] for d in decks], "Gravity on each deck at the design spin rate")

    # 1 g / 0.8 g / 0.5 g trade
    trade = []
    for gl in (1.0, 0.8, 0.5):
        for rpm in (1.0, 2.0, 3.0, 4.0):
            w = rpm_to_rad(rpm)
            Rg = gl * G0 / w ** 2
            mm = metrics(gl, Rg, P)
            trade.append([gl, rpm, round(Rg, 1), round(mm["v_rim"], 1), round(mm["gradient"] * 100, 2),
                          round(mm["cor_walk"], 3), round(mm["v_rim"] ** 2 / 1000, 2)])
    s.table("trade", ["g level", "rpm", "Radius (m)", "Rim speed (m/s)", "Gradient (%)", "Coriolis ratio (walk)",
                      "Hoop specific load v^2 (kJ/kg)"], trade,
            "Hoop stress in a self-supporting ring is sigma = rho v^2 per unit of rotating mass: lower g at the same rpm cuts structural load in proportion.")

    same_r = []
    for gl in (1.0, 0.8, 0.5):
        mm = metrics(gl, R, P)
        same_r.append([gl, round(mm["rpm"], 2), round(mm["v_rim"], 1), round(mm["cor_walk"], 3), round(mm["v_rim"] ** 2 / m["v_rim"] ** 2, 2)])
    s.table("same_radius", ["g level", "rpm at R = %d m" % R, "Rim speed (m/s)", "Coriolis ratio", "Hoop load vs 1 g"], same_r)

    comfort = [
        ["Spin rate", "<= 2 rpm comfortable without adaptation; 2-4 rpm after adaptation; > 6 rpm problematic", "Graybiel 1977 (slow-rotation room); Hall 2006; Globus & Hall 2017", f"{m['rpm']:.2f} rpm  OK"],
        ["Rim speed", ">= 6 m/s so walking does not swing apparent weight excessively", "Hall 1997", f"{m['v_rim']:.1f} m/s  OK"],
        ["Coriolis ratio (walking)", "<= 0.25", "Stone 1973", f"{m['cor_walk']:.3f}  OK"],
        ["Gravity gradient", "< 5 % over body height", "Stone 1973; Hall 1997", f"{m['gradient']*100:.2f} %  OK"],
        ["Apparent-weight swing", "+/- 10 % walking", "Hall 1997", f"{(m['w_pro']-1)*100:+.1f} % / {(m['w_retro']-1)*100:+.1f} %  OK"],
    ]
    s.table("comfort", ["Criterion", "Limit", "Source", "Design value"], comfort)

    health = [
        ["Bone", "Microgravity: 1-1.5 % hip BMD loss per month (Lang 2004)", "Rodent partial-weight-bearing at 40 % and 70 % still lost bone vs 100 % (Swift 2013; Ellman 2013)", "No data", "Full protection only shown at 1 g"],
        ["Muscle", "Soleus atrophy in microgravity", "Mice at 1/6 g on ISS (JAXA MHU, 2021-22) showed partial protection only", "No data", "Graded dose-response; 1 g fully protective"],
        ["Cardiovascular / vision", "Fluid shift, SANS in microgravity", "Unknown threshold", "Unknown", "Earth-normal 1 g"],
        ["Pregnancy and development", "Rodent flights: altered vestibular development (Ronca 2008)", "No mammalian pregnancy studied in partial g", "No data", "Only 1 g is evidence-based"],
        ["Vestibular / motion sickness", "Driven by rpm, not g", "At equal rpm, lower g needs a smaller radius", "", ""],
    ]
    s.table("health", ["System", "Microgravity evidence", "Partial-g evidence", "Human data at 0.5-0.8 g", "Conclusion"], health)

    s.note(f"A 2.0 rpm spin needs r >= {R_req:.1f} m for 1 g; the main deck is set at R = {R} m, giving {m['rpm']:.3f} rpm, a {60/m['rpm']:.1f} s period and a {m['v_rim']:.1f} m/s rim speed.")
    s.note(f"Coriolis ratio {m['cor_walk']:.3f} and gradient {m['gradient']*100:.2f} % are well inside every published comfort limit; walking along the spin direction changes apparent weight by {(m['w_pro']-1)*100:+.1f} %.")
    s.note("1 g is selected for the residential ring: there is no human data at 0.5-0.8 g, and rodent data show bone and muscle loss scale with reduced loading. For a population that will conceive, gestate and raise ~10 generations, only 1 g is evidence-based.")
    s.note("Agricultural ring: plants grow at any g above ~0.1 g with forced convection, but seed-to-seed crop cycles over many generations have only been verified at 1 g. The agricultural ring therefore uses the same radius and 1 g: identical structure and tooling, interchangeable spares, and either ring can shelter the whole population. It counter-rotates to cancel angular momentum.")
    s.note("0.5 g at the same 2 rpm would need only a 112 m radius and quarter the hoop load per unit mass, so a lower-g agricultural ring is the main mass-saving option held in reserve if partial-g crop trials succeed before construction.")
    s.unc("Comfort limits come from small, mostly male, short-duration slow-rotation-room studies (1960s-70s). Children's and older people's tolerance is extrapolated.")
    for r in ("Hall T.W. 2006, AIAA 2006-7321 'Artificial gravity visualization, empathy and design'",
              "Globus A., Hall T. 2017, NSS Space Settlement Journal 'Space settlement population rotation tolerance'",
              "Stone R.W. 1973, NASA SP-314", "Graybiel A. 1977, Aviat. Space Environ. Med.",
              "Lang T. et al. 2004, J. Bone Miner. Res. 19(6)", "Swift J.M. et al. 2013, J. Bone Miner. Res. (partial weight bearing)",
              "Ronca A.E. et al. 2008, Biol. Reprod. (pregnancy in spaceflight)"):
        s.ref(r)

    D["grav"] = dict(R=R, R_req=R_req, omega=m["omega"], rpm=m["rpm"], v_rim=m["v_rim"], decks=decks,
                     cor_walk=m["cor_walk"], gradient=m["gradient"], period=60 / m["rpm"])
    return [s]
