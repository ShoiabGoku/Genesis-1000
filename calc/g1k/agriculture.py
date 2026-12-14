"""Bioregenerative agriculture: diet plan, growing area, lighting energy, water, nutrients, cycles, reserves."""
import math
from .core import Sheet

# name, group, diet energy share, design yield (g edible dry /m2/d), kcal/g edible dry, protein, fat, carb (fraction of dry),
# DLI (mol/m2/d), photoperiod (h), cycle (d), harvest index, transpiration (L/m2/d), tiers per 4.5 m deck, N fraction of biomass, colour
CROPS = [
    ("Wheat (dwarf, e.g. USU-Apogee)", "Cereals", 0.22, 20.0, 3.80, 0.14, 0.025, 0.72, 50, 20, 75, 0.40, 5.0, 2, 0.025, "#d9b44a"),
    ("Rice (paddy, dwarf)", "Cereals", 0.12, 12.0, 3.80, 0.08, 0.025, 0.80, 40, 12, 90, 0.45, 5.0, 2, 0.022, "#e8d48a"),
    ("Potato", "Tubers", 0.14, 22.0, 3.60, 0.09, 0.005, 0.85, 28, 16, 105, 0.70, 4.0, 2, 0.030, "#b78c5a"),
    ("Sweet potato", "Tubers", 0.06, 18.0, 3.60, 0.05, 0.010, 0.88, 30, 16, 120, 0.55, 4.0, 2, 0.028, "#c9673e"),
    ("Soybean", "Legumes", 0.08, 6.0, 4.50, 0.40, 0.20, 0.30, 35, 12, 90, 0.40, 4.5, 2, 0.045, "#8fae4c"),
    ("Peanut", "Legumes", 0.06, 5.5, 5.90, 0.26, 0.49, 0.16, 35, 12, 110, 0.35, 4.5, 2, 0.040, "#a27b46"),
    ("Pulses (bean, lentil, chickpea)", "Legumes", 0.06, 6.0, 3.50, 0.24, 0.015, 0.63, 30, 14, 85, 0.45, 4.0, 2, 0.040, "#6f8f3a"),
    ("Canola (oil)", "Oil crops", 0.06, 5.0, 3.71, 0.0, 1.0, 0.0, 35, 18, 90, 0.30, 4.0, 2, 0.035, "#f0d33c"),
    ("Leafy greens", "Vegetables", 0.015, 7.0, 2.50, 0.25, 0.04, 0.50, 17, 16, 30, 0.85, 3.0, 4, 0.045, "#4fa34a"),
    ("Fruiting vegetables (tomato, pepper)", "Vegetables", 0.03, 10.0, 3.00, 0.15, 0.03, 0.65, 30, 16, 120, 0.55, 5.0, 1, 0.030, "#d4473a"),
    ("Root and bulb vegetables", "Vegetables", 0.03, 8.0, 3.50, 0.10, 0.015, 0.80, 22, 16, 75, 0.60, 3.5, 3, 0.030, "#e07b2f"),
    ("Fruit (strawberry, dwarf citrus, banana)", "Fruit", 0.06, 6.0, 3.30, 0.05, 0.02, 0.85, 25, 14, 365, 0.40, 4.5, 1, 0.020, "#e0457b"),
    ("Spirulina (photobioreactor)", "Algae", 0.015, 20.0, 3.00, 0.57, 0.08, 0.24, 20, 24, 1, 1.00, 0.5, 3, 0.100, "#2f8f86"),
]
# canola: edible part is oil, 42 % of seed mass x 8.84 kcal/g = 3.71 kcal per g seed; meal goes to insect and fish feed.

SECONDARY = [  # name, energy share, kcal/g edible (dry), protein, fat
    ("Oyster mushrooms (on straw)", 0.010, 3.0, 0.30, 0.04),
    ("Insects (cricket / mealworm)", 0.015, 5.0, 0.55, 0.25),
    ("Tilapia (aquaponics)", 0.025, 4.6, 0.80, 0.10),     # dry fillet basis
]


def run(P, D):
    s = Sheet("AGR-01", "Crop plan, growing area and lighting", "Agriculture and food",
              "Size the cultivated area, lighting power, water and nutrients to feed the population from crops grown on board.")
    E_prod = s.inp("E_prod", "Energy to produce (incl. losses)", D["food"]["E_prod"], "kcal/d", "design", "NUT-01")
    yf = s.inp("yield_factor", "Yield factor on design yields", P["yield_factor"], "-", "assumption", lo=0.7, hi=1.2)
    eff = s.inp("led_eff", "LED system efficacy", P["led_eff"], "umol/J", "assumption", "DLC Horticultural QPL 2025", 2.4, 3.8)
    margin = s.inp("ag_margin", "Area margin", P["ag_margin"], "-", "design")
    rack = s.inp("rack_fraction", "Rack footprint / deck area", P["rack_fraction"], "-", "design")
    s.eq("Edible mass for crop i", "m_i = f_i E_prod / k_i   (k_i = kcal per g edible dry mass)")
    s.eq("Growing area", "A_i = m_i / (Y_i x yield factor) x (1 + margin)")
    s.eq("Deck footprint", "F_i = A_i / (tiers_i x rack fraction)")
    s.eq("Lighting power", "P_i = A_i DLI_i / (eta_LED x 86,400 s)  [DLI in umol/m2/d]")
    s.eq("Total biomass", "B_i = m_i / HI_i ; inedible = B_i - m_i")
    s.eq("Photosynthetic O2", "O2 = B x 0.42 (C fraction) x 32/12 x PQ (PQ ~ 1.0)")
    s.asm("Yields are design values at or below NASA Biomass Production Chamber and USU results under the stated light, with elevated CO2 (1,000-1,200 ppm) and optimal nutrition.")
    s.asm("All lighting is electric; no sunlight is available in interstellar space.")
    s.asm("Canola contributes its oil (42 % of seed); its protein meal feeds insects and fish.")

    rows = []
    tot = dict(A=0, F=0, P=0, edible=0, biomass=0, transp=0, N=0, prot=0, fat=0, carb=0, kcal=0)
    crops_out = []
    for (name, grp, share, Y, kc, pr, fa, ca, dli, pp, cyc, hi, tr, tiers, nf, col) in CROPS:
        E_i = share * E_prod
        m = E_i / kc
        A = m / (Y * yf) * (1 + margin)
        F = A / (tiers * rack)
        Pw = A * dli * 1e6 / (eff * 86400)
        bio = m / hi                      # for canola m is seed mass (kc is per g of seed)
        if name.startswith("Canola"):
            prot_g, fat_g, carb_g = 0.0, E_i / 8.84, 0.0
        else:
            prot_g, fat_g, carb_g = m * pr, m * fa, m * ca
        tot["A"] += A; tot["F"] += F; tot["P"] += Pw; tot["edible"] += m; tot["biomass"] += bio
        tot["transp"] += A * tr; tot["N"] += bio * nf; tot["prot"] += prot_g; tot["fat"] += fat_g; tot["carb"] += carb_g; tot["kcal"] += E_i
        ppfd = dli * 1e6 / (pp * 3600)
        rows.append([name, f"{share*100:.1f}", round(m / 1000, 1), Y, round(A), tiers, round(F), dli, round(ppfd), pp, cyc, round(Pw / 1e3), round(A * tr / 1000, 1)])
        crops_out.append(dict(name=name, group=grp, share=share, edible_kg=m / 1000, area=A, footprint=F, power=Pw, dli=dli,
                              ppfd=ppfd, photoperiod=pp, cycle=cyc, tiers=tiers, color=col, transp=A * tr, yield_=Y))
    s.table("crops", ["Crop", "Diet energy %", "Edible dry kg/d", "Yield g/m2/d", "Growing area m2", "Tiers", "Deck footprint m2",
                      "DLI mol/m2/d", "PPFD umol/m2/s", "Photoperiod h", "Cycle d", "Lighting kW", "Transpiration t/d"], rows)

    # secondary producers fed by residues and meals
    residues = tot["biomass"] - tot["edible"]
    sec_rows = []
    sec_area = 0
    for name, share, kc, pr, fa in SECONDARY:
        E_i = share * E_prod
        m = E_i / kc
        tot["prot"] += m * pr; tot["fat"] += m * fa; tot["carb"] += m * max(0, 1 - pr - fa - 0.1); tot["kcal"] += E_i
        if name.startswith("Oyster"):
            feed = m / 0.075            # dry substrate: biological efficiency 75 % fresh, 10 % dry matter
            area = feed / 1000 * 25 / 4  # 25 m2 shelf per t/d of substrate turnover, 4 tiers
        elif name.startswith("Insects"):
            feed = m * 2.5              # dry feed / dry insect
            area = m / 1000 * 900       # rearing racks m2 floor per kg/d (6-tier racks)
        else:
            feed = m / 0.35 / 0.25 * 1.5 * 0.25   # dry fillet -> fresh fillet -> live fish; FCR 1.5 dry feed per live kg (25 % dm)
            area = (m / 0.25 / 0.35) / 1000 * 365 / 2 / 40 / 1.5 * 1.25   # tank volume at 40 kg/m3, 2 crops/yr, 1.5 m deep, +25 % aisles
        sec_area += area
        sec_rows.append([name, f"{share*100:.1f}", round(m / 1000, 2), round(feed / 1000, 2), round(area)])
    s.table("secondary", ["Producer", "Diet energy %", "Edible dry kg/d", "Feed / substrate dry kg/d", "Deck area m2"], sec_rows,
            "Secondary producers convert inedible crop residue and oilseed meal into protein.")

    kcal_supply = tot["kcal"]
    prot_share = tot["prot"] * 4 / kcal_supply
    fat_share = tot["fat"] * 9 / kcal_supply
    s.res("A_grow", "Total lit growing area (incl. margin)", tot["A"], "m2")
    s.res("A_grow_pc", "Growing area per person", tot["A"] / P["pop_nominal"], "m2/person")
    s.res("F_crops", "Deck footprint for crops", tot["F"], "m2")
    s.res("F_secondary", "Deck area for mushrooms, insects and fish", sec_area, "m2")
    s.res("P_light", "Lighting electrical power", tot["P"], "W")
    s.res("P_light_pc", "Lighting power per person", tot["P"] / P["pop_nominal"], "W/person")
    s.res("E_light_yr", "Lighting energy per year", tot["P"] * 8766 / 1e9, "GWh/yr")
    s.res("edible", "Edible dry biomass produced", tot["edible"] / 1000, "kg/d")
    s.res("biomass", "Total crop dry biomass", tot["biomass"] / 1000, "kg/d")
    s.res("residue", "Inedible residue (to mushrooms, insects, bioreactors)", residues / 1000, "kg/d")
    s.res("transp", "Crop transpiration (recovered as condensate)", tot["transp"] / 1000, "t/d")
    s.res("N_demand", "Nitrogen uptake by crops", tot["N"] / 1000, "kg N/d")
    s.res("prot_supply", "Protein supplied", tot["prot"] * (1 - P["food_loss"]) / 1000, "kg/d")
    s.res("prot_share", "Protein share of energy", prot_share * 100, "%")
    s.res("fat_share", "Fat share of energy", fat_share * 100, "%")
    C_fixed = tot["biomass"] * 0.42
    O2 = C_fixed * 32 / 12
    CO2 = C_fixed * 44 / 12
    s.res("O2_plants", "Gross photosynthetic O2 production", O2 / 1000, "kg/d")
    s.res("CO2_plants", "Gross CO2 fixation", CO2 / 1000, "kg/d")

    prot_ok = tot["prot"] * (1 - P["food_loss"]) >= D["food"]["prot"]
    s.note(f"Feeding {P['pop_nominal']} people needs {tot['A']:,.0f} m2 of lit growing area ({tot['A']/P['pop_nominal']:.0f} m2 per person incl. a {margin*100:.0f} % margin), stacked into {tot['F']:,.0f} m2 of deck.")
    s.note(f"Lighting dominates the ship's electricity: {tot['P']/1e6:.1f} MW ({tot['P']/P['pop_nominal']/1e3:.1f} kW per person) at {eff} umol/J. Every 10 % gain in LED efficacy saves ~{tot['P']/1e6*0.091:.1f} MW.")
    s.note(f"The diet supplies {prot_share*100:.0f} % of energy as protein and {fat_share*100:.0f} % as fat; protein target {'met' if prot_ok else 'NOT met'} ({tot['prot']*(1-P['food_loss'])/1000:.0f} kg/d vs {D['food']['prot']/1000:.0f} kg/d).")
    s.note("Crops are also the primary air-revitalisation system: gross photosynthesis exceeds human O2 demand because residue oxidation consumes part of it back (see ECL-01).")
    s.unc("Yields over decades in closed systems are unproven (Biosphere 2 under-produced, mainly from low light and pests). A 30 % yield shortfall (yield factor 0.7) raises area and lighting by 43 %, covered partly by the area margin and partly by stored food while yields recover.")
    s.unc("Vitamin B12 is not produced by plants; supplied by fish, insects, and bacterial fermentation (Propionibacterium) in the food plant.")
    for r in ("Wheeler R.M. 2003, Adv. Space Res. 31(1), 'Carbon balance in bioregenerative life support systems'",
              "Wheeler R.M. et al. 2003, 'Crop productivities and radiation use efficiencies for bioregenerative life support', Adv. Space Res. 41",
              "Bugbee B., Salisbury F. 1988, Plant Physiol. 88, 869 (wheat at 1,500 umol/m2/s, 60 g/m2/d)",
              "Kozai T. (ed.) 2016, 'Plant Factory', Academic Press", "DesignLights Consortium Horticultural QPL (LED efficacy)"):
        s.ref(r)

    # ---------------------------------------------------------- rotation & storage sheet
    r = Sheet("AGR-02", "Crop cycles, rotation, reserves and seed bank", "Agriculture and food",
              "Schedule production for continuous supply and size food reserves and genetic stores.")
    r.inp("plant_interval", "Planting interval for every crop", 7, "d", "design", "Weekly staggered sowing")
    r.eq("Cohorts per crop", "n = cycle / planting interval (continuous weekly harvest)")
    r.eq("Strategic reserve", "M = E_day x t_reserve / k_staple ; V = M / rho_bulk")
    cyc_rows = []
    for c in crops_out:
        cohorts = max(1, round(c["cycle"] / 7))
        cyc_rows.append([c["name"], c["cycle"], cohorts, round(c["area"] / cohorts), c["group"]])
    r.table("cohorts", ["Crop", "Cycle (d)", "Cohorts (weekly)", "Area per cohort m2", "Group"], cyc_rows)
    rot = [
        ["Hydroponic grain & tuber bays", "Wheat -> soybean -> potato -> pulses (nitrogen-fixing legume every 2nd cycle in solid-media beds)", "Breaks pathogen and root-exudate build-up"],
        ["Nutrient solution", "Each bay on its own solution loop, UV + ozone disinfection, full exchange every cycle", "Contains Pythium / Fusarium outbreaks to one bay"],
        ["Sanitation", "1 week fallow and steam/peroxide clean per cycle per bay", "Pest break"],
        ["Biosecurity", "12 sector airlocks, separate air per sector, quarantine nursery for new seed lots", "A blight cannot spread ring-wide"],
        ["Research plots", "5 % of area for breeding, variety trials, partial-g and low-light trials", "Continuous improvement over generations"],
    ]
    r.table("rotation", ["Element", "Practice", "Purpose"], rot)
    E_day = D["food"]["E_day"]
    reserve_d = r.inp("reserve_d", "Strategic food reserve", 730, "d", "design", "Survive a total crop failure while replanting (2 grain cycles + margin)")
    work_d = r.inp("working_d", "Working stock", 90, "d", "design")
    M_res = E_day * reserve_d / 3.6 / 1000          # kg of dry staples
    M_work = E_day * work_d / 3.6 / 1000
    r.res("M_reserve", "Strategic reserve mass (dry staples)", M_res / 1000, "t")
    r.res("V_reserve", "Strategic reserve volume (bulk 0.75 t/m3)", M_res / 750, "m3")
    r.res("M_working", "Working stock", M_work / 1000, "t")
    r.inp("accessions", "Seed-bank accessions (crop varieties + wild relatives + microbes)", 12000, "-", "design")
    r.res("seed_mass", "Seed bank mass (50 g per accession x 3 copies)", 12000 * 0.05 * 3 / 1000, "t")
    r.note(f"A {reserve_d}-day reserve ({M_res/1e3:,.0f} t of grains, legumes and oil) bridges a total crop loss; it is rotated (first-in first-out) and stored in the shielded core.")
    r.note("Seeds are kept in three copies: a working bank in each ring and a master vault at -20 C (plus liquid-nitrogen cryobank for tissue cultures and microbial consortia) in the core's most heavily shielded compartment. Accessions are regrown every 10-30 years depending on seed longevity.")
    r.unc("Seed viability under centuries of low-dose GCR is not measured; regeneration cycles reset accumulated damage.")

    D["ag"] = dict(A=tot["A"], F=tot["F"], F_sec=sec_area, P_light=tot["P"], transp=tot["transp"], edible=tot["edible"],
                   biomass=tot["biomass"], residue=residues, N=tot["N"], O2=O2, CO2=CO2, crops=crops_out,
                   prot_share=prot_share, fat_share=fat_share, M_reserve=M_res, M_working=M_work,
                   sol_volume=tot["A"] * P["sol_vol"] / 1000)
    return [s, r]
