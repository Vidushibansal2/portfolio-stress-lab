"""
Reverse stress test: the most plausible crisis in which an investor's cash and
Treasuries no longer cover spending and capital calls.

Plausibility is measured as in Breuer, Jandacka, Rheinberger and Summer (2009).
"""

import numpy as np
import pandas as pd

from src.private_equity import program_cash_flows


def crisis_distance(moves, covariance):
    """
    How unusual a set of moves is, in standard deviations (Mahalanobis distance).

    moves: the move of each asset as a decimal (-0.40 is a fall of 40%)
    covariance: covariance matrix of the same assets over a year

    Average returns are taken as zero.
    """
    moves = np.asarray(moves, dtype=float)
    return float(np.sqrt(moves @ np.linalg.solve(np.asarray(covariance), moves)))


def scale_crisis(crisis, share, growth):
    """
    A weaker or stronger version of a private equity crisis.

    crisis: the full crisis, as in fund_cash_flows
    share: strength of the new crisis (0 is a normal year, 1 is the full crisis)
    growth: growth of the funds in a normal year
    """
    normal = {"growth": growth, "payouts": 1.0, "calls": 1.0}
    scaled = {
        year: {name: normal[name] + share * (full[name] - normal[name]) for name in normal}
        for year, full in crisis.items()
    }
    for change in scaled.values():
        change["payouts"] = max(change["payouts"], 0.0)
    return scaled


def breaking_crises(
    investor, commitments, fund, crisis, full_fall, covariance, stock_falls
):
    """
    For each fall in stocks, the crisis that just uses up all safe assets.

    investor: "safe_assets", "spending" (a year) and "private_equity" (NAV)
    commitments: relative size of the commitment made in each calendar year
    fund: the inputs of fund_cash_flows
    crisis: private equity in the full crisis, by calendar year
    full_fall: fall in stocks in the full crisis (0.40 is a fall of 40%)
    covariance: yearly covariance matrix of stocks and Treasuries, in that order
    stock_falls: the falls in stocks to try

    The row with the smallest distance is the most plausible crisis.
    """
    covariance = np.asarray(covariance)
    years = sorted(crisis)
    spending = investor["spending"] * np.arange(1, len(years) + 1)

    rows = []
    for fall in stock_falls:
        # 1. Private equity reacts in proportion to the fall in stocks
        weaker = scale_crisis(crisis, fall / full_fall, fund["growth"])
        program = program_cash_flows(commitments, fund, weaker)
        size = investor["private_equity"] / program.loc[years[0] - 1, "NAV"]

        # 2. What has to be paid by the end of each crisis year
        funds = -program.loc[years, "Net cash"].cumsum().to_numpy() * size
        needed = max(spending + funds)

        # 3. The move in Treasuries that leaves exactly this amount
        limit = needed / investor["safe_assets"] - 1

        # 4. If Treasuries are expected to fall further than that, use that move
        expected = -fall * covariance[0, 1] / covariance[0, 0]
        treasuries = min(limit, expected)

        rows.append({
            "Stocks": -fall,
            "Treasuries": treasuries,
            "Cash needed": needed,
            "Distance": crisis_distance([-fall, treasuries], covariance),
        })
    return pd.DataFrame(rows)


def most_plausible_crisis(crises):
    """The least unusual of the crises found by breaking_crises."""
    return crises.loc[crises["Distance"].idxmin()]
