# Teesside green hydrogen | Bayesian scenario model

A Python and Jupyter Notebook experiment exploring the uncertainty of financing a hypothetical large-scale green hydrogen development in Teesside.

**Status:** educational scenario model, not an investment valuation or forecast of actual government obligations.

[Open notebook in Colab](https://colab.research.google.com/github/TWS07-gif/green-hydrogen-monte-carlo/blob/main/hydrogen_monte_carlo.ipynb) · [Python model](hydrogen_monte_carlo.py) · [Assumptions and limitations](MODEL_NOTES.md)

## What I explored

- A 9.5 GW hypothetical electrolyser fleet, with assumed installed capital cost of £14.25bn.
- How uncertain prices, discount rates, inflation and utilisation affect 15-year cashflow estimates.
- Four Metropolis–Hastings chains, 100,000 retained samples, with convergence checks and visualisations.
- The effect of a bounded market-price stress scenario on simulated clawback.

The implementation separates parameter sampling from the forward cashflow simulation.

```mermaid
flowchart LR
 A[Assumed inputs] --> B[Bayesian sampling]
 B --> C[Simulated cashflows]
 C --> D[NPV distribution]
 D --> E[Diagnostics and sensitivity]
```

The figure below is produced by the original illustrative model, **not** a forecast or verified contractual CfD result.

## What I learned

- A plausible-looking output is not evidence that the underlying financial assumptions are correct.
- Changing a market-price distribution's tail can materially change simulated cashflows.
- A single market benchmark updates only the parity parameter; the other parameters remain prior-driven.
- Convergence diagnostics check the sampler, not whether the model predicts the real world.

![Model diagnostic plots](mcmc_diagnostics.png)

## What's unresolved

The current code uses a simplified subsidy formula and electricity-input volumes. It does **not** implement the full UK Low Carbon Hydrogen Agreement or validate the economics from real projects. The actual scheme calculates support using strike/reference prices and qualifying hydrogen quantities. The next step would be to model the actual contract, correct energy units, and test assumptions against better data.

[Detailed scenario inputs and sources](MODEL_NOTES.md) · [Official UK hydrogen business model](https://www.gov.uk/government/publications/hydrogen-production-business-model)

## Run

```bash
python -m pip install numpy matplotlib
python hydrogen_monte_carlo.py
```

The seeded script prints the conditional results and writes the diagnostic plot; the notebook provides an interactive version. The published figure is a saved model output. The model has not been validated against real cashflows.
