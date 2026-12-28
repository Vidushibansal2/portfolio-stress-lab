"""
Black-Litterman expected returns (Black and Litterman, 1992).

The market portfolio gives a neutral set of expected returns, and the
investor's views move them. The formulas follow He and Litterman (1999).
All returns are annual and measured above the risk-free rate.
"""

import numpy as np
import pandas as pd


def implied_returns(market_weights, sigma, risk_aversion):
    """
    Returns at which investors are content to hold the market portfolio.

    He and Litterman (1999), equation 2: risk aversion x sigma x weights.
    """
    weights = market_weights[sigma.index]
    return risk_aversion * sigma @ weights


def combine_views(prior, sigma, views, view_returns, view_uncertainty, tau=0.05):
    """
    Combine the market's expected returns with the investor's views.

    prior:        implied returns of each asset
    views:        one row per view, one column per asset. 1 for the asset
                  expected to win and -1 for the one expected to lose
    view_returns: expected return of each view (0.02 = 2% a year)
    view_uncertainty: standard error of each view, the square root of omega
                  (0.01 = plus or minus 1%)
    tau:          uncertainty of the prior. 0.05 treats it as if it were
                  estimated from 20 years of data

    Returns the expected returns and the covariance matrix to optimize with.
    """
    P = views[sigma.index].values
    market_say = np.linalg.inv(tau * sigma.values)
    view_say = np.diag(1 / np.asarray(view_uncertainty, dtype=float) ** 2)

    # Average of the prior and the views. The more certain one counts more
    # (He and Litterman, 1999, equations 8 and 9).
    uncertainty = np.linalg.inv(market_say + P.T @ view_say @ P)
    returns = uncertainty @ (
        market_say @ prior[sigma.index].values + P.T @ view_say @ np.asarray(view_returns)
    )

    # Total risk: how much returns vary, plus the uncertainty of their average.
    return (
        pd.Series(returns, index=sigma.index),
        sigma + uncertainty,
    )
