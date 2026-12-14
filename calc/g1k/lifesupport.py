"""ECLSS: atmosphere (O2 / CO2 / humidity / trace gases), redundancy, water loop and waste processing."""
import math
from .core import Sheet

RHO_AIR = 1.204       # kg/m3 at 101.3 kPa, 20 C
M_AIR, M_CO2, M_O2 = 28.96, 44.01, 32.00


def binom_tail_below(n, k, p):
    """P(fewer than k of n units available), unit availability p."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k))


def run(P, D):
    sheets = []
    N, Ncap = P["pop_nominal"], P["pop_capacity"]
    E_day = D["food"]["E_day"]
    V_ring = D["hab"]["V"]

    # ======================================================= ECL-01 atmosphere
    s = Sheet("ECL-01", "Atmosphere: O2, CO2, humidity and emergency reserves", "Life support",
              "Balance oxygen and carbon dioxide across people, crops and decomposers; size physicochemical backup and stored reserves.")
    s.inp("p_cabin", "Cabin pressure", P["p_cabin"], "kPa", "design")
    s.inp("o2_adult", "O2 per adult crew member (BVAD)", P["o2_adult"], "kg/d", "data", "Anderson et al. 2018, NASA/TP-2015-218570/REV1")
    s.inp("co2_adult", "CO2 per adult (BVAD)", P["co2_adult"], "kg/d", "data", "BVAD 2018")
    kL = s.inp("kcal_per_LO2", "Caloric equivalent of O2", P["kcal_per_LO2"], "kcal/L", "data", "Weir 1949")
    RQ = s.inp("RQ", "Respiratory quotient", P["RQ"], "-", "assumption")
    s.eq("Population O2 from energy expenditure", "m_O2 = (E / k_O2) x 1.429 g/L")
    s.eq("CO2 from respiratory quotient", "n_CO2 = RQ n_O2 ;  m_CO2 = n_CO2 x 44.01")
    s.eq("CO2 rise with scrubbers off", "d(ppm)/dt = m_CO2 / (rho_air V) x M_air / M_CO2 x 1e6")
    s.eq("O2 reserve", "M = N_cap x m_O2,adult x t_reserve")
    s.eq("Chlorate candle", "2 NaClO3 -> 2 NaCl + 3 O2 (45 % O2 by mass, 40 % practical)")
    s.eq("LiOH absorbent", "2 LiOH + CO2 -> Li2CO3 + H2O (1.09 kg LiOH per kg CO2, 1.2 practical)")
    O2_h = E_day / kL * 1.429e-3
    CO2_h = O2_h / M_O2 * RQ * M_CO2
    O2_bvad = Ncap * P["o2_adult"]
    CO2_bvad = Ncap * P["co2_adult"]
    s.res("O2_h", "Population O2 consumption (energy-based)", O2_h, "kg/d")
    s.res("CO2_h", "Population CO2 production", CO2_h, "kg/d")
    s.res("O2_pc", "Per-person O2 (population mean)", O2_h / N, "kg/d")
    s.res("O2_design", "Physicochemical design load (BVAD x 1,200)", O2_bvad, "kg/d")
    s.res("CO2_design", "CO2 removal design load (BVAD x 1,200)", CO2_bvad, "kg/d")

    # carbon / oxygen balance with crops and decomposers
    O2_pl = D["ag"]["O2"] / 1000
    resid = D["ag"]["residue"] / 1000
    food_waste = D["ag"]["edible"] / 1000 * P["food_loss"]
    O2_dec = (resid + food_waste) * 0.42 * 32 / 12          # oxidation of residue carbon back to CO2
    O2_net = O2_pl - O2_h - O2_dec
    s.res("O2_plants", "Gross O2 from crops", O2_pl, "kg/d")
    s.res("O2_decomp", "O2 consumed oxidising residues and food waste", O2_dec, "kg/d")
    s.res("O2_net", "Net O2 surplus (+) or deficit (-)", O2_net, "kg/d")
    s.res("O2_closure", "Biological O2 closure (crops / consumers)", O2_pl / (O2_h + O2_dec) * 100, "%")

    # inventory and time constants (residential ring)
    m_air = RHO_AIR * V_ring
    co2_rate = CO2_h / m_air * M_AIR / M_CO2 * 1e6
    t_5000 = (5000 - P["co2_limit_ppm"]) / co2_rate
    t_20000 = (20000 - P["co2_limit_ppm"]) / co2_rate
    O2_inv = m_air * 0.2314
    t_O2 = O2_inv * (21.2 - 16.0) / 21.2 / O2_h
    s.res("m_air", "Air mass in the residential ring", m_air / 1000, "t")
    s.res("co2_rate", "CO2 rise if all scrubbing stops", co2_rate, "ppm/d")
    s.res("t_5000", "Time to 5,000 ppm (8-h exposure limit)", t_5000, "d")
    s.res("t_20000", "Time to 2 % CO2 (severe impairment)", t_20000, "d")
    s.res("t_O2", "Time for ppO2 to fall 21.2 -> 16 kPa with zero O2 production", t_O2, "d")
    M_lox = O2_bvad * P["o2_reserve_days"]
    M_candle = O2_bvad * P["candle_days"] / 0.40
    M_lioh = CO2_bvad * P["candle_days"] * 1.2
    s.res("M_lox", "Stored LOX reserve (90 days, 1,200 people)", M_lox / 1000, "t")
    s.res("V_lox", "LOX volume", M_lox / 1141, "m3")
    s.res("M_candle", "Chlorate candles (30 days)", M_candle / 1000, "t")
    s.res("M_lioh", "LiOH canisters (30 days)", M_lioh / 1000, "t")
    vap_h = 2.28 * N
    s.res("latent_h", "Human water vapour to condense", vap_h / 1000, "t/d")
    s.res("latent_ag", "Crop transpiration to condense", D["ag"]["transp"] / 1000, "t/d")

    # electrical loads
    E_co2 = 1.5 * CO2_h / 24                 # kWh/kg -> kW
    E_elec_full = 7.0 * O2_bvad / 24         # electrolysis at full backup duty
    E_psa = 0.35 * O2_h / 24
    fans = 1.3e3                              # kW, both rings (sector ventilation + rack air)
    P_eclss = (E_co2 + 0.10 * E_elec_full + E_psa + 120 + fans) * 1e3
    s.res("P_co2", "CO2 removal and compression power", E_co2, "kW")
    s.res("P_elec_full", "Electrolysis power at full backup duty", E_elec_full, "kW")
    s.res("P_eclss", "Average ECLSS air power (10 % electrolysis duty, fans, TCC)", P_eclss / 1e6, "MW")

    sysrows = [
        ["Primary O2 / CO2", "Crops in the agricultural ring (photosynthesis)", "Agricultural ring, all crop sectors", "Biological, TRL 4-5 at this scale (BIOS-3, Lunar Palace 1)"],
        ["O2 transfer", "Pressure-swing adsorption O2 concentrators export O2 to the residential ring", "A12 air plant -> spine rotary unions -> H12", "Demonstrated (industrial PSA)"],
        ["CO2 removal", "Regenerable solid-amine thermal-swing beds, 14 per ring; CO2 compressed and piped to crops", "Every sector (12) + 2 central units in H12", "Demonstrated (ISS, Orion)"],
        ["CO2 reduction", "Sabatier + methane pyrolysis (Bosch-type carbon recovery) when crops are down", "H12 and A12 plants", "Demonstrated / development (TRL 6)"],
        ["O2 generation (backup)", "PEM water electrolysis, 100 % population capacity per ring", "H12 and A12", "Demonstrated (ISS OGS)"],
        ["Trace contaminants", "Catalytic oxidiser + activated carbon + KMnO4/photocatalytic ethylene scrubbing", "Every sector air handler", "Demonstrated"],
        ["Humidity", "Condensing heat exchangers; condensate to water recovery", "Every sector", "Demonstrated"],
        ["Nitrogen", "LN2 make-up store for leakage", "Core module", "Demonstrated"],
        ["Stored O2", f"LOX {M_lox/1000:.0f} t (90 d)", "Core module tanks", "Demonstrated"],
        ["Unpowered emergency", f"Chlorate candles {M_candle/1000:.0f} t + LiOH {M_lioh/1000:.0f} t (30 d)", "Refuge rooms in every sector", "Demonstrated (submarines, ISS)"],
    ]
    s.table("systems", ["Function", "Technology", "Location", "Readiness"], sysrows)
    s.note(f"People consume {O2_h:.0f} kg O2 and exhale {CO2_h:.0f} kg CO2 per day. Crops produce {O2_pl:,.0f} kg O2/d gross; after oxidising residues the biological loop closes at {O2_pl/(O2_h+O2_dec)*100:.0f} % and the physicochemical plant trims the difference.")
    s.note(f"CO2, not O2, is the critical failure mode: with all scrubbing off, residential CO2 rises {co2_rate:.0f} ppm per day, reaching the 5,000 ppm limit in {t_5000:.1f} days, while the O2 inventory alone lasts {t_O2:.0f} days.")
    s.note("Each ring's physicochemical plant is sized for the whole 1,200-person capacity, so either ring can keep everyone alive if the other's air system or crops fail.")
    s.unc("Long-duration biological air regeneration has been demonstrated only for small crews (BIOS-3: 3 people, 180 days; Lunar Palace 1: 4 people, 370 days).")
    s.ref("Anderson M.S. et al. 2018, Life Support Baseline Values and Assumptions Document, NASA/TP-2015-218570/REV1")
    s.ref("Fu Y. et al. 2016, Astrobiology 16 (Lunar Palace 1 105-day test); 2018 370-day test")
    s.ref("Salisbury F. et al. 1997, Life Support Biosph. Sci. (BIOS-3)")
    sheets.append(s)

    # ======================================================= ECL-02 redundancy
    r = Sheet("ECL-02", "Life-support redundancy and failure tolerance", "Life support",
              "Show that no single failure, and no plausible double failure, threatens the population.")
    n_u = r.inp("n_units", "CO2 removal units per ring", 14, "-", "design")
    cap = r.inp("unit_cap", "Capacity per unit (fraction of 1,200-person load)", 0.15, "-", "design")
    mtbf = r.inp("mtbf", "Unit MTBF", 8760.0, "h", "assumption", "ISS CDRA history suggests ~1-2 yr between failures")
    mttr = r.inp("mttr", "Unit MTTR with on-board spares", 72.0, "h", "assumption")
    r.eq("Unit availability", "A = MTBF / (MTBF + MTTR)")
    r.eq("k-of-n shortfall probability", "P_short = sum_{i<k} C(n,i) A^i (1-A)^(n-i)")
    A = mtbf / (mtbf + mttr)
    k = math.ceil(1.0 / cap)
    p_short = binom_tail_below(n_u, k, A)
    p_short_both = p_short ** 2
    r.res("A_unit", "Unit availability", A, "-")
    r.res("k_needed", "Units needed for full 1,200-person load", k, "-")
    r.res("p_short_ring", "Probability one ring is below full capacity at a given moment", p_short, "-")
    r.res("p_short_both", "Probability both rings short simultaneously", p_short_both, "-")
    tolerance = [
        ["Single CO2 unit fails", "13 of 14 remain (capacity 195 % of full load)", "None"],
        ["One ring's entire air plant lost", "Other ring sized for 1,200; air exchange via spine", "Crowding; move to refuge berthing"],
        ["Total crop failure", "Physicochemical O2/CO2 for 100 %; 730-day food reserve", "Austerity diet while replanting"],
        ["All power lost", f"Batteries {P['battery_h']:.0f} h; then candles + LiOH 30 d; O2 inventory {t_O2:.0f} d", "Emergency reactors restart"],
        ["Sector depressurisation", "Bulkheads isolate 1 of 12; refuge rooms with suits", "Evacuate within sector to refuge"],
        ["Fire", "Sector isolation, N2/water mist suppression, 21 % O2 (no enrichment)", "Smoke extraction via sector loop"],
        ["Toxic release / pathogen", "Sector air isolation, HEPA, UV; separate agricultural atmosphere", "Quarantine sector"],
    ]
    r.table("tolerance", ["Failure", "Response / remaining capability", "Consequence"], tolerance)
    r.note(f"With 14 units of 15 % each, a ring needs {k} running to carry the whole 1,200-person load; the chance one ring is short at any moment is {p_short:.1e} and both {p_short_both:.1e}.")
    r.unc("Common-cause failures (contaminated sorbent batch, software fault) defeat statistical redundancy; mitigated by dissimilar backups (electrolysis vs crops vs chemical candles) and diverse software.")
    sheets.append(r)

    # ======================================================= WAT-01 water
    w = Sheet("WAT-01", "Closed-loop water management", "Water",
              "Size water demand, recovery and reserves for a near-closed water loop.")
    dom = w.inp("water_domestic", "Domestic water per person", P["water_domestic"], "L/person/d", "design")
    rec = w.inp("wrs_recovery", "Grey/urine water recovery", P["wrs_recovery"], "-", "data", "ISS 2023: 98 %", 0.93, 0.995)
    crec = w.inp("condensate_recovery", "Condensate recovery", P["condensate_recovery"], "-", "assumption")
    brine_dry = w.inp("brine_dry", "Water recovered from brine/sludge by vacuum thermal drying", 0.90, "-", "design")
    w.eq("Loop throughput", "Q = N q_dom + N q_vapour + Q_transpiration")
    w.eq("True loss", "L = sum_i Q_i (1 - eta_i) (1 - eta_brine)")
    w.eq("Mission make-up", "M = L x T_mission")
    use = [("Drinking and food preparation", 4.5), ("Showers and personal hygiene", 25.0), ("Laundry", 12.0), ("Vacuum toilets", 4.0),
           ("Dishwashing", 6.0), ("Cleaning and miscellaneous", 8.5)]
    w.table("domestic", ["Use", "L/person/d", "Total t/d"], [[u, v, round(v * N / 1000, 1)] for u, v in use])
    Q_dom = dom * N
    Q_urine = 1.5 * N
    Q_vap = 2.28 * N
    Q_tr = D["ag"]["transp"]
    loss = (Q_dom * (1 - rec) + Q_vap * (1 - crec) + Q_tr * (1 - crec)) * (1 - brine_dry)
    w.res("Q_dom", "Domestic water throughput", Q_dom / 1000, "t/d")
    w.res("Q_urine", "Urine (separate processor, N recovery)", Q_urine / 1000, "t/d")
    w.res("Q_vap", "Human humidity condensate", Q_vap / 1000, "t/d")
    w.res("Q_tr", "Crop transpiration condensate", Q_tr / 1000, "t/d")
    w.res("Q_total", "Total daily water processed", (Q_dom + Q_vap + Q_tr) / 1000, "t/d")
    w.res("loss", "True water loss after brine drying", loss / 1000, "t/d")
    w.res("loss_yr", "Water make-up per year", loss * 365.25 / 1e6, "kt/yr")
    pot = Q_dom * P["potable_reserve_d"]
    w.res("potable_reserve", "Potable reserve tanks (30 days)", pot / 1000, "t")
    w.res("solution_inv", "Nutrient-solution inventory", D["ag"]["sol_volume"], "t")
    w.note(f"The ship processes ~{(Q_dom+Q_vap+Q_tr)/1000:,.0f} t of water per day, three-quarters of it crop transpiration, which is condensed as the purest stream on board and polished into drinking water.")
    w.note(f"After vacuum drying of brines the true loss is ~{loss/1000:.2f} t/d; the radiation-shield water (computed in RAD-01) is the ship's strategic reservoir and covers centuries of make-up.")
    w.unc("Loss to leakage and to unrecoverable chemical binding is uncertain by a factor of ~3; the shield reservoir margin covers it.")
    w.ref("Williamson J. et al. 2023, ICES-2023-XXX, ISS Water Recovery System achieves 98 % recovery (NASA release, June 2023)")
    sheets.append(w)

    # ======================================================= WST-01 waste
    x = Sheet("WST-01", "Waste processing and resource recovery", "Waste",
              "Track every waste stream to a recovery process; close carbon and nitrogen loops.")
    feces_dry = x.inp("feces_dry", "Faecal solids", 0.032, "kg/person/d", "data", "BVAD 2018")
    urine_sol = x.inp("urine_solids", "Urine solids", 0.059, "kg/person/d", "data", "BVAD 2018")
    plastic = x.inp("plastic", "Plastic and packaging", 0.030, "kg/person/d", "design", "Low-packaging society with reusable containers")
    metal = x.inp("metal", "Metal scrap from maintenance", 2.0, "kg/d", "assumption")
    ewaste = x.inp("ewaste", "Electronic waste", 1.0, "kg/d", "assumption")
    ind = x.inp("industrial", "Industrial waste (swarf, coolant, chemicals)", 5.0, "kg/d", "assumption")
    x.eq("Organic carbon to oxidise", "C = 0.42 (residue + food waste + faeces)")
    x.eq("SCWO", "C_xH_yO_z + O2 -> CO2 + H2O at T > 374 C, p > 22.1 MPa (supercritical water oxidation)")
    resid = D["ag"]["residue"]
    fw = D["ag"]["edible"] * P["food_loss"]
    streams = [
        ["Inedible crop residue", resid / 1000, "Mushroom substrate -> insect feed -> thermophilic aerobic bioreactor -> SCWO for refractory lignin", "CO2, nutrients, protein"],
        ["Food waste", fw / 1000, "Insect rearing (black soldier fly / mealworm), then bioreactor", "Protein, frass fertiliser"],
        ["Faeces", feces_dry * N, "Anaerobic digestion (biogas) -> SCWO of digestate (pathogen-free)", "CH4 -> CO2, water, P/K ash"],
        ["Urine (solids; 1.5 L liquid per person)", urine_sol * N, "Stabilisation -> biological nitrification -> distillation", "Nitrate fertiliser, water"],
        ["Plastics", plastic * N, "Sort -> wash -> extrude to AM filament/pellets; degraded fraction -> pyrolysis oil -> SCWO", "AM feedstock"],
        ["Metals", metal, "Induction melting -> casting / gas atomisation to AM powder", "Alloy stock"],
        ["Electronics", ewaste, "Refurbish and harvest parts -> hydrometallurgy (Cu, Au, Ag, Sn)", "Components, metals"],
        ["Industrial", ind, "Solvent distillation, coolant filtration, residues -> SCWO", "Recovered fluids"],
    ]
    x.table("streams", ["Stream", "kg/d (dry)", "Process chain", "Recovered as"], [[a_, round(b_, 1), c_, d_] for a_, b_, c_, d_ in streams])
    org = resid + fw + feces_dry * N * 1000
    C_org = org * 0.42
    x.res("organic", "Organic dry mass processed", org / 1000, "kg/d")
    x.res("C_org", "Carbon returned to the air as CO2", C_org / 1000, "kg C/d")
    N_up = D["ag"]["N"] / 1000
    N_urine = 11.0 * N / 1000
    N_loss = 0.08 * N_up
    x.res("N_uptake", "Crop nitrogen uptake", N_up, "kg N/d")
    x.res("N_urine", "Nitrogen in urine", N_urine, "kg N/d")
    x.res("N_loss", "Nitrogen lost as N2 / N2O in processing (8 %)", N_loss, "kg N/d")
    x.res("N_fix_legume", "Biological N2 fixation by legumes (est. 60 % of legume N)", 0.6 * sum(c["edible_kg"] / 0.40 * 0.045 for c in D["ag"]["crops"] if c["group"] == "Legumes"), "kg N/d")
    ash = (resid + fw) * 0.05 / 1000 + (feces_dry * N) * 0.15
    x.res("ash", "Mineral ash recovered (redissolved for hydroponics)", ash, "kg/d")
    stored = 0.03 * (plastic * N + metal + ewaste + ind) + 0.01 * ash
    x.res("residual", "Unrecoverable residue to storage", stored, "kg/d")
    x.res("residual_mission", "Residue stored over 250 years", stored * 365.25 * 250 / 1000, "t")
    capw = (org / 1000) * 1.5
    x.res("scwo_cap", "SCWO + bioreactor capacity (1.5 x average)", capw, "kg/d")
    P_waste = 0.3 * org / 1000 / 24 * 1e3 + 150e3
    x.res("P_waste", "Waste-plant electrical power (net of SCWO heat recovery)", P_waste / 1e6, "MW")
    x.note("Every waste stream ends as CO2, water, mineral nutrients or manufacturing feedstock; supercritical water oxidation is the final step that guarantees the carbon loop closes and pathogens are destroyed.")
    x.note(f"Lost nitrogen (~{N_loss:.0f} kg N/d as N2 into the cabin air) is replaced by legume root nodules and a small electrochemical ammonia unit drawing N2 from the air, so the nitrogen loop closes without stored fertiliser.")
    x.note(f"Only ~{stored:.1f} kg/d (slag, unrecyclable composites) leaves the loops; it is packed into the core as additional shielding mass.")
    x.unc("SCWO corrosion and salt plugging are known industrial problems; two trains per ring, titanium/Inconel liners, and on-board liner manufacture are planned.")
    x.ref("Hendrickx L. et al. 2006, Res. Microbiol. 157 (MELiSSA loop)")
    x.ref("Hong G.T. et al., NASA Ames SCWO for space waste (ICES papers 1990s-2010s)")
    sheets.append(x)

    D["ecl"] = dict(O2_h=O2_h, CO2_h=CO2_h, O2_pl=O2_pl, O2_dec=O2_dec, O2_net=O2_net, co2_rate=co2_rate, t_5000=t_5000,
                    t_O2=t_O2, M_lox=M_lox, M_candle=M_candle, M_lioh=M_lioh, P_eclss=P_eclss, A_unit=A, p_short=p_short,
                    m_air=m_air)
    D["water"] = dict(Q_dom=Q_dom, Q_vap=Q_vap, Q_tr=Q_tr, loss=loss, potable=pot, Q_urine=Q_urine,
                      P_water=0.03 * Q_dom / 24 * 1e3 + 0.02 * (Q_vap + Q_tr) / 24 * 1e3)
    D["waste"] = dict(org=org, C=C_org, ash=ash, residual=stored, P=P_waste, N_up=N_up, N_urine=N_urine, streams=streams)
    return sheets
