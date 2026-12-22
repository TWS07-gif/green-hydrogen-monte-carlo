# Model assumptions and source notes

These are **historical scenario inputs**, not a validated representation of a signed hydrogen contract. The model is an educational experiment. Some inputs were estimates and do not have two independently verified sources.

## Scenario inputs

| Input | Value in code | Basis / limitation |
|---|---|---|
| Installed electrolyser capacity | 20 × 475 MW | Hypothetical fleet, not a committed development |
| Installed capital cost | £1,500/kW | Assumed scenario cost; [IEA Global Hydrogen Review 2024](https://www.iea.org/reports/global-hydrogen-review-2024/executive-summary) provides context, not validation of this assumption |
| Utilisation | 45%–60%, mode 50% | Scenario range |
| Electrical energy per kg hydrogen | 50 kWh/kg | Engineering assumption; [IEA Future of Hydrogen](https://www.iea.org/reports/the-future-of-hydrogen) |
| Strike price | £220–260/MWh, mode £241 | Historical HAR1 weighted-average benchmark, [official HAR1 results](https://www.gov.uk/government/publications/hydrogen-production-business-model-net-zero-hydrogen-fund-shortlisted-projects/hydrogen-production-business-model-net-zero-hydrogen-fund-har1-successful-projects); not a project award |
| Discount rate | 4.5%–6.5%, mode 5.34% | Scenario range; not an official public-sector discount rate |
| Inflation | 1.5%–3.5%, mode 2% | Scenario range |
| Grey-hydrogen price | £35–75/MWh; observation £52 ± £8 | Simplified benchmark; not a time series |
| Crisis process | 15% annual probability; median 3×, cap 6× on multiplier | Stress assumptions, not calibrated probability estimates |
| Support duration / volume fraction | 15 years / 75% | Scenario inputs, not guarantees under the LCHA |
| Carbon price | £49.41/tCO₂e | Historical [2026 civil penalty determination](https://www.gov.uk/government/publications/determinations-of-the-uk-ets-carbon-price/uk-ets-carbon-price-for-use-in-civil-penalties-2026), not a guaranteed market price or cashflow |

## Model mechanics and limitations

The script calculates the assumed gross support rate as strike × gilt / (1 + gilt), before subtracting simulated clawback. That is a simplified fictional policy formula. The actual [UK Hydrogen Production Business Model](https://www.gov.uk/government/publications/hydrogen-production-business-model) uses qualifying hydrogen sold and a strike/reference-price difference, with detailed contractual terms. Electricity input MWh must not be confused with saleable hydrogen energy MWh (HHV). Carbon displacement is a separate simplified value calculation, not verified revenue.

The likelihood contains a single grey-hydrogen parity benchmark; strike, discount and inflation are driven by triangular priors. Converged chains demonstrate sampling consistency, not economic or policy validity. The model uses 100,000 retained samples over four chains. Future work should correct the contractual mechanism and units, validate input data and sensitivity, and test against actual cost and offtake records.
