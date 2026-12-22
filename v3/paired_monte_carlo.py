"""Paired illustrative Monte Carlo sensitivity: same assumptions, two mechanisms.

No empirical distribution or project cashflows are claimed.
"""
import csv
import random
from pathlib import Path
from statistics import mean
from model import annual_scenario, pv

HERE = Path(__file__).resolve().parent
SEED = 2026
N = 10_000


def quantile(values, p):
    ordered = sorted(values)
    k = (len(ordered) - 1) * p
    left = int(k)
    return ordered[left] + (k - left) * (ordered[min(left+1, len(ordered)-1)] - ordered[left])


def simulate(n=N, seed=SEED):
    rng = random.Random(seed)
    old_values, new_values, paired = [], [], []
    for _ in range(n):
        utilisation = rng.triangular(.45, .60, .50)
        strike = rng.triangular(220, 260, 241)
        gas = rng.triangular(25, 80, 40)  # scenario range, not measured
        asp = rng.triangular(35, 75, 52)
        discount = rng.triangular(.045, .065, .0534)
        escalation = rng.triangular(.015, .035, .02)
        result = annual_scenario(utilisation=utilisation, strike=strike,
                                 achieved_price=asp, gas=gas)
        legacy_annual = result["electricity_input_mwh"] * .75 * strike * discount / (1 + discount)
        old = pv(legacy_annual, escalation, discount)
        new = pv(result["annual_difference_amount_gbp"], escalation, discount)
        old_values.append(old)
        new_values.append(new)
        paired.append(new-old)
    return old_values, new_values, paired


def main():
    results = simulate()
    names = ["legacy rule", "contract Difference Amount", "paired change"]
    with (HERE / "paired_sensitivity.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["model", "draws", "seed", "mean_gbp", "p10_gbp", "p50_gbp", "p90_gbp"])
        for name, values in zip(names, results):
            row = [name, N, SEED, *[round(x, 2) for x in
                    (mean(values), quantile(values,.1), quantile(values,.5), quantile(values,.9))]]
            writer.writerow(row)
            print(row)


if __name__ == "__main__":
    main()
