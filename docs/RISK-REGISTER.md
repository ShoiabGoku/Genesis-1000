# GENESIS-1000 risk register

GENESIS-1000 · generated from `data/design.json` (2026-12-14 19:59) by `calc/write_docs.py`. All values in SI units unless stated; Mt = 10⁹ kg, kt = 10⁶ kg.

Likelihood (L) and consequence (C) on 1-5 scales; score = L × C. Sorted by score.

| ID | Risk | System | L | C | Score | Mitigation |
|---|---|---|---|---|---|---|
| R01 | Fusion propulsion never reaches the required gain, rep-rate and lifetime | Propulsion | 5 | 5 | 25 | Propulsion-agnostic aft interface; thermonuclear-pulse and D-D fallbacks; mission cannot start until demonstrated |
| R02 | 3He cannot be supplied at Mt scale | Propulsion | 5 | 4 | 20 | D-D fallback (S4) with longer trip and longer standoff; start outer-planet extraction decades ahead |
| R03 | Engine waste heat / neutron load exceeds design | Propulsion | 4 | 5 | 20 | Longer standoff, longer burns at lower power, higher-temperature radiators |
| R04 | Closed ecosystem collapses (pests, microbial imbalance, trace-gas build-up) | Agriculture | 3 | 5 | 15 | Sector biosecurity, 2-yr food reserve, physicochemical 100 % backup, 10-yr sealed rehearsal |
| R06 | Social or governance breakdown | Society | 3 | 5 | 15 | Constitution with checks and balances, education, mediation, psychological services, two separable rings |
| R05 | Crop yields below plan over generations | Agriculture | 3 | 4 | 12 | 30 % area margin + growth reserve bays; breeding programme; seed bank |
| R07 | Loss of knowledge and skills | Society | 3 | 4 | 12 | Apprenticeship, archives, 30 % time for maintenance/training |
| R10 | Microelectronics run out | Manufacturing | 3 | 4 | 12 | Chip stockpile x3, 1 um maker fab, conservative designs |
| R13 | Fire | Life support | 3 | 4 | 12 | 21 % O2 only, sector isolation, water-mist and N2 suppression |
| R09 | Population decline below viable level (epidemic) | Population | 2 | 5 | 10 | Quarantine sectors, medical centre, cryobank, vaccine/pharma production |
| R12 | Hull breach / sector depressurisation | Structure | 3 | 3 | 9 | 12 sectors per ring, refuges, suits, repair robots |
| R14 | Reactor failure | Energy | 3 | 3 | 9 | N+1 plus cold spare; emergency reactors; ring-flywheel energy; batteries |
| R11 | Large interstellar grain impact | Structure | 2 | 4 | 8 | Forward erosion shield, water fronts, compartmented shields, damage control |
| R16 | Bearing / rotary-interface failure | Structure | 2 | 4 | 8 | Magnetic + rolling backup, 2-of-3 rotary transformers, despin and repair procedure |
| R17 | Proxima b uninhabitable | Destination | 4 | 2 | 8 | Ship designed as a permanent habitat; reconnaissance before landing |
| R08 | Genetic diversity loss / recessive disease | Population | 2 | 3 | 6 | Ne ~ 500+, carrier screening, 10,000-donor cryobank |
| R15 | Long-term health effects of chronic GCR exposure (incl. in utero) | Radiation | 2 | 3 | 6 | 5 mSv/yr target; dosimetry; research |
| R19 | Thermal loop freezing after total power loss | Thermal | 1 | 4 | 4 | Shield water thermal mass: months before freezing |
| R20 | Water loss beyond plan | Water | 2 | 2 | 4 | Shield water reservoir covers centuries of make-up |
| R18 | Navigation / targeting error | Navigation | 1 | 3 | 3 | Approach imaging; 30-yr braking burn provides steering authority |
