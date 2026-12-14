"""Programme-level sheets: configuration trade, manufacturing and maintenance, arrival strategy,
mission timeline, risk register, decision log, technology readiness, roadmap and open items."""
import math
from .core import Sheet
from .habitat import ring_geometry
from .radiation import shield_build
from .mass import spares_mass, EQ_MASS, REPL_RATE, RECYCLE


def config_trade(P, D):
    s = Sheet("CFG-01", "Configuration trade study", "Spacecraft architecture",
              "Compare habitat configurations for the same floor area and dose target, then select one.")
    gross2 = 2 * D["hab"]["gross"]
    sig = D["rad"]["hab"]["sigma"]
    Rf = D["grav"]["R"]
    s.inp("A_floor", "Gross floor area to provide", gross2, "m2", "requirement", "HAB-01 x 2")
    s.inp("sigma", "Shield areal density", sig, "g/cm2", "requirement", "RAD-01")
    s.eq("Shield mass", "M = sigma x enclosing area (thick-shell for tori)")
    # C1: O'Neill-type cylinder, single landscape floor at R
    L = gross2 / (2 * math.pi * Rf)
    Ro = Rf + 2.5 + sig / 100
    A1 = 2 * math.pi * Ro * L + 2 * math.pi * Ro ** 2
    M1 = A1 * sig * 10
    # C2: single large torus with more decks
    best = None
    for r10 in range(120, 320, 5):
        r = r10 / 10
        Pm = dict(P)
        Pm["r_hull"] = r
        Pm["n_decks"] = int((2 * r - P["bilge"] - P["headroom"] - 1.0) // P["deck_pitch"]) + 1
        Rc, decks = ring_geometry(Pm, Rf)
        g = sum(d_["A"] for d_ in decks if d_["w"] > 4)
        if g >= gross2:
            best = (r, Pm["n_decks"], Rc, shield_build(sig, Pm, Rc)["m_total"])
            break
    M2 = best[3]
    # C3: 16 tethered cylindrical pods of the same tube section (end caps add area)
    M4 = 2 * D["rad"]["hab"]["m_total"]
    ro = D["rad"]["hab"]["r_out"]
    caps = 32 * math.pi * ro ** 2 * sig * 10
    M3 = M4 * 1.0 + caps
    rows = [
        ["C1 Single O'Neill-type cylinder", f"{M1/1e9:.2f}", 2, 1, 1, 5, 2, 2, 2],
        [f"C2 Single torus (r = {best[0]:.1f} m, {best[1]} decks)", f"{M2/1e9:.2f}", 5, 2, 1, 4, 3, 2, 3],
        ["C3 Sixteen rotating pods on tethers", f"{M3/1e9:.2f}", 3, 4, 3, 3, 2, 4, 4],
        ["C4 Twin counter-rotating tori on a non-rotating spine (selected)", f"{M4/1e9:.2f}", 4, 5, 5, 5, 4, 5, 4],
    ]
    w = [0.30, 0.20, 0.10, 0.10, 0.15, 0.10, 0.05]
    scored = []
    for r_ in rows:
        sc = sum(wi * si for wi, si in zip(w, r_[2:]))
        scored.append(r_ + [round(sc, 2)])
    s.table("trade", ["Configuration", "Shield mass Mt", "Shield mass (score)", "Redundancy / refuge", "Angular-momentum balance", "Gravity quality",
                      "Structure and maintenance", "Biosecurity", "Growth / modularity", "Weighted score"], scored,
            "Scores 1 (poor) to 5 (best). Weights: shield 0.30, redundancy 0.20, momentum 0.10, gravity 0.10, structure 0.15, biosecurity 0.10, growth 0.05.")
    s.res("M_C1", "Shield mass, single cylinder", M1 / 1e9, "Mt")
    s.res("M_C2", "Shield mass, single torus", M2 / 1e9, "Mt")
    s.res("M_C3", "Shield mass, rotating pods", M3 / 1e9, "Mt")
    s.res("M_C4", "Shield mass, twin tori", M4 / 1e9, "Mt")
    s.note(f"A single big torus is the lightest ({M2/1e9:.2f} Mt vs {M4/1e9:.2f} Mt) because one fat tube encloses more floor per unit of shield. The twin-tori layout pays {(M4-M2)/1e9:.2f} Mt for: a complete second refuge, separate crop and human atmospheres (biosecurity, CO2 enrichment), and near-zero net angular momentum, which is needed to flip the ship for braking.")
    s.note("An O'Neill cylinder wastes shield on end caps enclosing empty air; pods add end caps and lose walk-through continuity. A non-rotating central spine is common to every option because docking, propulsion, power and microgravity industry must not spin.")
    s.note("Selected: C4, twin counter-rotating tori (residential and agricultural) on a non-rotating spine, with a forward command section and aft power and propulsion. It combines options 2, 4 and 5 of the brief.")
    D["cfg"] = dict(M=[M1, M2, M3, M4], single_torus=best[:2])
    return s


def maintenance(P, D, T_trip):
    s = Sheet("MNT-01", "Manufacturing, maintenance and spares", "Manufacturing",
              "Keep every system running for centuries without Earth: make, repair, recycle.")
    eq_mass = s.inp("eq_mass", "Installed non-structural equipment mass", EQ_MASS, "t", "assumption", "ECLSS, power conversion, machinery, electronics, lighting")
    rate = s.inp("repl_rate", "Annual replacement fraction of equipment", REPL_RATE, "1/yr", "assumption", "~50-year mean life")
    rec = s.inp("recycle", "Material recovered from replaced parts", RECYCLE, "-", "design")
    s.eq("Parts throughput", "m_dot = M_eq x r")
    s.eq("Net feedstock draw", "m_net = m_dot (1 - eta_recycle) x T")
    thr = eq_mass * rate
    net = thr * (1 - rec) * T_trip
    s.res("throughput", "Parts manufactured per year", thr, "t/yr")
    s.res("net_draw", "Net feedstock consumed over the trip", net, "t")
    stock = spares_mass(P) / 1e3
    s.res("stock", f"Feedstock and spares carried (sized for the {P['mission_reserve_yr']:.0f}-yr reserve)", stock, "t")
    s.res("margin", "Stock / consumption over this trip", stock / net, "-")
    fac = [
        ["Metal additive manufacturing (powder-bed fusion, DED, wire-arc)", "H10 deck 2", "Parts up to 2 m; Al, Ti, steel, Inconel"],
        ["Machine shop (CNC lathes, mills, grinders, EDM)", "H10 deck 1", "Precision finishing of AM parts, bearings, seals"],
        ["Foundry and powder atomisation (1 t induction furnace)", "H10 deck 1 / core", "Recycled metal to castings and AM powder"],
        ["Polymer plant (extrusion, injection, FDM, film)", "H10 deck 2", "Recycled plastics; HDPE shield liner repair"],
        ["Electronics lab (PCB fab, SMT, 1 um 'maker fab', test)", "H10 deck 3", "Boards and simple ICs; advanced chips from a shielded stockpile"],
        ["Textiles (lyocell from crop cellulose, recycled polyester)", "H10 deck 3", "Clothing, filters"],
        ["Chemical plant (electrolysis, micro Haber-Bosch, solvent recovery)", "H12 / A12", "Process chemicals, fertiliser N make-up"],
        ["Microgravity fabrication bay (large structures, robots)", "Core module", "Truss, tank and radiator repair; robot maintenance"],
        ["Inspection robots (hull crawlers, in-tank ROVs, truss climbers)", "Everywhere", "Ultrasonic, eddy-current and visual inspection"],
    ]
    s.table("facilities", ["Facility", "Location", "Capability"], fac)
    red = [
        ["Fission power units", 5, 4, "1 cold spare + replacement cores/vessels", "Partly (vessels, Brayton parts)"],
        ["CO2 removal units", 28, 7, "Sorbent stock 100 yr", "Yes (sorbent synthesis)"],
        ["Electrolysers", 4, 1, "Membranes and catalysts", "Partly"],
        ["Water processors", 4, 1, "Membranes, UV lamps", "Yes"],
        ["Rotary transformers", 6, 4, "2 spare cores", "Yes"],
        ["Hub magnetic bearings", 6, 2, "Segmented pads", "Yes"],
        ["Flight computers (TMR)", 9, 3, "Chip stockpile x3", "No (stockpile)"],
        ["Navigation star trackers", 6, 2, "Optics spares", "Partly"],
        ["Fusion pellet factories", 2, 1, "Tooling", "Yes"],
        ["Fusion driver modules", 120, 100, "+20 % modules", "Partly"],
        ["Medical imaging (CT/MRI)", 2, 1, "Parts kits", "Partly (no He-4 for MRI: use 0.5 T permanent-magnet MRI)"],
    ]
    s.table("redundancy", ["Critical item", "Installed", "Needed", "Spares carried", "Made on board?"], red)
    s.note(f"Replacing ~{rate*100:.0f} % of the {eq_mass/1e3:.0f} kt of equipment each year means making ~{thr:,.0f} t of parts per year. Recycling {rec*100:.0f} % of the old material, the trip consumes ~{net/1e3:.0f} kt of feedstock against {stock/1e3:.0f} kt carried.")
    s.note("The hardest item to make on board is advanced microelectronics: the ship carries a shielded stockpile of chips (three full replacement sets of every critical controller) plus a 1 um-class fabrication line for robust, simple parts, and designs avoid single-source chips.")
    s.note("Knowledge is a maintained system: complete engineering archives (with redundancy across three data centres), apprenticeship in every trade, and a design rule that every system can be repaired with on-board tools.")
    s.unc("Skill retention over ~10 generations in a population of 1,000 is unproven; 30 % of adult working time is planned for maintenance, training and research.")
    return s


def arrival(P, D):
    s = Sheet("ARR-01", "Destination arrival and reconnaissance strategy", "Destination",
              "Find out whether Proxima b is habitable before anyone lands, and keep a viable plan if it is not.")
    phases = [
        ["Before departure", "Decades of ELT / ANDES / LIFE characterisation; precursor flyby probes (if a light-sail program exists); data relayed to the ship", "Atmosphere detection, true mass, phase curve"],
        ["Approach (last ~0.1 ly)", "Ship's 10 m telescope: direct imaging and spectroscopy of b and d at 1-2 arcsec separation", "Clouds, O2/H2O/CO2, surface temperature map"],
        ["Orbit insertion", "End of braking burn into a high Proxima orbit outside b's orbit, ship's shield handles flares", "Safe parking"],
        ["Remote survey (1-3 yr)", "4 orbiters: radar, magnetometer, IR/UV imaging, atmospheric limb sounding", "Global maps, magnetic field, flare shielding"],
        ["In-situ survey (2-5 yr)", "12 entry probes and 6 heavy landers with rovers; sample return to the ship's labs", "Biology check (life detection before contact), soils, water"],
        ["Decision gate", "Go / Partial / No-go by the ship's assembly with science review", "-"],
        ["Go", "Outposts at the terminator under regolith cover; fission power; greenhouses from ship stock", "Gradual migration over decades"],
        ["Partial", "Orbital colony (the ship) plus robotic surface mining and research stations", "Indefinite"],
        ["No-go", "Ship remains a permanent habitat; mine Proxima d / asteroids for volatiles and metals; option to refuel (3He if Proxima c is a gas-rich planet) for Alpha Centauri A/B, 0.21 ly away", "Indefinite"],
    ]
    s.table("phases", ["Phase", "Activities", "Outputs"], phases)
    s.note("The ship is designed to remain habitable indefinitely: closed-loop life support, 500-year power and spares reserve, and a full-standard second ring. Colonisation can be delayed or abandoned without endangering the population.")
    s.note("Planetary protection: if Proxima b hosts life, landers follow strict sterilisation and humans stay in orbit until the biology is understood.")
    s.unc("Proxima's flares and strong stellar wind may make surface settlement require heavy shielding (several metres of regolith) even with an atmosphere.")
    return s


def timeline(P, D, T):
    tb = D["prop"]["base"]["tb_yr"]
    t_c = D["prop"]["traj"]["t_coast"] / 3.15576e7
    rows = [
        ["Technology programme", -80, -30, "Fusion propulsion demonstrator, MW-class space fission, closed-ecosystem tests of 100 then 1,000 people (ground)"],
        ["Solar-system industry", -60, -10, "Asteroid/lunar mining; outer-planet 3He extraction; in-space assembly yards"],
        ["Construction", -30, -10, "Spine, rings, shields filled with water from asteroid ice; power and engine"],
        ["Sealed rehearsal", -10, 0, "Full crew lives aboard, sealed, in the solar system for 10 years: proves the ecosystem and society before departure"],
        ["Acceleration burn", 0, tb, "Rings at 1 g; ~0.003-0.007 m/s2 thrust; phase-1 tanks dropped at the end"],
        ["Cruise", tb, tb + t_c, "Engine cold; precursor-probe data; ship society, education, maintenance"],
        ["Flip and braking burn", tb + t_c, T, "Ship turned 180 deg (net angular momentum ~0); targeting during burn"],
        ["Reconnaissance", T, T + 8, "Orbiters, probes, landers; decision gate"],
        ["Settlement or orbital colony", T + 8, T + 60, "Go / Partial / No-go"],
    ]
    D["timeline"] = [dict(name=a, t0=b, t1=c, note=d) for a, b, c, d in rows]
    s = Sheet("TML-01", "Mission timeline", "Mission", "Sequence the mission from technology development to settlement.")
    s.table("timeline", ["Phase", "Start (yr from departure)", "End", "Content"], [[a, round(b), round(c), d] for a, b, c, d in rows])
    s.res("T", "Departure to arrival", T, "yr")
    s.res("gens", "Generations born aboard", T / P["gen_interval"], "-")
    s.note("The 10-year sealed rehearsal in the solar system is the single most important risk reduction: an ecosystem or social failure can still be rescued there.")
    return s


def risks(P, D):
    s = Sheet("RSK-01", "Risk register", "Risks", "Rank the risks that could end the mission and how each is handled.")
    R = [
        ["R01", "Fusion propulsion never reaches the required gain, rep-rate and lifetime", 5, 5, "Propulsion-agnostic aft interface; thermonuclear-pulse and D-D fallbacks; mission cannot start until demonstrated", "Propulsion"],
        ["R02", "3He cannot be supplied at Mt scale", 5, 4, "D-D fallback (S4) with longer trip and longer standoff; start outer-planet extraction decades ahead", "Propulsion"],
        ["R03", "Engine waste heat / neutron load exceeds design", 4, 5, "Longer standoff, longer burns at lower power, higher-temperature radiators", "Propulsion"],
        ["R04", "Closed ecosystem collapses (pests, microbial imbalance, trace-gas build-up)", 3, 5, "Sector biosecurity, 2-yr food reserve, physicochemical 100 % backup, 10-yr sealed rehearsal", "Agriculture"],
        ["R05", "Crop yields below plan over generations", 3, 4, "30 % area margin + growth reserve bays; breeding programme; seed bank", "Agriculture"],
        ["R06", "Social or governance breakdown", 3, 5, "Constitution with checks and balances, education, mediation, psychological services, two separable rings", "Society"],
        ["R07", "Loss of knowledge and skills", 3, 4, "Apprenticeship, archives, 30 % time for maintenance/training", "Society"],
        ["R08", "Genetic diversity loss / recessive disease", 2, 3, "Ne ~ 500+, carrier screening, 10,000-donor cryobank", "Population"],
        ["R09", "Population decline below viable level (epidemic)", 2, 5, "Quarantine sectors, medical centre, cryobank, vaccine/pharma production", "Population"],
        ["R10", "Microelectronics run out", 3, 4, "Chip stockpile x3, 1 um maker fab, conservative designs", "Manufacturing"],
        ["R11", "Large interstellar grain impact", 2, 4, "Forward erosion shield, water fronts, compartmented shields, damage control", "Structure"],
        ["R12", "Hull breach / sector depressurisation", 3, 3, "12 sectors per ring, refuges, suits, repair robots", "Structure"],
        ["R13", "Fire", 3, 4, "21 % O2 only, sector isolation, water-mist and N2 suppression", "Life support"],
        ["R14", "Reactor failure", 3, 3, "N+1 plus cold spare; emergency reactors; ring-flywheel energy; batteries", "Energy"],
        ["R15", "Long-term health effects of chronic GCR exposure (incl. in utero)", 2, 3, "5 mSv/yr target; dosimetry; research", "Radiation"],
        ["R16", "Bearing / rotary-interface failure", 2, 4, "Magnetic + rolling backup, 2-of-3 rotary transformers, despin and repair procedure", "Structure"],
        ["R17", "Proxima b uninhabitable", 4, 2, "Ship designed as a permanent habitat; reconnaissance before landing", "Destination"],
        ["R18", "Navigation / targeting error", 1, 3, "Approach imaging; 30-yr braking burn provides steering authority", "Navigation"],
        ["R19", "Thermal loop freezing after total power loss", 1, 4, "Shield water thermal mass: months before freezing", "Thermal"],
        ["R20", "Water loss beyond plan", 2, 2, "Shield water reservoir covers centuries of make-up", "Water"],
    ]
    rows = [r_[:2] + [r_[2], r_[3], r_[2] * r_[3]] + r_[4:] for r_ in R]
    s.table("risks", ["ID", "Risk", "Likelihood (1-5)", "Consequence (1-5)", "Score", "Mitigation", "System"], rows)
    s.note("The top three risks are all propulsion: the habitat side of the ship is built from demonstrated or near-demonstrated technology; the engine is not.")
    D["risks"] = [dict(id=a, risk=b, L=c, C=d, mit=e, sys=f) for a, b, c, d, e, f in R]
    return s


def decisions(P, D):
    base = D["prop"]["base"]
    dec = [
        ["D01", "Destination: Proxima Centauri b, with no assumption it is habitable", "Alpha Cen A/B systems (no confirmed planets)", "Nearest known potentially habitable planet; ship must survive a no-go", "DST-01"],
        ["D02", "Configuration: twin counter-rotating tori on a non-rotating spine", "Cylinder, single torus, pods", "Redundancy, biosecurity, zero net angular momentum", "CFG-01"],
        ["D03", f"1.00 g on deck 1 at R = {D['grav']['R']} m, {D['grav']['rpm']:.2f} rpm", "0.8 g, 0.5 g, higher rpm", "Only 1 g is evidence-based for pregnancy and development; <=2 rpm comfortable without adaptation", "AG-01"],
        ["D04", "Agricultural ring at the same 1 g", "0.5 g agricultural ring", "Multigenerational crop data exist only at 1 g; identical tooling; equal mass", "AG-01"],
        ["D05", "Earth-normal atmosphere 101.3 kPa, 21 % O2", "Reduced pressure, enriched O2", "Fire safety, pregnancy, crops; hull mass is negligible next to the shield", "ECL-01"],
        ["D06", "Residential dose target 5 mSv/yr", "20 mSv/yr (occupational)", "Lifetime and in-utero exposure for 10 generations", "RAD-01"],
        ["D07", "Co-rotating integral water shield", "Static shield (Stanford Torus)", "No gap control or spoke slot; belts cost a few % at 50 m/s rim speed", "STR-01"],
        ["D08", "Agricultural shield equal to residential", "Lighter 20 mSv/yr agricultural shield", "Angular-momentum balance; full-standard refuge", "RAD-01"],
        ["D09", "Shield water as heat sink and radiator", "Separate radiators via rotary fluid joints", "No rotary thermal joint; months of thermal inertia", "THR-01"],
        ["D10", "Fission main power, N+1 + cold spare", "Solar, fusion power", "Only mature high-density source for centuries in the dark", "POW-01"],
        ["D11", "D-3He pulsed fusion baseline", "D-D, thermonuclear pulse, NEP, sails, antimatter", "Shortest viable trip with least neutron load", "PRP-01"],
        ["D12", f"Cruise {base['v']:.3f} c, {base['tb_yr']:.0f}-yr burns", "0.015 c optimum (M0 x T), 0.03 c", "Fewer generations at ~40 % more mass", "PRP-02"],
        ["D13", "Propulsion-agnostic aft interface", "Integrated engine", "Fallback propulsion possible", "PRP-01"],
        ["D14", "Bioregenerative primary life support with 100 % physicochemical backup per ring", "Physicochemical only", "Food must be grown anyway; diversity of methods", "ECL-02"],
        ["D15", "Managed family size + cryobank", "Unmanaged reproduction", "Ne ~ 500+ required", "POP-01"],
        ["D16", "10-year sealed rehearsal before departure", "Depart after construction", "Ecosystem and society proven while rescue is possible", "TML-01"],
        ["D17", "Five decks per ring (iteration 2)", "Four decks (iteration 1)", "With four decks the agricultural ring was 104 % full with no growth reserve; a fifth deck fits the same 24 m tube at 0.92 g", "HAB-02"],
        ["D18", "Broad founder age structure + forward-looking birth planning (iteration 2)", "Young founders + replace-this-year's-deaths (iteration 1)", "Iteration 1 let the population sag to ~840 and the dependency ratio reach ~4.5 when founders aged together", "POP-01"],
        ["D19", "Engine radiators as four radial liquid-droplet sheets, edge-on to the engine", "Radiators forward of the shadow shield", "4.6 km2 cannot fit inside the shadow cone; edge-on sheets see only grazing flux", "PRP-03"],
    ]
    s = Sheet("DEC-01", "Engineering decision log", "Programme", "Record every major decision, the alternatives and the reason.")
    s.table("decisions", ["ID", "Decision", "Alternatives considered", "Rationale", "Sheet"], dec)
    D["decisions"] = [dict(id=a, decision=b, alt=c, why=d, ref=e) for a, b, c, d, e in dec]
    open_items = [
        ["O1", "Fusion engine physics (gain, rep rate, nozzle efficiency, neutron/X-ray fractions)", "Scenario fallbacks S4, S5"],
        ["O2", "3He procurement architecture and timeline", "D-D fallback"],
        ["O3", "Partial-gravity crop and human data (could allow a 0.5 g agricultural ring and save mass)", "Hold 1 g"],
        ["O4", "Governance model and reproductive policy acceptance", "Social science programme"],
        ["O5", "Detailed fire-suppression, smoke-control and evacuation timing study", "Sector isolation assumed"],
        ["O6", "Microbial-ecology management of a closed biosphere over centuries", "Monitoring + sector isolation"],
        ["O7", "Pharmaceutical and vaccine manufacturing capability", "Pharmacy lab + stock"],
        ["O8", "Communications link budget to Earth at 4.25 ly", "1 MW optical, 10 m aperture assumed"],
        ["O9", "Shield-water convection and slosh dynamics, ballast control", "Simulation needed"],
        ["O10", "Interstellar large-grain population", "Precursor probe data"],
    ]
    s.table("open", ["ID", "Unresolved item", "Current handling"], open_items)
    D["open_items"] = [dict(id=a, item=b, handling=c) for a, b, c in open_items]
    return s


def readiness(P, D):
    T = [
        ["Rotating habitat structure, Al 2219, CFRP stays", 9, "Demonstrated", "Scale (km-class) never built in space"],
        ["Water/HDPE radiation shielding", 9, "Demonstrated", "Mass and water supply from asteroids"],
        ["Physicochemical ECLSS (ISS-type)", 9, "Demonstrated", "Reliability over centuries"],
        ["Bioregenerative life support (crops for whole diet)", 5, "Major development", "Only 3-4 person, 1-yr tests (BIOS-3, Lunar Palace 1)"],
        ["Controlled-environment agriculture (LED vertical farms)", 8, "Demonstrated on Earth", "Closed-loop nutrients and pests"],
        ["Water recovery 98 %", 9, "Demonstrated (ISS 2023)", "-"],
        ["SCWO waste processing", 6, "Development", "Corrosion and salt handling"],
        ["MW-class space fission + Brayton", 4, "Major development", "Never flown above ~5 kWe"],
        ["Magnetic bearings / rotary transformers at this scale", 5, "Development", "Size and centuries of life"],
        ["ICF fusion ignition", 4, "Physics demonstrated (NIF 2022)", "Gain ~4 vs ~500 needed, 1 shot/day vs ~100 Hz"],
        ["Fusion propulsion (magnetic nozzle)", 2, "Speculative", "No integrated test"],
        ["3He extraction at Mt scale", 1, "Speculative", "No industry exists"],
        ["Thermonuclear pulse propulsion", 3, "Physics demonstrated, prohibited", "Treaties; pusher-plate ablation"],
        ["Antimatter propulsion", 1, "Speculative", "Production ~1e-9 g/yr"],
        ["Laser sail for Mt ship", 1, "Speculative", "PW-class lasers, braking"],
        ["Liquid-droplet radiators (1,500 K)", 3, "Major development", "Droplet loss, collection"],
        ["Cryopreserved gamete/embryo bank for centuries", 5, "Development", "Radiation damage over centuries"],
    ]
    s = Sheet("TRL-01", "Technology readiness", "Programme", "Separate what exists from what must be developed and what is speculative.")
    s.table("trl", ["Technology", "TRL", "Category", "Main gap"], T)
    D["trl"] = [dict(tech=a, trl=b, cat=c, gap=d) for a, b, c, d in T]
    road = [
        ["Phase 1 Scientific feasibility", "Destination, assumptions, propulsion comparison, mission scenarios, population, first mass estimate", "Done (this model)"],
        ["Phase 2 System architecture", "Configuration trade, habitat geometry, artificial gravity, locations, budgets", "Done"],
        ["Phase 3 Life-support engineering", "Agriculture, air, water, waste, thermal, power, redundancy", "Done at preliminary level"],
        ["Phase 4 Structure and propulsion", "Structural sizing, mass closure, trajectories, shielding", "Done at preliminary level"],
        ["Phase 5 3D development", "Interactive model from the same geometry, cutaway, exploded, views A-M", "Done"],
        ["Phase 6 2D drawings", "15 dimensioned drawings generated from the model", "Done"],
        ["Phase 7 Engineering dashboard", "Budgets, cycles, what-if sliders tied to the equations", "Done"],
        ["Phase 8 Verification", "2D/3D consistency, units, budget closure, sensitivity, open items", "Done; open items listed"],
        ["Next: Phase 9 Detailed design", "FEA of ring joints and hub, CFD of ring air and shield-water convection, ecosystem dynamics model, reliability model (Monte Carlo), fusion engine point design", "Proposed"],
    ]
    s.table("roadmap", ["Phase", "Content", "Status"], road)
    tech_road = [
        ["T-80 to T-60", "Fusion: gain >100 at Hz rates; MW-class space fission flight; 100-person closed-ecosystem ground test (10 yr)"],
        ["T-60 to T-40", "Fusion propulsion test stage; 3He extraction pilot; 1,000-person ground/lunar closed habitat"],
        ["T-40 to T-30", "Rotating habitat prototype in orbit (1 ring sector at 1 g); droplet radiators; magnetic bearings at scale"],
        ["T-30 to T-10", "Construction of GENESIS-1000"],
        ["T-10 to T0", "Sealed rehearsal in the solar system"],
    ]
    s.table("tech_roadmap", ["Years before departure", "Milestones"], tech_road)
    D["roadmap"] = [dict(phase=a, content=b, status=c) for a, b, c in road]
    D["tech_roadmap"] = [dict(when=a, what=b) for a, b in tech_road]
    return s
