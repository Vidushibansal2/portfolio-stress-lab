"""
Portfolio returns during historical crises.
"""

import pandas as pd

# First and last month of each crisis. Since 1973, US stocks or 10-year
# Treasuries lost at least 20% after inflation within about two years.
CRISES = {
    "1973-74 oil shock": ("1973-01", "1974-09"),
    "1979-80 rate shock": ("1979-07", "1980-03"),
    "1980-82 recession": ("1980-12", "1982-07"),
    "1987 crash": ("1987-09", "1987-11"),
    "1989-90 Gulf War": ("1989-09", "1990-10"),
    "2000-02 technology bubble": ("2000-09", "2002-09"),
    "2008 financial crisis": ("2008-01", "2009-02"),
    "2020 pandemic": ("2020-01", "2020-03"),
    "2022 inflation": ("2022-01", "2022-09"),
}


def crisis_returns(returns, weights, crises=CRISES, rebalance=True):
    """
    Total return of a portfolio over each crisis. A loss is negative.

    returns: monthly returns, one column per asset
    weights: portfolio weights at the start of the crisis, indexed by asset
    rebalance: True returns to the starting weights every month. False lets
        the weights drift, which makes the result linear in the weights.
    """
    held = weights[weights != 0]
    results = {}

    for name, (start, end) in crises.items():
        window = returns.loc[start:end, held.index]

        # A missing month would understate the loss, so stop instead.
        expected = len(pd.period_range(start, end, freq="M"))
        if len(window) != expected or window.isna().any().any():
            raise ValueError(f"Returns are incomplete for: {name}")

        if rebalance:
            # The same weights every month mean monthly rebalancing.
            # The monthly portfolio returns are then compounded.
            results[name] = (1 + window @ held).prod() - 1
        else:
            # Compound each asset over the crisis, then weight and add up.
            results[name] = held @ ((1 + window).prod() - 1)

    return pd.Series(results, name="crisis return")


def crisis_limits(returns, benchmark, crises, share=2 / 3):
    """
    Loss limits for the optimizer: at most a share of the benchmark's loss.

    returns: monthly returns, one column per asset
    benchmark: weights of the comparison portfolio, such as 60/40
    Returns, for each crisis, the monthly returns and the lowest value
    that $1 may fall to.
    """
    losses = crisis_returns(returns, benchmark, crises)
    limits = {}

    for name, (start, end) in crises.items():
        window = returns.loc[start:end]

        # A blank would be treated as a month without a loss, so stop instead.
        if window.isna().any().any():
            raise ValueError(f"Returns are incomplete for: {name}")
        limits[name] = (window, 1 + share * losses[name])

    return limits
