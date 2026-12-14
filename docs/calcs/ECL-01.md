# ECL-01 — Atmosphere: O2, CO2, humidity and emergency reserves

**System:** Life support  
**Purpose:** Balance oxygen and carbon dioxide across people, crops and decomposers; size physicochemical backup and stored reserves.

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `p_cabin` | Cabin pressure | 101.3 | kPa | design |  |  |
| `o2_adult` | O2 per adult crew member (BVAD) | 0.816 | kg/d | data | Anderson et al. 2018, NASA/TP-2015-218570/REV1 |  |
| `co2_adult` | CO2 per adult (BVAD) | 1.04 | kg/d | data | BVAD 2018 |  |
| `kcal_per_LO2` | Caloric equivalent of O2 | 4.825 | kcal/L | data | Weir 1949 |  |
| `RQ` | Respiratory quotient | 0.87 | - | assumption |  |  |

## Governing equations

- **Population O2 from energy expenditure:** `m_O2 = (E / k_O2) x 1.429 g/L`
- **CO2 from respiratory quotient:** `n_CO2 = RQ n_O2 ;  m_CO2 = n_CO2 x 44.01`
- **CO2 rise with scrubbers off:** `d(ppm)/dt = m_CO2 / (rho_air V) x M_air / M_CO2 x 1e6`
- **O2 reserve:** `M = N_cap x m_O2,adult x t_reserve`
- **Chlorate candle:** `2 NaClO3 -> 2 NaCl + 3 O2 (45 % O2 by mass, 40 % practical)`
- **LiOH absorbent:** `2 LiOH + CO2 -> Li2CO3 + H2O (1.09 kg LiOH per kg CO2, 1.2 practical)`

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `O2_h` | Population O2 consumption (energy-based) | 616.6 | kg/d |
| `CO2_h` | Population CO2 production | 737.8 | kg/d |
| `O2_pc` | Per-person O2 (population mean) | 0.6166 | kg/d |
| `O2_design` | Physicochemical design load (BVAD x 1,200) | 979.2 | kg/d |
| `CO2_design` | CO2 removal design load (BVAD x 1,200) | 1,248 | kg/d |
| `O2_plants` | Gross O2 from crops | 1,441 | kg/d |
| `O2_decomp` | O2 consumed oxidising residues and food waste | 848.8 | kg/d |
| `O2_net` | Net O2 surplus (+) or deficit (-) | -24.225 | kg/d |
| `O2_closure` | Biological O2 closure (crops / consumers) | 98.347 | % |
| `m_air` | Air mass in the residential ring | 734.1 | t |
| `co2_rate` | CO2 rise if all scrubbing stops | 661.4 | ppm/d |
| `t_5000` | Time to 5,000 ppm (8-h exposure limit) | 6.048 | d |
| `t_20000` | Time to 2 % CO2 (severe impairment) | 28.728 | d |
| `t_O2` | Time for ppO2 to fall 21.2 -> 16 kPa with zero O2 production | 67.57 | d |
| `M_lox` | Stored LOX reserve (90 days, 1,200 people) | 88.128 | t |
| `V_lox` | LOX volume | 77.238 | m3 |
| `M_candle` | Chlorate candles (30 days) | 73.44 | t |
| `M_lioh` | LiOH canisters (30 days) | 44.928 | t |
| `latent_h` | Human water vapour to condense | 2.28 | t/d |
| `latent_ag` | Crop transpiration to condense | 329.3 | t/d |
| `P_co2` | CO2 removal and compression power | 46.113 | kW |
| `P_elec_full` | Electrolysis power at full backup duty | 285.6 | kW |
| `P_eclss` | Average ECLSS air power (10 % electrolysis duty, fans, TCC) | 1.504 | MW |

### Table: systems

| Function | Technology | Location | Readiness |
|---|---|---|---|
| Primary O2 / CO2 | Crops in the agricultural ring (photosynthesis) | Agricultural ring, all crop sectors | Biological, TRL 4-5 at this scale (BIOS-3, Lunar Palace 1) |
| O2 transfer | Pressure-swing adsorption O2 concentrators export O2 to the residential ring | A12 air plant -> spine rotary unions -> H12 | Demonstrated (industrial PSA) |
| CO2 removal | Regenerable solid-amine thermal-swing beds, 14 per ring; CO2 compressed and piped to crops | Every sector (12) + 2 central units in H12 | Demonstrated (ISS, Orion) |
| CO2 reduction | Sabatier + methane pyrolysis (Bosch-type carbon recovery) when crops are down | H12 and A12 plants | Demonstrated / development (TRL 6) |
| O2 generation (backup) | PEM water electrolysis, 100 % population capacity per ring | H12 and A12 | Demonstrated (ISS OGS) |
| Trace contaminants | Catalytic oxidiser + activated carbon + KMnO4/photocatalytic ethylene scrubbing | Every sector air handler | Demonstrated |
| Humidity | Condensing heat exchangers; condensate to water recovery | Every sector | Demonstrated |
| Nitrogen | LN2 make-up store for leakage | Core module | Demonstrated |
| Stored O2 | LOX 88 t (90 d) | Core module tanks | Demonstrated |
| Unpowered emergency | Chlorate candles 73 t + LiOH 45 t (30 d) | Refuge rooms in every sector | Demonstrated (submarines, ISS) |

## Engineering interpretation

- People consume 617 kg O2 and exhale 738 kg CO2 per day. Crops produce 1,441 kg O2/d gross; after oxidising residues the biological loop closes at 98 % and the physicochemical plant trims the difference.
- CO2, not O2, is the critical failure mode: with all scrubbing off, residential CO2 rises 661 ppm per day, reaching the 5,000 ppm limit in 6.0 days, while the O2 inventory alone lasts 68 days.
- Each ring's physicochemical plant is sized for the whole 1,200-person capacity, so either ring can keep everyone alive if the other's air system or crops fail.

## Uncertainty and open questions

- Long-duration biological air regeneration has been demonstrated only for small crews (BIOS-3: 3 people, 180 days; Lunar Palace 1: 4 people, 370 days).

## References

- Anderson M.S. et al. 2018, Life Support Baseline Values and Assumptions Document, NASA/TP-2015-218570/REV1
- Fu Y. et al. 2016, Astrobiology 16 (Lunar Palace 1 105-day test); 2018 370-day test
- Salisbury F. et al. 1997, Life Support Biosph. Sci. (BIOS-3)

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
