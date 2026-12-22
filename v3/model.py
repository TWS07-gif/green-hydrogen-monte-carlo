"""HAR1 Difference Amount illustration, not a settlement engine.

Condition 9-10 of the December 2024 standard terms. Prices in GBP/MWh HHV
and quantities in invoiced MWh HHV. Caller classifies eligible volumes.
"""
from dataclasses import dataclass
from math import isfinite, fsum

HHV_KWH_PER_KG = 141.8 / 3.6  # DESNZ LCHS v4 data annex DA.93, pure hydrogen


def finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def nonnegative(value, name):
    value = finite(value, name)
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value


def fraction(value, name):
    value = nonnegative(value, name)
    if value > 1:
        raise ValueError(f"{name} must not exceed one")
    return value


@dataclass(frozen=True)
class Offtake:
    volume_mwh_hhv: float
    achieved_price_gbp_per_mwh_hhv: float
    qualifying: bool
    use: str = "fuel"


def hydrogen_output(electricity_mwh, kwh_per_kg):
    """Return pure hydrogen mass and output energy; electricity is input."""
    electricity_mwh = nonnegative(electricity_mwh, "electricity_mwh")
    kwh_per_kg = finite(kwh_per_kg, "kwh_per_kg")
    if kwh_per_kg <= 0:
        raise ValueError("kwh_per_kg must be greater than zero")
    kg = electricity_mwh * 1000 / kwh_per_kg
    return kg, kg * HHV_KWH_PER_KG / 1000


def floor_price(strike, gas, use="fuel"):
    """Conditions 9.10–9.13: fuel or 1.2x feedstock floor, capped at strike."""
    strike = nonnegative(strike, "strike")
    gas = finite(gas, "gas")
    if use not in ("fuel", "feedstock"):
        raise ValueError("use must be fuel or feedstock")
    return min(strike, max(gas, 0) * (1.2 if use == "feedstock" else 1))


def difference_amount(strike, gas, offtakes):
    """One billing period, Conditions 9.2, 9.3 and 10.1.

    Positive means the counterparty pays the producer, negative the reverse.
    Report both volume-weighted reference prices (None where no sales).
    The signed per-offtaker sum is algebraically equivalent to Condition 10.
    """
    strike = nonnegative(strike, "strike")
    gas = finite(gas, "gas")
    q, nq, qweighted, nqweighted, payments = [], [], [], [], []
    for sale in offtakes:
        volume = nonnegative(sale.volume_mwh_hhv, "volume_mwh_hhv")
        price = finite(sale.achieved_price_gbp_per_mwh_hhv, "achieved price")
        if not isinstance(sale.qualifying, bool):
            raise ValueError("qualifying must be Boolean")
        if sale.use not in ("fuel", "feedstock"):
            raise ValueError("use must be fuel or feedstock")
        if sale.qualifying:
            reference = max(price, floor_price(strike, gas, sale.use))
            q.append(volume)
            qweighted.append(reference * volume)
            payments.append((strike - reference) * volume)
        else:
            reference = max(price, strike)
            nq.append(volume)
            nqweighted.append(reference * volume)
            payments.append(min(0, strike - reference) * volume)
    qvol, nqvol = fsum(q), fsum(nq)
    return {
        "qualifying_mwh_hhv": qvol,
        "nonqualifying_mwh_hhv": nqvol,
        "qualifying_reference_gbp_per_mwh_hhv": fsum(qweighted) / qvol if qvol else None,
        "nonqualifying_reference_gbp_per_mwh_hhv": fsum(nqweighted) / nqvol if nqvol else None,
        "difference_amount_gbp": fsum(payments),
    }


def pv(payment_year_one, escalation=0.02, discount=0.0534, years=15):
    """Illustrative end-of-year discounting; constant annual escalator."""
    payment_year_one = finite(payment_year_one, "payment_year_one")
    escalation, discount = finite(escalation, "escalation"), finite(discount, "discount")
    if escalation <= -1 or discount <= -1 or not isinstance(years, int) or years < 1:
        raise ValueError("rates must exceed -100%; years must be a positive integer")
    return fsum(payment_year_one * (1 + escalation)**i / (1 + discount)**(i+1)
                for i in range(years))


def annual_scenario(*, capacity_mw_electric=9500, utilisation=0.5,
                    kwh_per_kg=50, sold_fraction=1, qualifying_fraction=0.75,
                    strike=241, achieved_price=52, gas=40, use="fuel"):
    """Same twelve synthetic months; no classification or cap mechanics."""
    capacity_mw_electric = nonnegative(capacity_mw_electric, "capacity_mw_electric")
    utilisation = fraction(utilisation, "utilisation")
    sold_fraction = fraction(sold_fraction, "sold_fraction")
    qualifying_fraction = fraction(qualifying_fraction, "qualifying_fraction")
    electricity = capacity_mw_electric * 8760 * utilisation
    kg, hhv = hydrogen_output(electricity, kwh_per_kg)
    sold = hhv * sold_fraction
    q = sold * qualifying_fraction
    nq = sold - q
    monthly = difference_amount(strike, gas, [
        Offtake(q / 12, achieved_price, True, use),
        Offtake(nq / 12, achieved_price, False, use),
    ])
    annual = monthly["difference_amount_gbp"] * 12
    return {
        "electricity_input_mwh": electricity, "hydrogen_produced_kg": kg,
        "hydrogen_output_mwh_hhv": hhv, "hydrogen_sold_mwh_hhv": sold,
        "qualifying_mwh_hhv": q, "nonqualifying_mwh_hhv": nq,
        "qualifying_reference_gbp_per_mwh_hhv": monthly["qualifying_reference_gbp_per_mwh_hhv"],
        "nonqualifying_reference_gbp_per_mwh_hhv": monthly["nonqualifying_reference_gbp_per_mwh_hhv"],
        "annual_difference_amount_gbp": annual,
        "pv_15_year_difference_amount_gbp": pv(annual),
    }


def compare_base():
    """Change one component at a time relative to v2 deterministic base."""
    base = annual_scenario()
    legacy_rate = 241 * .0534 / (1 + .0534)
    old = base["electricity_input_mwh"] * .75 * legacy_rate
    units_only = base["qualifying_mwh_hhv"] * legacy_rate
    new = base["annual_difference_amount_gbp"]
    return [
        ("v2 deterministic formula + electricity input", old, pv(old)),
        ("HHV output corrected; legacy rate retained for comparison", units_only, pv(units_only)),
        ("v3 HHV + LCHA Difference Amount", new, pv(new)),
    ]
