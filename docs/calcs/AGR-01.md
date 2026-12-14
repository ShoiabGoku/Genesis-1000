# AGR-01 — Crop plan, growing area and lighting

**System:** Agriculture and food  
**Purpose:** Size the cultivated area, lighting power, water and nutrients to feed the population from crops grown on board.

## Inputs

| Symbol | Quantity | Value | Unit | Kind | Source | Range |
|---|---|---|---|---|---|---|
| `E_prod` | Energy to produce (incl. losses) | 2,313,372 | kcal/d | design | NUT-01 |  |
| `yield_factor` | Yield factor on design yields | 1 | - | assumption |  | 0.7 – 1.2 |
| `led_eff` | LED system efficacy | 3 | umol/J | assumption | DLC Horticultural QPL 2025 | 2.4 – 3.8 |
| `ag_margin` | Area margin | 0.3 | - | design |  |  |
| `rack_fraction` | Rack footprint / deck area | 0.62 | - | design |  |  |

## Governing equations

- **Edible mass for crop i:** `m_i = f_i E_prod / k_i   (k_i = kcal per g edible dry mass)`
- **Growing area:** `A_i = m_i / (Y_i x yield factor) x (1 + margin)`
- **Deck footprint:** `F_i = A_i / (tiers_i x rack fraction)`
- **Lighting power:** `P_i = A_i DLI_i / (eta_LED x 86,400 s)  [DLI in umol/m2/d]`
- **Total biomass:** `B_i = m_i / HI_i ; inedible = B_i - m_i`
- **Photosynthetic O2:** `O2 = B x 0.42 (C fraction) x 32/12 x PQ (PQ ~ 1.0)`

## Assumptions

- Yields are design values at or below NASA Biomass Production Chamber and USU results under the stated light, with elevated CO2 (1,000-1,200 ppm) and optimal nutrition.
- All lighting is electric; no sunlight is available in interstellar space.
- Canola contributes its oil (42 % of seed); its protein meal feeds insects and fish.

## Results

| Symbol | Quantity | Value | Unit |
|---|---|---|---|
| `A_grow` | Total lit growing area (incl. margin) | 76,184 | m2 |
| `A_grow_pc` | Growing area per person | 76.184 | m2/person |
| `F_crops` | Deck footprint for crops | 69,106 | m2 |
| `F_secondary` | Deck area for mushrooms, insects and fish | 7,435 | m2 |
| `P_light` | Lighting electrical power | 9,786,919 | W |
| `P_light_pc` | Lighting power per person | 9,787 | W/person |
| `E_light_yr` | Lighting energy per year | 85.792 | GWh/yr |
| `edible` | Edible dry biomass produced | 587.7 | kg/d |
| `biomass` | Total crop dry biomass | 1,287 | kg/d |
| `residue` | Inedible residue (to mushrooms, insects, bioreactors) | 699.1 | kg/d |
| `transp` | Crop transpiration (recovered as condensate) | 329.3 | t/d |
| `N_demand` | Nitrogen uptake by crops | 39.214 | kg N/d |
| `prot_supply` | Protein supplied | 90.461 | kg/d |
| `prot_share` | Protein share of energy | 17.379 | % |
| `fat_share` | Fat share of energy | 18.936 | % |
| `O2_plants` | Gross photosynthetic O2 production | 1,441 | kg/d |
| `CO2_plants` | Gross CO2 fixation | 1,982 | kg/d |

### Table: crops

| Crop | Diet energy % | Edible dry kg/d | Yield g/m2/d | Growing area m2 | Tiers | Deck footprint m2 | DLI mol/m2/d | PPFD umol/m2/s | Photoperiod h | Cycle d | Lighting kW | Transpiration t/d |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wheat (dwarf, e.g. USU-Apogee) | 22.0 | 133.9 | 20 | 8,706 | 2 | 7,021 | 50 | 694 | 20 | 75 | 1,679 | 43.5 |
| Rice (paddy, dwarf) | 12.0 | 73.1 | 12 | 7,914 | 2 | 6,382 | 40 | 926 | 12 | 90 | 1,221 | 39.6 |
| Potato | 14.0 | 90 | 22 | 5,316 | 2 | 4,287 | 28 | 486 | 16 | 105 | 574 | 21.3 |
| Sweet potato | 6.0 | 38.6 | 18 | 2,785 | 2 | 2,246 | 30 | 521 | 16 | 120 | 322 | 11.1 |
| Soybean | 8.0 | 41.1 | 6 | 8,911 | 2 | 7,186 | 35 | 810 | 12 | 90 | 1,203 | 40.1 |
| Peanut | 6.0 | 23.5 | 5.5 | 5,561 | 2 | 4,484 | 35 | 810 | 12 | 110 | 751 | 25 |
| Pulses (bean, lentil, chickpea) | 6.0 | 39.7 | 6 | 8,593 | 2 | 6,929 | 30 | 595 | 14 | 85 | 995 | 34.4 |
| Canola (oil) | 6.0 | 37.4 | 5 | 9,727 | 2 | 7,845 | 35 | 540 | 18 | 90 | 1,313 | 38.9 |
| Leafy greens | 1.5 | 13.9 | 7 | 2,578 | 4 | 1,039 | 17 | 295 | 16 | 30 | 169 | 7.7 |
| Fruiting vegetables (tomato, pepper) | 3.0 | 23.1 | 10 | 3,007 | 1 | 4,851 | 30 | 521 | 16 | 120 | 348 | 15 |
| Root and bulb vegetables | 3.0 | 19.8 | 8 | 3,222 | 3 | 1,732 | 22 | 382 | 16 | 75 | 273 | 11.3 |
| Fruit (strawberry, dwarf citrus, banana) | 6.0 | 42.1 | 6 | 9,113 | 1 | 14,699 | 25 | 496 | 14 | 365 | 879 | 41 |
| Spirulina (photobioreactor) | 1.5 | 11.6 | 20 | 752 | 3 | 404 | 20 | 231 | 24 | 1 | 58 | 0.4 |

### Table: secondary

_Secondary producers convert inedible crop residue and oilseed meal into protein._

| Producer | Diet energy % | Edible dry kg/d | Feed / substrate dry kg/d | Deck area m2 |
|---|---|---|---|---|
| Oyster mushrooms (on straw) | 1.0 | 7.71 | 102.8 | 643 |
| Insects (cricket / mealworm) | 1.5 | 6.94 | 17.35 | 6,246 |
| Tilapia (aquaponics) | 2.5 | 12.57 | 53.88 | 546 |

## Engineering interpretation

- Feeding 1000 people needs 76,184 m2 of lit growing area (76 m2 per person incl. a 30 % margin), stacked into 69,106 m2 of deck.
- Lighting dominates the ship's electricity: 9.8 MW (9.8 kW per person) at 3.0 umol/J. Every 10 % gain in LED efficacy saves ~0.9 MW.
- The diet supplies 17 % of energy as protein and 19 % as fat; protein target met (90 kg/d vs 78 kg/d).
- Crops are also the primary air-revitalisation system: gross photosynthesis exceeds human O2 demand because residue oxidation consumes part of it back (see ECL-01).

## Uncertainty and open questions

- Yields over decades in closed systems are unproven (Biosphere 2 under-produced, mainly from low light and pests). A 30 % yield shortfall (yield factor 0.7) raises area and lighting by 43 %, covered partly by the area margin and partly by stored food while yields recover.
- Vitamin B12 is not produced by plants; supplied by fish, insects, and bacterial fermentation (Propionibacterium) in the food plant.

## References

- Wheeler R.M. 2003, Adv. Space Res. 31(1), 'Carbon balance in bioregenerative life support systems'
- Wheeler R.M. et al. 2003, 'Crop productivities and radiation use efficiencies for bioregenerative life support', Adv. Space Res. 41
- Bugbee B., Salisbury F. 1988, Plant Physiol. 88, 869 (wheat at 1,500 umol/m2/s, 60 g/m2/d)
- Kozai T. (ed.) 2016, 'Plant Factory', Academic Press
- DesignLights Consortium Horticultural QPL (LED efficacy)

---
_Generated by `calc/run_all.py` from the GENESIS-1000 parameter set. Edit `calc/g1k/params.py` and rerun; do not edit this file by hand._
