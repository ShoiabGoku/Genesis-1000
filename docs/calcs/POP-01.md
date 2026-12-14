# POP-01 — Population dynamics and genetic sustainability

**System:** Human habitation  
**Purpose:** Test whether ~1,000 people can remain demographically stable and genetically healthy for ~10 generations.

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `pop_nominal` | Target population | 1,000 | persons | requirement |  |  |
| `le_birth` | Life expectancy at birth | 82 | yr | assumption | WHO high-income range |  |
| `gen_interval` | Generation interval | 30 | yr | assumption | Fenner 2005 |  |
| `Vk` | Variance of lifetime family size | 0.8 | - | design |  |  |
| `donor_bank` | Cryopreserved donor bank | 10,000 | donors | design |  |  |

## Governing equations

- **Mortality (Gompertz-Makeham):** `mu(x) = A + B e^(c x);  q(x) = 1 - e^(-mu(x));  B solved so e0 = life expectancy`
- **Birth controller (forward-looking):** `B*(t) = (1/H) E[deaths of the present population over the next H = 30 yr] + 0.15 (N_target - N);  p_birth(x) = f(x) B* / sum f(x) W(x);  B* <= E[deaths] when N > capacity - 50`
- **Effective size, overlapping generations (Hill 1972):** `Ne = 4 N_b L / (2 + V_k)`
- **Heterozygosity retained:** `H_t / H_0 = (1 - 1/(2 Ne))^(t/L)`
- **Founder retention of an allele of frequency p:** `P(kept) = 1 - (1 - p)^(2 N)`
- **Inbreeding with gamete-bank gene flow (island model):** `F_eq = 1 / (1 + 4 Ne m)`

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `e0_check` | Life expectancy reproduced by the life table | 82 | yr |
| `births_yr` | Steady-state births per year | 12.237 | 1/yr |
| `Ne` | Effective population size (managed families) | 524.4 | persons |
| `Ne_ratio` | Ne / N | 0.5244 | - |
| `Ne_poisson` | Ne if family sizes were random (V_k = 2) | 367.1 | persons |
| `mc_runs` | Monte Carlo runs | 300 | - |
| `mc_min` | Lowest population in any run | 919.0 | persons |
| `mc_max` | Highest population in any run | 1,071 | persons |
| `p_below_900` | Probability of ever falling below 900 | 0 | - |
| `p_above_1200` | Probability of ever exceeding capacity 1,200 | 0 | - |
| `dependency_ss` | Steady-state dependency ratio (<15 and 65+ per working-age adult) | 0.7555 | - |
| `dependency_max` | Peak dependency ratio (founder ageing wave) | 1.503 | - |
| `F_eq_bank` | Equilibrium inbreeding if 10 % of births per generation use banked gametes | 0.4745 | % |

### Table: iteration

_Deterministic projections over 320 years. The first design let the population sag when the founders aged together._

| Founder age structure | Birth policy | Lowest N | Highest N | Peak dependency ratio | Status |
|---|---|---|---|---|---|
| Narrow (80 % aged 21-40) | Replace this year's deaths | 836 | 1,000 | 4.47 | first iteration |
| Narrow (80 % aged 21-40) | Replace next 30 years' expected deaths | 924 | 1,068 | 3.39 |  |
| Broad (25 % children, 70 % aged 18-50) | Replace this year's deaths | 923 | 1,000 | 1.87 |  |
| Broad (25 % children, 70 % aged 18-50) | Replace next 30 years' expected deaths | 966 | 1,050 | 1.5 | selected |

### Table: heterozygosity

_For scale: offspring of second cousins have F = 1.56 %, of first cousins F = 6.25 %._

| Years | Generations | Heterozygosity lost, managed (%) | Lost, random families (%) |
|---|---|---|---|
| 100 | 3.3 | 0.32 | 0.45 |
| 250 | 8.3 | 0.79 | 1.13 |
| 500 | 16.7 | 1.58 | 2.25 |

### Table: founder_alleles

| Allele frequency in source population | Kept by 1,000 founders (%) | Kept with 10,000-donor bank (%) |
|---|---|---|
| 0.01 | 100.0 | 100.0 |
| 0.001 | 86.5 | 100.0 |
| 1.000e-04 | 18.1 | 86.5 |

### Table: literature

| Study | Minimum population | Conditions |
|---|---|---|
| Moore 2003 | 150-180 | Strict marriage rules, 2,000-yr voyage |
| Marin & Beluffi 2018 (HERITAGE) | 98 minimum | Monte Carlo, strict breeding and social engineering |
| Smith 2014 | 14,000-44,000 | Retain genetic variation for 5 generations without intervention |
| Franklin 1980; Frankham 2014 | Ne >= 50 short term, Ne >= 500-1,000 long term | Conservation-genetics rule of thumb |
| This design | N = 1000, Ne ~ 524 | Managed family size + 10,000-donor cryobank + carrier screening |

## Engineering interpretation

- The managed population is stable: across 300 stochastic runs it never left 919-1071 people over 320 years, and births settle at ~12.2 per year.
- Effective size Ne ~ 524 meets the Frankham (2014) long-term threshold (Ne >= 500) only because family sizes are equalised; with random family sizes Ne would drop to ~367.
- 1,000 people is therefore NOT automatically sustainable: it works only with (1) voluntary family-size guidance, (2) carrier screening and partner-matching advice to avoid recessive disease, and (3) a cryopreserved gamete/embryo bank that adds new genomes each generation and caps inbreeding.
- Design iteration: the first founder set (80 % aged 21-40) with a 'replace this year's deaths' birth rule let the population sag to 836 and the dependency ratio spike to 4.47 when the founders aged together. Broadening the founder ages and planning births against the next 30 years of expected deaths holds the population at 966-1050 with a peak dependency ratio of 1.5.
- The founder ageing wave is still the hardest demographic period (decades 4-7): healthy over-65s continue in teaching, archives and light work, and the second generation is planned to be large enough to staff every trade.

## Uncertainty and open questions

- Cryopreserved germ cells accumulate radiation damage without repair; the bank sits in the most heavily shielded vault and is refreshed by a working bank in each ring.
- Social acceptance of reproductive guidance over 10 generations is the largest uncertainty and cannot be engineered; it is a governance problem (see Risks).

## References

- Hill W.G. 1972, Biometrics 28, 'Effective size of populations with overlapping generations'
- Frankham R. et al. 2014, Biol. Conserv. 170, 56
- Smith C.M. 2014, Acta Astronautica 97, 16
- Marin F., Beluffi C. 2018, JBIS 71, 45
- Moore J.H. 2003, 'Kin-based crews for interstellar multi-generational space travel'

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
