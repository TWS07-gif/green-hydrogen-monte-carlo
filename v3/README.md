# Version 3 · UK hydrogen contract-based sensitivity

[Project history and earlier Monte Carlo/MCMC models](../README.md)

**Question:** What happens to the original Teesside fiscal-support estimate when we distinguish electricity bought by electrolysers from hydrogen sold, and replace a fictional subsidy rule with the HAR1 Difference Amount?

**Result:** under matched illustrative assumptions, the estimate changes dramatically. This is a transparent correction to the model's mechanism, not a prediction of actual subsidy, project viability or a government liability. Nothing in the original case study has been overwritten.

## 1. Reproduce the comparison

```bash
cd v3
python3 -m unittest -v
python3 run_scenarios.py
python3 paired_monte_carlo.py
```

Python 3.8+; standard library only. [Model](model.py) · [Tests](test_model.py) · [Comparative output](comparison.csv) · [Scenario outputs](scenario_results.csv) · [Real published contract inputs](har1_contract_comparators.csv).

| Central illustrative calculation | Year-one amount | 15-year discounted sum |
| --- | ---: | ---: |
| v2 legacy deterministic formula and electricity input | £381.26m | £4.37bn |
| Change only energy units to produced/sold hydrogen HHV | £300.35m | £3.45bn |
| Use actual HAR1 core Difference Amount with HHV | £4.65bn | £53.32bn |

All use the same nominal 2% annual escalation and 5.34% discount rate assumptions, end-of-year cashflow and 15 years. These reproduce a **deterministic** earlier formula at its central settings, not the earlier posterior mean. The corrected result illustrates how the fictional rate hid a far larger possible cost; it is not an estimate of the amount taxpayers will actually pay. No contract exists for the hypothetical 9.5 GW proposal.

## 2. Contract mechanism

The final HAR1 December 2024 [standard terms](https://assets.publishing.service.gov.uk/media/67ab35555d27cee6cccec461/LCHA-standard-terms-and-conditions-december-2024.pdf#page=140) (Conditions 9.2, 9.3, 9.10–9.13 and 10.1–10.2) and the [December 2025 official explanation](https://assets.publishing.service.gov.uk/media/693941eb7a605b2d61cd9014/lcha-key-terms-summary-explanatory-notes-har1-december-2025.pdf#page=13) anchor the calculation.

For each qualifying offtaker, the reference price is the greater of its achieved hydrogen sales price and its floor. The fuel-use floor is the lesser of the strike price and nonnegative gas reference price; feedstock use applies a 1.2 multiplier to that gas price. Volume-weighted reference prices are computed separately for qualifying and nonqualifying sales.

```text
qualifying DA    = (strike − weighted qualifying reference) × qualifying MWh HHV
nonqualifying DA = min(0, strike − weighted nonqualifying reference) × NQ MWh HHV
Difference Amount = qualifying DA + nonqualifying DA
```

Nonqualifying reference uses the greater of its sales price and strike. A positive difference is paid to the producer; a negative difference is repaid. Code evaluates the equivalent sum across individual offtakers without a divide-by-zero for empty categories.

**Scope:** only Conditions 9 and 10's core payment. The caller supplies classification, applicable strike/achieved/gas prices and qualifying volumes; the model does not determine eligibility or contract compliance. It does not implement annual/lifetime caps, price discovery incentive, sliding-scale volume support, RTFO interactions, adjustments, actual contractual indexation, capital-return/components, reconciliations, carbon-price protection or termination. Consequently Difference Amount is not total LCHA net settlement, and not the NPV of private investment.

## 3. Units and assumptions

Electricity inputs and hydrogen outputs are not interchangeable. DESNZ's [2026 Low Carbon Hydrogen Standard data annex DA.93](https://assets.publishing.service.gov.uk/media/69678bf7a2bb8d22cd7b0d94/uk-low-carbon-hydrogen-standard-v4-data-annex-january-2026.pdf#page=45) gives pure hydrogen HHV as 141.8 MJ/kg = 39.3889 kWh/kg. Under the earlier assumptions:

| Assumption | central case |
| --- | ---: |
| Electrical capacity × utilisation | 9.5 GW × 50% |
| Annual electricity input | 41.61 TWh |
| Electricity use | 50 kWh/kg H₂ (assumed) |
| Hydrogen produced | 832,200 tonnes |
| Hydrogen output at HHV | 32.779 TWh |
| Sold fraction | 100% (assumption; losses/storage ignored) |
| Qualifying share of sales | 75% (scenario assumption, **not** a statutory cap) |
| Qualifying sold output | 24.585 TWh HHV |
| Strike | £241/MWh HHV, HAR1 weighted-average benchmark [official historical results](https://www.gov.uk/government/publications/hydrogen-production-business-model-net-zero-hydrogen-fund-shortlisted-projects/hydrogen-production-business-model-net-zero-hydrogen-fund-har1-successful-projects), not a Teesside award |
| Achieved sale price / gas reference | £52 / £40 per MWh HHV, illustrative assumptions, no observed Teesside trade |
| Use | fuel for the central test; feedstock is a separate sensitivity |

For illustration, twelve equal hypothetical billing months are repeated; prices escalate uniformly, no monthly variation or project-specific indexation is assumed. The 75% is not the contractual sales cap. Capacity is electricity input, not installed HHV output capacity. No benefit from assumed carbon savings is netted from the fiscal cost. The result does not compare real public/consumer finances, model supply-chain capacity or demonstrate feasibility at this scale.

## 4. Reality check: actual contract fields

Published redacted HAR1 contracts establish that actual projects use project-specific prices in £/MWh **HHV**, installed output capacity in MW HHV, and a lifetime sales cap. Two examples in [source dataset](har1_contract_comparators.csv):

| HAR1 project | Initial MW HHV | Initial sales cap MWh HHV | Initial strike £/MWh HHV (2022 base year) |
| --- | ---: | ---: | ---: |
| Whitelee | 7.1 | 839,466 | 188.56 |
| Cromarty | 10.6 | 1,259,199 | 214.27 |

These are contract inputs extracted from Sections 5 and 7 (historical original/base-year values, **not** reported production or invoiced payment). They establish unit conventions and project variation; they cannot validate the simulated Teesside prices, qualification fraction, scale or realised cashflows. Both are tiny relative to this hypothetical fleet. Actual project-specific terms may differ. No live monthly ASP/volumes/payment data have been established; external validation remains open.

## 5. Paired uncertainty sensitivity

[Paired Monte Carlo code](paired_monte_carlo.py) · [Saved output](paired_sensitivity.csv). The model applies both mechanisms to the same 10,000 seeded scenario draws. Strike, utilised capacity, achieved sales price, discount rate and escalation use independent triangular scenario ranges carried from the earlier model; gas is an additional illustrative triangular range £25/£40/£80. Sale fraction and qualifying share are held fixed. These are not fitted probability distributions or a validated Bayesian posterior.

| Mechanism | Median illustrative PV | 10th–90th scenario percentiles |
| --- | ---: | ---: |
| Legacy formula | £4.62bn | £4.16–5.17bn |
| HAR1 core calculation | £53.88bn | £47.55–60.87bn |

This is a paired sensitivity to modelling assumptions, **not confidence intervals for actual fiscal expenditure**. The sampled ranges omit extreme price events; the deterministic stress table separately tests repayment.

## 6. Why it matters

This revision exposes the largest mistake in the competition model: a policy mechanism cannot be inferred by choosing a discount rate. Changing the energy unit alone lowers the estimate, but substituting the contract's actual price-difference rule raises it more than an order of magnitude. That is a finding about the **assumptions**, not an argument for or against UK hydrogen policy.

Run the [sensitivity table](scenario_results.csv) to see how gas floor, qualifying sales and achieved prices change the sign and amount, including a repayment and a zero-sales case. The model deliberately does not attach probabilities to these scenarios. The next significant step would require matched offtake and production evidence, full contract terms, realistic project-scale and actual billing data before any predictive or policy use.
