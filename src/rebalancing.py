"""
Portfolio returns when the weights are reset monthly, quarterly or yearly.
"""

import pandas as pd

# How many months pass between two resets
SCHEDULES = {"Monthly": 1, "Quarterly": 3, "Yearly": 12}


def rebalanced_returns(returns, weights, months_between):
    """
    Monthly returns of a portfolio that is reset to its weights on a schedule.

    returns: monthly returns, one column per asset, with month-end dates
    weights: portfolio weights at the start, indexed by asset, adding up to 1
    months_between: 1 resets after every month, 3 after March, June,
        September and December, and 12 after December

    Between two resets the weights drift: an asset that rises becomes a
    larger share of the portfolio. Trading costs and taxes are not included.
    """
    held = weights[weights != 0]
    if abs(held.sum() - 1) > 1e-6:
        raise ValueError("The weights must add up to 1.")

    window = returns[held.index]
    # A missing month would change the drift, so stop instead.
    expected = pd.period_range(window.index[0], window.index[-1], freq="M")
    if len(window) != len(expected) or window.isna().any().any():
        raise ValueError("Returns are incomplete.")

    current = held
    results = {}
    for date, month in window.iterrows():
        results[date] = current @ month
        if date.month % months_between == 0:
            current = held
        else:
            # Each asset grows by its own return, the total by the portfolio's.
            current = current * (1 + month) / (1 + results[date])

    return pd.Series(results, name="portfolio return")
