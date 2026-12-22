# Teesside green hydrogen | IEO 2026 case study

**International Economics Olympiad · Shenzhen, 2026 · 24-hour timed final**

[![V3 contract tests](https://github.com/TWS07-gif/green-hydrogen-monte-carlo/actions/workflows/v3-tests.yml/badge.svg?branch=main)](https://github.com/TWS07-gif/green-hydrogen-monte-carlo/actions/workflows/v3-tests.yml)

I built the original Monte Carlo model during the IEO's timed 24-hour case-study final in Shenzhen. My proposal focused on developing and evaluating a green-hydrogen investment in Teesside, balancing industrial decarbonisation, investor viability and public-sector expenditure.

After the competition, I returned to the model to understand where my assumptions were too optimistic and what needed to be improved. I subsequently presented the proposal to the Conservative Party's shadow energy lead. The presentation was a policy proposal, not an endorsement or a decision to fund the project.

**Status:** educational scenario research. Neither version is an investment valuation, a signed contract or a forecast of actual government obligations.

[Run the notebook in Colab](https://colab.research.google.com/github/TWS07-gif/green-hydrogen-monte-carlo/blob/main/hydrogen_monte_carlo.ipynb) · [Python model](hydrogen_monte_carlo.py) · [Assumptions and limitations](MODEL_NOTES.md)

## Model versions

| Version | Purpose |
| --- | --- |
| [V1 — competition Monte Carlo](https://github.com/TWS07-gif/green-hydrogen-monte-carlo/blob/18ab6dd87565cc9d13befbc6dd9375e679d2bbd0/hydrogen_monte_carlo.py) | Original fixed-volume, simplified policy scenario. |
| [V2 — revised Bayesian MCMC](hydrogen_monte_carlo.py) | Improved assumptions and uncertainty modelling; policy mechanism still illustrative. |
| [V3 — contract-based correction](v3/README.md) | **Newest research:** implements the actual HAR1 core Difference Amount using sold hydrogen HHV, checks published contract inputs, and provides 23 tests and paired scenario comparison. |

V3 changes the central illustrative discounted amount from **£4.37bn to £53.32bn** after correcting energy units and support rates. This is a difference between scenarios, **not a forecast of taxpayer cost**. Version 3 remains a partial contract model and lacks actual project billing data. Earlier scripts and results are unchanged.

## From a 24-hour case to a more rigorous model

| Decision | Earlier model | Later revision |
| --- | --- | --- |
| Uncertainty | 10,000 Monte Carlo draws from triangular distributions | Four Metropolis–Hastings chains, 100,000 retained draws; diagnostics to check sampling |
| Capital cost | £2.8bn fleet assumption (about £295/kW) | £14.25bn scenario (assumed £1,500/kW installed) |
| Utilisation | Fixed annual volume assumption | Capacity-factor range of 45–60%, with a 50% central case |
| Market shocks | Limited treatment of the market-price downside | Explicit bounded two-regime stress and illustrative clawback |
| Carbon value | Simplified displacement baseline | Restrict the calculation to assumed industrial displacement rather than all production |

[Earlier committed model](https://github.com/TWS07-gif/green-hydrogen-monte-carlo/blob/18ab6dd87565cc9d13befbc6dd9375e679d2bbd0/hydrogen_monte_carlo.py) · [Revision and test record (PR #1)](https://github.com/TWS07-gif/green-hydrogen-monte-carlo/pull/1)

The later revision used AI-assisted coding; the original competition model and subsequent review address the same economic question. The historical code and pull request are retained so the evolution can be inspected.

## What the model does

It explores a hypothetical 9.5 GW electrolyser fleet and the sensitivity of a 15-year public-support cashflow to uncertain prices, discount rates, inflation and utilisation.

```mermaid
flowchart LR
 A[Assumed inputs] --> B[Bayesian sampling]
 B --> C[Simulated cashflows]
 C --> D[NPV distribution]
 D --> E[Diagnostics and sensitivity]
```

![Saved diagnostics from the illustrative scenario model; not a validated policy forecast](mcmc_diagnostics.png)

## What I learned

The most important lesson wasn't how to make the simulation more complex. It was understanding **which assumptions control the answer**, and that precision in the code cannot compensate for a flawed economic model.

- A capital-cost assumption can dominate the investment case.
- The tail of the market-price distribution changes the outcome materially.
- A single market benchmark only informs one parameter; the remaining parameters are prior-driven.
- Convergence diagnostics show that a sampler is consistent, not that the real-world cashflows are predicted correctly.

## What was still unresolved in V2

The current code still uses a simplified subsidy formula and electricity-input volumes. It does **not** implement the full UK Low Carbon Hydrogen Agreement. The actual scheme uses qualifying hydrogen quantities and a strike/reference-price difference.

A further version should model the contractual support calculation explicitly, separate electricity input from hydrogen energy sold, and validate the inputs against real project-level cost and offtake data. Keep that version separate from the original case-study record and report the results side by side, even if the policy conclusion changes.

[Detailed scenario inputs and sources](MODEL_NOTES.md) · [Official UK hydrogen business model](https://www.gov.uk/government/publications/hydrogen-production-business-model)

## Reproduce the current scenario

```bash
python -m pip install numpy matplotlib
python hydrogen_monte_carlo.py
```

The script uses a fixed seed, prints conditional simulation results and regenerates the diagnostic figure. The notebook provides an interactive version. Results remain conditional on the assumptions.
