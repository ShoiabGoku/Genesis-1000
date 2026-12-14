"""Population: demographic projection, Monte Carlo stability, genetic diversity, and food demand by age."""
import math
import numpy as np
from .core import Sheet

AGES = np.arange(111)


def gompertz_q(le_target, c=0.095, A=2.0e-4, q0=0.003):
    """Annual death probabilities q(x) from a Gompertz-Makeham hazard, B solved so e0 = le_target."""
    def e0(B):
        mu = A + B * np.exp(c * AGES)
        q = 1 - np.exp(-mu)
        q[0] = q0
        q[-1] = 1.0
        l = np.concatenate(([1.0], np.cumprod(1 - q)[:-1]))
        L = (l + np.concatenate((l[1:], [0]))) / 2
        return L.sum(), q, l
    lo, hi = 1e-7, 1e-3
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if e0(mid)[0] > le_target:
            lo = mid
        else:
            hi = mid
    e, q, l = e0(mid)
    return q, l, e


def fertility_shape(mean_age):
    """Age-specific fertility shape (normalised to 1), ages 18-45, peak near the generation interval."""
    f = np.exp(-0.5 * ((AGES - mean_age) / 5.5) ** 2)
    f[(AGES < 18) | (AGES > 45)] = 0
    return f / f.sum()


def kcal_need(age, male):
    """Estimated energy needs, moderately active (USDA Dietary Guidelines 2020-25, Appendix 2)."""
    tbl = [(1, 700, 700), (2, 950, 950), (4, 1250, 1250), (9, 1500, 1400), (14, 2000, 1800),
           (19, 2700, 2100), (31, 2700, 2150), (51, 2550, 2050), (71, 2350, 1850), (200, 2150, 1700)]
    for lim, m, f in tbl:
        if age < lim:
            return m if male else f


def protein_rda(age, male):
    """RDA protein g/day (IOM 2005) for reference body weights."""
    tbl = [(1, 11, 11), (4, 13, 13), (9, 19, 19), (14, 34, 34), (19, 52, 46), (200, 56, 46)]
    for lim, m, f in tbl:
        if age < lim:
            return m if male else f


def founders(N):
    """Designed founder age structure. A broad band smooths the founder mortality wave (see POP-01):
    25 % children 0-17 (families travel together), 70 % adults 18-50, 5 % senior specialists 46-60."""
    W = np.zeros(111)
    M = np.zeros(111)
    kids = int(0.25 * N)
    seniors = int(0.05 * N)
    adults = N - kids - seniors
    for i in range(kids):
        (W if i % 2 else M)[i % 18] += 1
    for i in range(adults):
        (W if i % 2 else M)[18 + i % 33] += 1
    for i in range(seniors):
        (W if i % 2 else M)[46 + i % 15] += 1
    return W, M


def founders_narrow(N):
    """First-iteration founder structure (10 % children, 80 % aged 21-40, 10 % aged 41-50), kept for comparison."""
    W = np.zeros(111)
    M = np.zeros(111)
    kids = int(0.10 * N)
    seniors = int(0.10 * N)
    adults = N - kids - seniors
    for i in range(kids):
        (W if i % 2 else M)[i % 11] += 1
    for i in range(adults):
        (W if i % 2 else M)[21 + i % 20] += 1
    for i in range(seniors):
        (W if i % 2 else M)[41 + i % 10] += 1
    return W, M


def project(P, years, rng=None, target=None, policy="forward", founder_fn=None, horizon=30):
    """Annual cohort projection with a birth-allotment controller.
    policy 'replace': births = this year's expected deaths + 0.15 (target - N)
    policy 'forward': births = mean expected deaths of the current population over the next `horizon` years
                      + 0.15 (target - N), never more than replacement when within 50 of capacity
    rng=None -> deterministic expected values; otherwise binomial births and deaths (Monte Carlo)."""
    N0 = P["pop_nominal"]
    target = target or N0
    capacity = P["pop_capacity"]
    q, l, e0 = gompertz_q(P["le_birth"])
    surv = 1 - q
    fshape = fertility_shape(P["gen_interval"])
    W, M = (founder_fn or founders)(N0)
    W = W.astype(float)
    M = M.astype(float)
    hist = dict(N=[], births=[], deaths=[], over65=[], under15=[])
    srb_m = 1.05 / 2.05
    for t in range(years):
        N = W.sum() + M.sum()
        exp_deaths = (W * q).sum() + (M * q).sum()
        if policy == "replace":
            desired = max(exp_deaths + 0.15 * (target - N), 0.0)
        else:
            w, m = W.copy(), M.copy()
            for _ in range(horizon):
                w = np.concatenate(([0.0], (w * surv)[:-1]))
                m = np.concatenate(([0.0], (m * surv)[:-1]))
            fut = (N - w.sum() - m.sum()) / horizon
            desired = max(fut + 0.15 * (target - N), 0.0)
            if N > capacity - 50:
                desired = min(desired, exp_deaths)
        cap = (W * fshape).sum()
        s = desired / cap if cap > 0 else 0
        prob = np.clip(fshape * s, 0, 0.35)
        if rng is None:
            births = (W * prob).sum()
            dW = W * q
            dM = M * q
        else:
            births = rng.binomial(W.astype(int), prob).sum()
            dW = rng.binomial(W.astype(int), q)
            dM = rng.binomial(M.astype(int), q)
        W = W - dW
        M = M - dM
        W = np.concatenate(([0.0], W[:-1]))
        M = np.concatenate(([0.0], M[:-1]))
        if rng is None:
            M[0] = births * srb_m
            W[0] = births * (1 - srb_m)
        else:
            bm = rng.binomial(int(births), srb_m)
            M[0] = bm
            W[0] = births - bm
        hist["N"].append(W.sum() + M.sum())
        hist["births"].append(float(births))
        hist["deaths"].append(float(dW.sum() + dM.sum()))
        hist["over65"].append(float(W[65:].sum() + M[65:].sum()))
        hist["under15"].append(float(W[:15].sum() + M[:15].sum()))
    return hist, W, M, e0, q, l


def run(P, D):
    sheets = []
    s = Sheet("POP-01", "Population dynamics and genetic sustainability", "Human habitation",
              "Test whether ~1,000 people can remain demographically stable and genetically healthy for ~10 generations.")
    N0 = s.inp("pop_nominal", "Target population", P["pop_nominal"], "persons", "requirement")
    le = s.inp("le_birth", "Life expectancy at birth", P["le_birth"], "yr", "assumption", "WHO high-income range")
    L = s.inp("gen_interval", "Generation interval", P["gen_interval"], "yr", "assumption", "Fenner 2005")
    Vk = s.inp("Vk", "Variance of lifetime family size", P["Vk"], "-", "design")
    s.inp("donor_bank", "Cryopreserved donor bank", P["donor_bank"], "donors", "design")
    s.eq("Mortality (Gompertz-Makeham)", "mu(x) = A + B e^(c x);  q(x) = 1 - e^(-mu(x));  B solved so e0 = life expectancy")
    s.eq("Birth controller (forward-looking)", "B*(t) = (1/H) E[deaths of the present population over the next H = 30 yr] + 0.15 (N_target - N);  p_birth(x) = f(x) B* / sum f(x) W(x);  B* <= E[deaths] when N > capacity - 50")
    s.eq("Effective size, overlapping generations (Hill 1972)", "Ne = 4 N_b L / (2 + V_k)")
    s.eq("Heterozygosity retained", "H_t / H_0 = (1 - 1/(2 Ne))^(t/L)")
    s.eq("Founder retention of an allele of frequency p", "P(kept) = 1 - (1 - p)^(2 N)")
    s.eq("Inbreeding with gamete-bank gene flow (island model)", "F_eq = 1 / (1 + 4 Ne m)")

    years = 320
    hist, W, M, e0, q, l = project(P, years)
    Nb = np.mean(hist["births"][-100:])
    Ne = 4 * Nb * L / (2 + Vk)
    Ne_poisson = 4 * Nb * L / (2 + 2.0)
    s.res("e0_check", "Life expectancy reproduced by the life table", e0, "yr")
    s.res("births_yr", "Steady-state births per year", Nb, "1/yr")
    s.res("Ne", "Effective population size (managed families)", Ne, "persons")
    s.res("Ne_ratio", "Ne / N", Ne / N0, "-")
    s.res("Ne_poisson", "Ne if family sizes were random (V_k = 2)", Ne_poisson, "persons")
    D.setdefault("pop", {})["Ne"] = Ne

    # Monte Carlo
    rng = np.random.default_rng(20261213)
    runs = 12 if P.get("_fast") else 300
    trajs = np.array([project(P, years, rng)[0]["N"] for _ in range(runs)])
    p5, p50, p95 = np.percentile(trajs, [5, 50, 95], axis=0)
    mn = trajs.min(axis=1)
    mx = trajs.max(axis=1)
    s.res("mc_runs", "Monte Carlo runs", runs, "-")
    s.res("mc_min", "Lowest population in any run", float(mn.min()), "persons")
    s.res("mc_max", "Highest population in any run", float(mx.max()), "persons")
    s.res("p_below_900", "Probability of ever falling below 900", float((mn < 900).mean()), "-")
    s.res("p_above_1200", "Probability of ever exceeding capacity 1,200", float((mx > P["pop_capacity"]).mean()), "-")

    # age structure and dependency
    dep = (np.array(hist["over65"]) + np.array(hist["under15"])) / np.maximum(np.array(hist["N"]) - np.array(hist["over65"]) - np.array(hist["under15"]), 1)
    s.res("dependency_ss", "Steady-state dependency ratio (<15 and 65+ per working-age adult)", float(dep[-1]), "-")
    s.res("dependency_max", "Peak dependency ratio (founder ageing wave)", float(dep.max()), "-")

    # design iteration: founder age structure x birth policy (deterministic)
    it_rows = []
    for fname, ffn in (("Narrow (80 % aged 21-40)", founders_narrow), ("Broad (25 % children, 70 % aged 18-50)", founders)):
        for pol, plab in (("replace", "Replace this year's deaths"), ("forward", "Replace next 30 years' expected deaths")):
            h_ = project(P, years, policy=pol, founder_fn=ffn)[0]
            Nn = np.array(h_["N"])
            o_ = np.array(h_["over65"])
            u_ = np.array(h_["under15"])
            dp = (o_ + u_) / np.maximum(Nn - o_ - u_, 1)
            sel = "selected" if (ffn is founders and pol == "forward") else ("first iteration" if (ffn is founders_narrow and pol == "replace") else "")
            it_rows.append([fname, plab, round(float(Nn.min())), round(float(Nn.max())), round(float(dp.max()), 2), sel])
    s.table("iteration", ["Founder age structure", "Birth policy", "Lowest N", "Highest N", "Peak dependency ratio", "Status"], it_rows,
            "Deterministic projections over 320 years. The first design let the population sag when the founders aged together.")

    # genetics over mission (trip time filled in later by run_all; use 250 yr reference here)
    rows = []
    for T in (100, 250, 500):
        gens = T / L
        H = (1 - 1 / (2 * Ne)) ** gens
        Hp = (1 - 1 / (2 * Ne_poisson)) ** gens
        rows.append([T, round(gens, 1), round((1 - H) * 100, 2), round((1 - Hp) * 100, 2)])
    s.table("heterozygosity", ["Years", "Generations", "Heterozygosity lost, managed (%)", "Lost, random families (%)"], rows,
            "For scale: offspring of second cousins have F = 1.56 %, of first cousins F = 6.25 %.")
    m_flow = 0.10
    F_eq = 1 / (1 + 4 * Ne * m_flow)
    s.res("F_eq_bank", "Equilibrium inbreeding if 10 % of births per generation use banked gametes", F_eq * 100, "%")
    allele_rows = []
    for pfreq in (0.01, 0.001, 0.0001):
        allele_rows.append([pfreq, round((1 - (1 - pfreq) ** (2 * N0)) * 100, 1), round((1 - (1 - pfreq) ** (2 * P["donor_bank"])) * 100, 1)])
    s.table("founder_alleles", ["Allele frequency in source population", "Kept by 1,000 founders (%)", "Kept with 10,000-donor bank (%)"], allele_rows)

    lit = [
        ["Moore 2003", "150-180", "Strict marriage rules, 2,000-yr voyage"],
        ["Marin & Beluffi 2018 (HERITAGE)", "98 minimum", "Monte Carlo, strict breeding and social engineering"],
        ["Smith 2014", "14,000-44,000", "Retain genetic variation for 5 generations without intervention"],
        ["Franklin 1980; Frankham 2014", "Ne >= 50 short term, Ne >= 500-1,000 long term", "Conservation-genetics rule of thumb"],
        ["This design", f"N = {N0}, Ne ~ {Ne:.0f}", "Managed family size + 10,000-donor cryobank + carrier screening"],
    ]
    s.table("literature", ["Study", "Minimum population", "Conditions"], lit)

    s.note(f"The managed population is stable: across {runs} stochastic runs it never left {mn.min():.0f}-{mx.max():.0f} people over {years} years, and births settle at ~{Nb:.1f} per year.")
    s.note(f"Effective size Ne ~ {Ne:.0f} meets the Frankham (2014) long-term threshold (Ne >= 500) only because family sizes are equalised; with random family sizes Ne would drop to ~{Ne_poisson:.0f}.")
    s.note("1,000 people is therefore NOT automatically sustainable: it works only with (1) voluntary family-size guidance, (2) carrier screening and partner-matching advice to avoid recessive disease, and (3) a cryopreserved gamete/embryo bank that adds new genomes each generation and caps inbreeding.")
    s.note(f"Design iteration: the first founder set (80 % aged 21-40) with a 'replace this year's deaths' birth rule let the population sag to {it_rows[0][2]} and the dependency ratio spike to {it_rows[0][4]} when the founders aged together. Broadening the founder ages and planning births against the next 30 years of expected deaths holds the population at {it_rows[3][2]}-{it_rows[3][3]} with a peak dependency ratio of {it_rows[3][4]}.")
    s.note("The founder ageing wave is still the hardest demographic period (decades 4-7): healthy over-65s continue in teaching, archives and light work, and the second generation is planned to be large enough to staff every trade.")
    s.unc("Cryopreserved germ cells accumulate radiation damage without repair; the bank sits in the most heavily shielded vault and is refreshed by a working bank in each ring.")
    s.unc("Social acceptance of reproductive guidance over 10 generations is the largest uncertainty and cannot be engineered; it is a governance problem (see Risks).")
    for r in ("Hill W.G. 1972, Biometrics 28, 'Effective size of populations with overlapping generations'",
              "Frankham R. et al. 2014, Biol. Conserv. 170, 56", "Smith C.M. 2014, Acta Astronautica 97, 16",
              "Marin F., Beluffi C. 2018, JBIS 71, 45", "Moore J.H. 2003, 'Kin-based crews for interstellar multi-generational space travel'"):
        s.ref(r)
    sheets.append(s)

    # ------------------------------------------------------------------ food demand by age
    n = Sheet("NUT-01", "Food energy and macronutrient demand", "Agriculture and food",
              "Turn the steady-state age structure into daily energy, protein, fat and carbohydrate demand.")
    n.inp("pop_nominal", "Population", N0, "persons", "requirement")
    n.inp("food_loss", "Harvest-to-plate loss", P["food_loss"], "-", "assumption")
    n.eq("Energy demand", "E = sum_x [W(x) e_F(x) + M(x) e_M(x)] + B (0.75 yr x 300 kcal + 0.5 yr x 450 kcal)")
    n.eq("Macronutrient split", "protein >= max(RDA, 15 % energy); fat 30 % energy; carbohydrate remainder (4 / 9 / 4 kcal/g)")
    E = sum(W[a] * kcal_need(a, False) + M[a] * kcal_need(a, True) for a in range(111))
    Nss = W.sum() + M.sum()
    E *= N0 / Nss
    preg = Nb * (0.75 * 300 + 0.5 * 450)
    E_tot = E + preg
    prot_rda = sum(W[a] * protein_rda(a, False) + M[a] * protein_rda(a, True) for a in range(111)) * N0 / Nss
    E_pc = E_tot / N0
    prot_target = max(prot_rda * 1.25, 0.15 * E_tot / 4)
    fat_t = 0.30 * E_tot / 9
    carb_t = (E_tot - prot_target * 4 - fat_t * 9) / 4
    n.res("E_day", "Population energy demand (eaten)", E_tot, "kcal/d")
    n.res("E_pc", "Mean per-capita energy", E_pc, "kcal/person/d")
    n.res("E_prod", "Energy that must be produced (incl. losses)", E_tot / (1 - P["food_loss"]), "kcal/d")
    n.res("prot_rda", "Protein RDA total", prot_rda, "g/d")
    n.res("prot_target", "Protein design target (1.25 x RDA or 15 % energy)", prot_target, "g/d")
    n.res("fat_target", "Fat target (30 % energy)", fat_t, "g/d")
    n.res("carb_target", "Carbohydrate (remainder)", carb_t, "g/d")
    groups = [("Infants 0-1", 0, 1), ("Children 1-8", 1, 9), ("Youth 9-18", 9, 19), ("Adults 19-50", 19, 51), ("Adults 51-70", 51, 71), ("Elders 71+", 71, 111)]
    rows = []
    for name, a0, a1 in groups:
        cnt = (W[a0:a1].sum() + M[a0:a1].sum()) * N0 / Nss
        en = sum(W[a] * kcal_need(a, False) + M[a] * kcal_need(a, True) for a in range(a0, a1)) * N0 / Nss
        pr = sum(W[a] * protein_rda(a, False) + M[a] * protein_rda(a, True) for a in range(a0, a1)) * N0 / Nss
        rows.append([name, round(cnt), round(en / max(cnt, 1e-9)), round(en / 1000), round(pr / 1000, 2)])
    rows.append(["Pregnancy and lactation", "", "", round(preg / 1000), ""])
    n.table("by_age", ["Group", "People (steady state)", "kcal/person/d", "Mcal/d total", "Protein RDA (kg/d)"], rows)
    n.note(f"The steady-state population needs {E_tot/1e6:.2f} Gcal/d ({E_pc:.0f} kcal per person, lower than an adult's 2,500 because ~{(W[:15].sum()+M[:15].sum())/Nss*100:.0f} % are children).")
    n.note("Protein is set at 1.25x RDA to protect muscle and bone over a lifetime; plant-dominated diets need varied protein sources (legumes + grains) for complete amino-acid profiles.")
    n.unc("Activity level drives energy need +/-15 %; the 30 % growing-area margin covers it.")
    n.ref("USDA/HHS Dietary Guidelines for Americans 2020-2025, Appendix 2 (estimated calorie needs)")
    n.ref("Institute of Medicine 2005, Dietary Reference Intakes for energy and macronutrients")
    sheets.append(n)

    yrs = list(range(1, years + 1))
    step = 2
    D["pop"].update(dict(
        N0=N0, Ne=Ne, Ne_poisson=Ne_poisson, births=Nb, e0=e0,
        series=dict(t=yrs[::step], det=[round(x, 1) for x in hist["N"][::step]],
                    p5=[round(x, 1) for x in p5[::step]], p50=[round(x, 1) for x in p50[::step]], p95=[round(x, 1) for x in p95[::step]],
                    dep=[round(float(x), 3) for x in dep[::step]]),
        pyramid=dict(W=[round(float(x) * N0 / Nss, 2) for x in W[:100]], M=[round(float(x) * N0 / Nss, 2) for x in M[:100]]),
        mc_min=float(mn.min()), mc_max=float(mx.max()),
    ))
    D["food"] = dict(E_day=E_tot, E_pc=E_pc, E_prod=E_tot / (1 - P["food_loss"]), prot=prot_target, fat=fat_t, carb=carb_t,
                     prot_rda=prot_rda)
    return sheets
