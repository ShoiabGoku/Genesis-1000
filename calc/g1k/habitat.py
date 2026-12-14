"""Habitat rings: torus geometry, deck widths and areas, space programme, and sector-by-sector allocation."""
import math
from .core import Sheet, chord, torus_shell_volume

# per-person space programme (net m2) for the residential ring
PROGRAM = [
    ("dwell", "Private dwellings (family and single units)", 32.0, "#d9a066"),
    ("dine", "Community kitchens and dining", 4.0, "#e6c27a"),
    ("park", "Parks, plazas, green space", 12.0, "#6fae5a"),
    ("sport", "Sports, pool, gym, arts", 6.0, "#4e9ed6"),
    ("edu", "Education (creche to university, library)", 5.0, "#9b7fd1"),
    ("med", "Medical (hospital, surgery, maternity, mental health)", 2.0, "#e05a5a"),
    ("civic", "Civic, governance, quiet and meeting spaces", 3.0, "#c58fb3"),
    ("work", "Offices, research labs, control rooms", 5.0, "#8aa1b8"),
    ("shop", "Workshops, manufacturing, maintenance", 6.0, "#9c8a70"),
    ("util", "ECLSS and utility plant", 5.0, "#4fb3bf"),
    ("store", "Storage", 4.0, "#7c7c7c"),
    ("street", "Main streets and circulation", 10.0, "#b9b2a5"),
]
PCOL = {k: c for k, _, _, c in PROGRAM}
PNAME = {k: n for k, n, _, _ in PROGRAM}

# themed residential-ring sectors: per deck (1 = outermost, 1.00 g; 5 = innermost, 0.92 g) a list of (function, share of bay)
RES = [("dwell", 0.72), ("street", 0.13), ("dine", 0.07), ("store", 0.04), ("park", 0.04)]
RES_UP = [("dwell", 0.50), ("sport", 0.15), ("work", 0.10), ("store", 0.10), ("street", 0.15)]   # deck 5: studios, gyms, offices, storage
RES_PARK = [("dwell", 0.40), ("park", 0.38), ("street", 0.12), ("dine", 0.10)]
HAB_SECTORS = [
    ("H01", "Civic centre and flight control", [[("work", 0.6), ("civic", 0.25), ("street", 0.15)], [("civic", 0.75), ("street", 0.25)],
                                              [("civic", 0.35), ("edu", 0.35), ("park", 0.18), ("street", 0.12)], [("work", 0.8), ("street", 0.2)], [("work", 0.55), ("civic", 0.3), ("street", 0.15)]]),
    ("H02", "Residential quarter A", [RES, RES, RES_PARK, RES, RES_UP]),
    ("H03", "Learning campus", [[("edu", 0.8), ("street", 0.2)], [("edu", 0.8), ("street", 0.2)], [("edu", 0.5), ("park", 0.35), ("street", 0.15)], [("edu", 0.35), ("work", 0.5), ("street", 0.15)], [("edu", 0.6), ("work", 0.25), ("street", 0.15)]]),
    ("H04", "Residential quarter B", [RES, RES, RES_PARK, RES, RES_UP]),
    ("H05", "Medical centre", [[("med", 0.85), ("street", 0.15)], [("med", 0.7), ("street", 0.15), ("work", 0.15)], [("park", 0.55), ("civic", 0.25), ("street", 0.2)], [("med", 0.4), ("work", 0.45), ("street", 0.15)], [("med", 0.35), ("work", 0.35), ("store", 0.15), ("street", 0.15)]]),
    ("H06", "Residential quarter C", [RES, RES, RES_PARK, RES, RES_UP]),
    ("H07", "Central park and sports", [[("sport", 0.85), ("street", 0.15)], [("sport", 0.85), ("street", 0.15)], [("park", 0.85), ("street", 0.15)], [("sport", 0.6), ("civic", 0.1), ("dine", 0.15), ("street", 0.15)], [("sport", 0.85), ("street", 0.15)]]),
    ("H08", "Residential quarter D", [RES, RES, RES_PARK, RES, RES_UP]),
    ("H09", "Residential quarter E", [RES, RES, RES_PARK, RES, RES_UP]),
    ("H10", "Workshops and manufacturing", [[("shop", 0.85), ("street", 0.15)], [("shop", 0.85), ("street", 0.15)], [("shop", 0.6), ("store", 0.25), ("street", 0.15)], [("shop", 0.45), ("store", 0.25), ("work", 0.15), ("street", 0.15)], [("shop", 0.75), ("store", 0.1), ("street", 0.15)]]),
    ("H11", "Residential quarter F", [RES, RES, RES_PARK, RES, RES_UP]),
    ("H12", "Life-support plant", [[("util", 0.85), ("street", 0.15)], [("util", 0.85), ("street", 0.15)], [("dine", 0.45), ("util", 0.25), ("store", 0.15), ("street", 0.15)], [("util", 0.45), ("store", 0.4), ("street", 0.15)], [("util", 0.6), ("store", 0.25), ("street", 0.15)]]),
]

AG_OTHER = [  # function, area m2, colour
    ("Food processing and kitchens supply", 2500, "#c9a26b"),
    ("Seed lab, plant research, nursery", 3000, "#7cc47a"),
    ("Bioprocessing (composting, bioreactors, nitrification)", 3000, "#8a6f4d"),
    ("Agricultural air plant (O2 separation, ethylene, dehumidifiers)", 2500, "#4fb3bf"),
    ("Working food stock and tools", 2500, "#7c7c7c"),
    ("Emergency refuge berthing (whole population, 4 m2 each)", 4000, "#e0a040"),
    ("Circulation and service streets", 6000, "#b9b2a5"),
]


def ring_geometry(P, R_floor):
    r = P["r_hull"]
    Rc = R_floor - (r - P["bilge"])
    decks = []
    for k in range(P["n_decks"]):
        Rk = R_floor - k * P["deck_pitch"]
        d = Rk - Rc                         # + = outward of tube centre (towards the floor of the tube)
        w_floor = chord(r, d)
        w_head = chord(r, d - P["headroom"])
        w = min(w_floor, w_head)
        A = 2 * math.pi * Rk * w
        decks.append(dict(deck=k + 1, R=Rk, d=d, w=w, w_floor=w_floor, A=A))
    return Rc, decks


def run(P, D):
    sheets = []
    R_floor = D["grav"]["R"]
    s = Sheet("HAB-01", "Habitat ring geometry and space programme", "Spacecraft architecture",
              "Fix each torus's cross-section and decks, and check the floor area against the space programme.")
    s.inp("R_floor", "Deck-1 radius", R_floor, "m", "design", "AG-01")
    r = s.inp("r_hull", "Pressure-hull radius", P["r_hull"], "m", "design")
    s.inp("deck_pitch", "Floor-to-floor", P["deck_pitch"], "m", "design")
    s.inp("n_decks", "Decks", P["n_decks"], "-", "design")
    s.inp("bilge", "Bilge depth below deck 1", P["bilge"], "m", "design")
    s.inp("headroom", "Headroom for usable width", P["headroom"], "m", "design")
    nf = s.inp("net_factor", "Net / gross", P["net_factor"], "-", "assumption")
    s.eq("Tube centre radius", "R_c = R_1 - (r - b)")
    s.eq("Usable deck width", "w_k = min(chord(r, d_k), chord(r, d_k - h)),  chord(r, d) = 2 sqrt(r^2 - d^2)")
    s.eq("Deck area", "A_k = 2 pi R_k w_k")
    s.eq("Pressurised volume", "V = 2 pi^2 R_c r^2")
    Rc, decks = ring_geometry(P, R_floor)
    gross = sum(d["A"] for d in decks)
    net = gross * nf
    V = torus_shell_volume(Rc, 0, r)
    s.res("Rc", "Tube centre-line radius", Rc, "m")
    s.res("gross", "Gross deck area per ring", gross, "m2")
    s.res("net", "Net usable deck area per ring", net, "m2")
    s.res("V_ring", "Pressurised volume per ring", V, "m3")
    s.table("decks", ["Deck", "Floor radius m", "Offset from tube centre m", "Usable width m", "Gross area m2", "Gravity g"],
            [[d["deck"], round(d["R"], 1), round(d["d"], 2), round(d["w"], 2), round(d["A"]), round(D["grav"]["omega"] ** 2 * d["R"] / 9.80665, 3)] for d in decks])

    N = P["pop_nominal"]
    need = sum(a for _, _, a, _ in PROGRAM) * N
    s.res("prog_pc", "Programme per person", need / N, "m2/person")
    s.res("prog_total", "Programme total at nominal population", need, "m2")
    s.res("pc_capacity", "Area per person at capacity (1,200)", net / P["pop_capacity"], "m2/person")

    # ----------------------------------------------------------- residential-ring allocation
    bays_H = []
    got = {k: 0.0 for k, *_ in PROGRAM}
    for i, (sid, title, deckfun) in enumerate(HAB_SECTORS):
        for k, d in enumerate(decks):
            bay_net = d["A"] * nf / P["n_sectors"]
            parts = [dict(fn=f, name=PNAME[f], share=sh, area=bay_net * sh, color=PCOL[f]) for f, sh in deckfun[k]]
            for p_ in parts:
                got[p_["fn"]] += p_["area"]
            bays_H.append(dict(sector=sid, title=title, index=i, deck=k + 1, area=bay_net, parts=parts))
    prog_rows = []
    for k, name, a, col in PROGRAM:
        prog_rows.append([name, a, round(a * N), round(got[k]), round(got[k] / N, 1), "OK" if got[k] >= 0.9 * a * N else "SHORT"])
    s.table("program", ["Function", "Programme m2/person", "Need m2", "Allocated m2", "Allocated m2/person", "Check"], prog_rows,
            "Allocation by themed sectors (see sector map). 'OK' = at least 90 % of programme.")
    s.table("hab_sectors", ["Sector", "Theme"], [[sid, t] for sid, t, _ in HAB_SECTORS])
    s.note(f"Each torus has a {2*r:.0f} m pressure tube on a {Rc:.1f} m centre-line radius; {len(decks)} decks give {gross:,.0f} m2 gross and {net:,.0f} m2 net.")
    s.note(f"The residential ring provides {net/N:.0f} m2 per person at 1,000 people and {net/P['pop_capacity']:.0f} m2 at the 1,200 surge capacity (EU housing alone averages ~40 m2/person; Stanford Torus planned ~67 m2 per person excluding agriculture).")
    s.note("Deck 1 (outermost) is the narrowest but has 1.00 g and the extra shielding of the bilge water below it: it hosts the hospital, nurseries and heavy workshops.")
    s.unc("Psychological space needs over a lifetime in a closed world are uncertain; parks and 'sky' ceilings (high-CRI daylight-spectrum lighting) are allocated generously.")
    sheets.append(s)

    # ----------------------------------------------------------- agricultural-ring allocation
    a = Sheet("HAB-02", "Agricultural ring layout", "Agriculture and food",
              "Allocate crops and support functions to the 48 bays (12 sectors x 4 decks) of the agricultural ring.")
    a.inp("F_crops", "Crop deck footprint", D["ag"]["F"], "m2", "design", "AGR-01")
    a.inp("F_sec", "Secondary producers", D["ag"]["F_sec"], "m2", "design", "AGR-01")
    demand = [(c["name"], c["footprint"], c["color"]) for c in D["ag"]["crops"]]
    demand.append(("Mushrooms, insects and aquaculture", D["ag"]["F_sec"], "#5b7fa3"))
    demand += AG_OTHER
    total_need = sum(x[1] for x in demand)
    a.res("need", "Total agricultural-ring area needed", total_need, "m2")
    a.res("avail", "Net area available", net, "m2")
    a.res("fill", "Utilisation", total_need / net * 100, "%")
    # greedy sequential fill, bay by bay (sector-major so each crop occupies contiguous sectors = biosecure units)
    bay_list = []
    for i in range(P["n_sectors"]):
        for k, d in enumerate(decks):
            bay_list.append(dict(sector=f"A{i+1:02d}", index=i, deck=k + 1, area=d["A"] * nf / P["n_sectors"], parts=[], free=d["A"] * nf / P["n_sectors"]))
    q = [list(x) for x in demand]
    bi = 0
    for item in q:
        rem = item[1]
        while rem > 1e-6 and bi < len(bay_list):
            b = bay_list[bi]
            take = min(rem, b["free"])
            b["parts"].append(dict(name=item[0], area=take, share=take / b["area"], color=item[2]))
            b["free"] -= take
            rem -= take
            if b["free"] <= 1e-6:
                bi += 1
        item.append(rem)
    spare = sum(b["free"] for b in bay_list)
    for b in bay_list:
        if b["free"] > 1:
            b["parts"].append(dict(name="Growth reserve / expansion", area=b["free"], share=b["free"] / b["area"], color="#3d4a3d"))
    a.res("spare", "Unallocated growth reserve", spare, "m2")
    a.table("demand", ["Function", "Area m2"], [[n_, round(ar)] for n_, ar, *_ in demand])
    a.note(f"The agricultural ring needs {total_need:,.0f} m2 of its {net:,.0f} m2 ({total_need/net*100:.0f} %); the remainder is a growth reserve for yield shortfalls.")
    a.note("Crops fill whole sectors in sequence so each sector is a biosecure unit with its own air loop, solution loops and airlocks.")
    if total_need > net:
        a.unc("Demand exceeds available area: more tiers or a larger tube would be required.")
    sheets.append(a)

    D["hab"] = dict(Rc=Rc, r=r, decks=decks, gross=gross, net=net, V=V, bays_H=bays_H, bays_A=bay_list,
                    ag_need=total_need, ag_fill=total_need / net, program=[dict(k=k, name=n_, pc=ar, color=c, got=got[k]) for k, n_, ar, c in PROGRAM])
    return sheets
