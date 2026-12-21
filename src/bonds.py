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


def bond_returns_from_yields(yields_pct, maturity_years=10):
    """
    Monthly total returns of a constant-maturity bond from monthly yields.

    yields_pct: month-end yields in percent (FRED format, 4.25 = 4.25%).
    Returns a Series of monthly returns as decimals (0.01 = 1%).
    The first month is NaN because it has no previous yield.
    """
    y = yields_pct / 100.0             # convert percent to decimal
    y_prev = y.shift(1)                # last month's yield

    # Bought last month at par, so the coupon equals last month's yield.
    # One month later, maturity is one month shorter; reprice at today's yield.
    price_now = bond_price(
        coupon_rate=y_prev,
        yield_rate=y,
        maturity_years=maturity_years - 1 / 12,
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