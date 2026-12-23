"""
Bond returns from yields.

FRED gives long histories of Treasury yields but not bond returns. This module
turns a monthly yield series into monthly total returns for a constant-maturity
bond: each month we hold a newly issued par bond, collect one month of income,
and reprice it at the next month's yield.

Total return = income (last month's yield / 12) + price change.
"""
import numpy as np
import pandas as pd


def bond_price(coupon_rate, yield_rate, maturity_years, freq=2):
    """
    Price of a bond per 1 unit of face value.

    coupon_rate and yield_rate are annual decimals (0.04 = 4%).
    freq = 2 means coupons are paid twice a year, as for US Treasuries.
    Works on numbers or whole arrays at once.
    """
    n = maturity_years * freq          # number of coupon periods left
    c = coupon_rate / freq             # coupon per period
    r = yield_rate / freq              # yield per period
    discount = (1 + r) ** (-n)         # present value of 1 paid at maturity
    # Coupons are an annuity; the principal is paid at the end.
    return c * (1 - discount) / r + discount


def yield_from_curve(yields_by_maturity, target_maturity):
    """
    Estimate the yield at a maturity the Fed does not publish.

    yields_by_maturity: DataFrame with one column per maturity in years,
        e.g. columns 5, 7 and 10. Rows are dates.
    Fits the one smooth curve that passes through every published point
    (Lagrange interpolation): two points give a straight line, three a parabola.
    """
    result = 0.0
    for m in yields_by_maturity.columns:
        # Weight of this point: 1 at its own maturity, 0 at the others.
        weight = 1.0
        for other in yields_by_maturity.columns:
            if other != m:
                weight *= (target_maturity - other) / (m - other)
        result = result + weight * yields_by_maturity[m]
    return result


def bond_returns_from_yields(yields_pct, maturity_years=10,
                             short_yields_pct=None, short_maturity_years=7,
                             aged_yields_pct=None):
    """
    Monthly total returns of a constant-maturity bond from monthly yields.

    yields_pct: month-end yields in percent (4.25 = 4.25%).
    short_yields_pct: month-end yields of a shorter maturity (e.g. 7-year).
        If given, the aged bond is priced at a yield interpolated between the
        two maturities, which captures roll-down. If None, it is priced at the
        full-maturity yield, which ignores roll-down.
    aged_yields_pct: yields already estimated for the aged bond, e.g. from
        yield_from_curve. If given, these are used directly.
    Returns a Series of monthly returns as decimals (0.01 = 1%).
    The first month is NaN because it has no previous yield.
    """
    y = yields_pct / 100.0             # convert percent to decimal
    y_prev = y.shift(1)                # last month's yield = our coupon
    aged_maturity = maturity_years - 1 / 12   # one month has passed

    if aged_yields_pct is not None:
        y_now = aged_yields_pct / 100.0   # roll-down from the fitted curve
    elif short_yields_pct is None:
        y_now = y                      # old method: no roll-down
    else:
        y_short = short_yields_pct / 100.0
        # Yield change per year of maturity, on today's curve
        slope = (y - y_short) / (maturity_years - short_maturity_years)
        # Step back one month from the 10-year point along that line
        y_now = y - slope * (maturity_years - aged_maturity)

    # Bought last month at par; reprice at today's yield for the aged bond.
    price_now = bond_price(
        coupon_rate=y_prev,
        yield_rate=y_now,
        maturity_years=aged_maturity,
    )
    price_change = price_now - 1.0     # bought at a price of 1 (par)
    income = y_prev / 12               # one month of coupon income

    return (income + price_change).rename(f"bond_{maturity_years}y")

def bond_returns_duration_approx(yields_pct, maturity_years=10):
    """
    Same idea using the duration shortcut, for comparison only:
    return ≈ income - duration × change in yield.
    """
    y = yields_pct / 100.0
    y_prev = y.shift(1)
    freq = 2
    # Modified duration of a par bond, computed from last month's yield
    duration = (1 - (1 + y_prev / freq) ** (-maturity_years * freq)) / y_prev
    income = y_prev / 12
    return (income - duration * (y - y_prev)).rename(f"bond_{maturity_years}y_approx")