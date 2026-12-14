"""Destination science: the Proxima Centauri system and what is (and is not) known about Proxima b."""
import math
from .core import Sheet, LY, AU, M_EARTH, R_EARTH, L_SUN, S_EARTH, SIGMA, GRAV, M_SUN, YEAR, DAY


def run(P, D):
    s = Sheet("DST-01", "Destination: Proxima Centauri b", "Destination",
              "Establish the target's measured properties, derived habitability indicators and their uncertainty.")
    d_ly = s.inp("dist_ly", "Distance to Proxima Centauri", P["dist_ly"], "ly", "data", "Gaia DR3 parallax 768.07 +/- 0.05 mas")
    L = s.inp("L_star", "Proxima luminosity", 0.00155, "L_sun", "data", "Boyajian et al. 2012 (+/-0.00006)")
    Ms = s.inp("M_star", "Proxima mass", 0.1221, "M_sun", "data", "Mann et al. 2015; Kervella et al. 2017")
    Teff = s.inp("Teff", "Proxima effective temperature", 2980.0, "K", "data", "Ribas et al. 2017 (+/-80 K)")
    Rs = s.inp("R_star", "Proxima radius", 0.141, "R_sun", "data", "Ribas et al. 2017 (+/-0.007)")
    P_orb = s.inp("P_b", "Proxima b orbital period", 11.1868, "d", "data", "Anglada-Escude et al. 2016; Faria et al. 2022")
    a = s.inp("a_b", "Proxima b semi-major axis", 0.04856, "AU", "data", "Faria et al. 2022 (ESPRESSO)")
    msini = s.inp("msini_b", "Proxima b minimum mass m sin i", 1.07, "M_earth", "data", "Faria et al. 2022 (+/-0.06)")
    e_max = s.inp("e_b", "Proxima b eccentricity", 0.02, "-", "data", "Faria et al. 2022: consistent with 0 (95 % < 0.35 in 2016 data)")
    A_lo = s.inp("A_lo", "Bond albedo, low case", 0.1, "-", "assumption")
    A_hi = s.inp("A_hi", "Bond albedo, high case", 0.4, "-", "assumption")

    s.eq("Distance", "D = d_ly x 9.4607e15 m")
    s.eq("Instellation", "S/S_earth = (L/L_sun) / (a/AU)^2")
    s.eq("Equilibrium temperature", "T_eq = [S (1-A) / (f sigma)]^(1/4), f = 4 (full redistribution) or 2 (dayside only)")
    s.eq("Kepler check", "a^3 = G (M* + m) P^2 / 4 pi^2")
    s.eq("True mass for isotropic inclination", "P(m > m0) = sqrt(1 - (m sin i / m0)^2)  ->  median m = m sin i / sin 60 deg")
    s.eq("Rocky mass-radius (Zeng et al. 2016)", "R/R_earth ~ (M/M_earth)^0.27 for Earth-like composition")

    D_m = d_ly * LY
    S = L / a ** 2
    teq = {}
    for A in (A_lo, 0.3, A_hi):
        for f, lab in ((4, "full"), (2, "dayside")):
            teq[(A, lab)] = (S * S_EARTH * (1 - A) / (f * SIGMA)) ** 0.25
    a_kepler = (GRAV * Ms * M_SUN * (P_orb * DAY) ** 2 / (4 * math.pi ** 2)) ** (1 / 3) / AU
    m_med = msini / math.sin(math.radians(60))
    m_90 = msini / math.sqrt(1 - 0.9 ** 2)   # 90 % of isotropic inclinations give m below this
    R_rock = m_med ** 0.27
    g_surf = m_med / R_rock ** 2
    L_check = Rs ** 2 * (Teff / 5772.0) ** 4

    s.res("D_m", "Distance", D_m, "m")
    s.res("light_time", "One-way light time Earth-Proxima", d_ly, "yr")
    s.res("S_b", "Instellation at Proxima b", S, "S_earth")
    s.res("Teq_03_full", "T_eq (A=0.3, full redistribution)", teq[(0.3, "full")], "K")
    s.res("Teq_03_day", "T_eq (A=0.3, dayside only, tidally locked)", teq[(0.3, "dayside")], "K")
    s.res("Teq_min", "T_eq range low (A=0.4, full)", teq[(A_hi, "full")], "K")
    s.res("Teq_max", "T_eq range high (A=0.1, dayside)", teq[(A_lo, "dayside")], "K")
    s.res("a_kepler", "Kepler-check semi-major axis from P and M*", a_kepler, "AU")
    s.res("m_median", "Median true mass (isotropic inclination)", m_med, "M_earth")
    s.res("m_90", "90th-percentile true mass", m_90, "M_earth")
    s.res("R_rocky", "Radius if Earth-like rocky (median mass)", R_rock, "R_earth")
    s.res("g_surface", "Surface gravity if Earth-like rocky", g_surf, "g")
    s.res("L_SB_check", "Luminosity from R and Teff (Stefan-Boltzmann check)", L_check, "L_sun")

    s.asm("Proxima b does not transit (Jenkins et al. 2019), so its radius, density and atmosphere are not measured.")
    s.asm("The planet is expected to be tidally locked or in a 3:2 spin-orbit resonance (Ribas et al. 2016).")
    s.note(f"Proxima b receives {S:.2f}x Earth's instellation, inside the conservative habitable zone; with Bond albedo 0.1-0.4 its equilibrium temperature spans {teq[(A_hi,'full')]:.0f}-{teq[(A_lo,'dayside')]:.0f} K. Surface temperature depends on an atmosphere that may not exist.")
    s.note("Habitability is unconfirmed. The red dwarf delivers ~30x Earth's EUV and ~250x its X-ray flux (Ribas et al. 2016) and frequent flares, including a 2016 superflare (Howard et al. 2018). Models show an Earth-like atmosphere could be stripped within 10-100 Myr unless replenished (Garcia-Sage et al. 2017; Airapetian et al. 2017).")
    s.note("The mission is therefore designed so that the ship itself remains a viable permanent habitat if the planet is unsuitable (the 'no-go' branch of the arrival strategy).")
    s.unc("True mass: m sin i is measured, i is not. If the inclination is low the planet could be a super-Earth or mini-Neptune; the 90th-percentile mass for random inclination is "
          f"{m_90:.2f} M_earth.")
    s.unc("Equilibrium temperature uncertainty is dominated by albedo and heat redistribution, not by stellar data.")
    s.unc("Stellar wind pressure at Proxima b is estimated at 10^3-10^4 times the solar wind at Earth (Garraffo et al. 2016); magnetospheric protection depends on an unmeasured planetary field.")

    rows = [
        ["Proxima Centauri", "M5.5 V red dwarf, flare star", "0.1221 M_sun, 0.141 R_sun, 0.00155 L_sun, ~4.85 Gyr", "Measured"],
        ["Proxima b", "Rocky? (m sin i = 1.07 M_earth)", "P 11.19 d, a 0.0486 AU, S 0.66 S_earth", "Measured (RV)"],
        ["Proxima d", "Sub-Earth", "m sin i 0.26 M_earth, P 5.12 d", "Measured (RV, Faria 2022)"],
        ["Proxima c", "Candidate super-Earth / mini-Neptune", "~7 M_earth, P ~1,900 d", "Disputed (Damasso 2020)"],
        ["Alpha Cen A/B", "G2 V + K1 V binary", "~13,000 AU (0.21 ly) from Proxima", "Measured"],
    ]
    s.table("system", ["Body", "Type", "Key parameters", "Status"], rows, "Proxima / Alpha Centauri system (2026 knowledge)")

    unknowns = [
        ["Atmosphere", "Unknown; may be stripped", "JWST cannot use transits; ELT/ANDES reflected-light spectroscopy (2030s)", "High"],
        ["Surface temperature", f"{teq[(A_hi,'full')]:.0f}-{teq[(A_lo,'dayside')]:.0f} K equilibrium, real value needs atmosphere", "Thermal phase curve (JWST MIRI attempted)", "High"],
        ["Water inventory", "Could have lost an Earth ocean in pre-main-sequence phase (Ribas 2016)", "Spectroscopy, ship's own approach survey", "High"],
        ["Magnetic field", "Unknown", "Radio emission searches; in-situ magnetometer", "High"],
        ["Radius / composition", f"~{R_rock:.2f} R_earth if rocky", "Astrometry (Gaia DR4/5) gives true mass", "Medium"],
        ["Flare environment", "Frequent flares; superflare 2016", "Continuous monitoring (TESS, ground)", "Medium (measured)"],
    ]
    s.table("unknowns", ["Property", "Current knowledge", "How it gets resolved", "Mission impact"], unknowns)
    for r in ("Anglada-Escude G. et al. 2016, Nature 536, 437", "Faria J.P. et al. 2022, A&A 658, A115",
              "Ribas I. et al. 2016, A&A 596, A111", "Howard W.S. et al. 2018, ApJL 860, L30",
              "Garraffo C. et al. 2016, ApJL 833, L4", "Garcia-Sage K. et al. 2017, ApJL 844, L13",
              "Jenkins J.S. et al. 2019, MNRAS 487, 268", "Zeng L. et al. 2016, ApJ 819, 127"):
        s.ref(r)

    D["dest"] = dict(D_m=D_m, d_ly=d_ly, S=S, teq_lo=teq[(A_hi, "full")], teq_hi=teq[(A_lo, "dayside")],
                     teq_mid=teq[(0.3, "full")], m_med=m_med, m_90=m_90, R=R_rock, g=g_surf, a_AU=a, P_d=P_orb,
                     msini=msini)
    return [s]
