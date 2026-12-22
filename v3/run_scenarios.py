"""Regenerate deterministic output tables. Run from the v3 folder."""
import csv
from pathlib import Path
from model import annual_scenario, compare_base

HERE = Path(__file__).resolve().parent
SCENARIOS = {
    "central": {},
    "lower_utilisation": {"utilisation": .45},
    "higher_utilisation": {"utilisation": .60},
    "lower_qualifying_share": {"qualifying_fraction": .50},
    "higher_sold_price": {"achieved_price": 100},
    "gas_floor_binds": {"gas": 80},
    "feedstock_floor_binds": {"gas": 80, "use": "feedstock"},
    "producer_repayment": {"achieved_price": 280},
    "no_sales": {"sold_fraction": 0},
}


def write_table(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    def row(name, overrides):
        defaults = dict(capacity_mw_electric=9500, utilisation=.5, kwh_per_kg=50,
                        sold_fraction=1, qualifying_fraction=.75, strike=241,
                        achieved_price=52, gas=40, use="fuel")
        defaults.update(overrides)
        result = annual_scenario(**defaults)
        return {"scenario": name, **defaults, **{
            k: round(v, 4) if isinstance(v, float) else v for k, v in result.items()
        }}
    rows = [row(name, kwargs) for name, kwargs in SCENARIOS.items()]
    write_table("scenario_results.csv", rows)
    comparison = [
        {"stage": stage, "annual_gbp": round(annual, 2), "pv_15_year_gbp": round(npv, 2)}
        for stage, annual, npv in compare_base()
    ]
    write_table("comparison.csv", comparison)
    for item in comparison:
        print(f"{item['stage']}: year 1 £{item['annual_gbp']:,.0f}; "
              f"conditional PV £{item['pv_15_year_gbp']:,.0f}")


if __name__ == "__main__":
    main()
