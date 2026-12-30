"""
Can an investor pay everything due in a crisis? Capital calls and spending are paid
from distributions first, and then by selling assets.
"""

import pandas as pd


def investor_path(holdings, returns, program, spending):
    """
    Value of each asset, cash needed and any unpaid amount, for each year.

    holdings: starting value of each asset, in the order in which they are sold,
        for example {"Cash": 10, "Bonds": 30, "Stocks": 100}
    returns: yearly return of each asset as a decimal, one row per year
    program: private equity cash flows for the same years, from program_cash_flows
    spending: money the investor spends each year

    Private equity is never sold. Money left over is added to the first asset.
    """
    assets = dict(holdings)
    rows = {}
    for year in returns.index:
        # 1. Markets move
        for name in assets:
            assets[name] *= 1 + returns.loc[year, name]

        # 2. What has to be paid, after distributions
        needed = spending - program.loc[year, "Net cash"]

        # 3. Money left over is kept in the first asset
        if needed < 0:
            assets[next(iter(assets))] -= needed
        unpaid = max(needed, 0)

        # 4. Sell assets in order until everything is paid
        for name in assets:
            sold = min(assets[name], unpaid)
            assets[name] -= sold
            unpaid -= sold

        nav = program.loc[year, "NAV"]
        total = sum(assets.values()) + nav
        rows[year] = {
            **assets,
            "Private equity": nav,
            "Private equity share": nav / total,
            "Cash needed": needed,
            "Unpaid": unpaid,
        }
    return pd.DataFrame(rows).T


def max_private_equity_share(safe_share, spending_rate, program, crisis_years):
    """
    Largest share of private equity at which no stocks are sold in a crisis.

    safe_share: share of cash and Treasuries in the portfolio that can be sold
    spending_rate: yearly spending as a share of all assets before the crisis
    program: private equity cash flows including the crisis, from program_cash_flows
    crisis_years: the calendar years of the crisis, in order

    Assumes that cash and Treasuries keep their value during the crisis.
    """
    # What the funds take from the investor, for each dollar of private equity
    value_before = program.loc[crisis_years[0] - 1, "NAV"]
    drain = -program.loc[crisis_years, "Net cash"].cumsum() / value_before

    # Safe assets must cover spending and the funds up to the end of each year
    spending = pd.Series(range(1, len(crisis_years) + 1), index=crisis_years) * spending_rate
    share = (safe_share - spending) / (safe_share + drain)
    return min(max(share.min(), 0), 1)
