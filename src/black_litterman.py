"""
Black-Litterman expected returns (Black and Litterman, 1992).

The market portfolio gives a neutral set of expected returns, and the
investor's views move them. The formulas follow He and Litterman (1999).
All returns are annual and measured above the risk-free rate.
"""

import numpy as np
import pandas as pd

from src.optimizer import max_cagr_portfolio, sample_estimates

RISK_AVERSION = 4.0  # decision D23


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


def black_litterman_portfolio(
    returns, inputs, year, market, max_vol, use_views=True, risk_aversion=RISK_AVERSION, tau=0.05
):
    """
    Portfolio weights and the inputs behind them, in percent.

    returns: monthly returns used to estimate risk
    inputs: market weights and forecasts (inputs/forecasts.csv)
    year: year of the forecasts
    market: column with the market weights
    max_vol: highest volatility allowed
    use_views: False gives the portfolio without views
    risk_aversion: return investors require for risk (lambda)
    tau: uncertainty of the equilibrium returns
    """
    _, sigma = sample_estimates(returns)
    variance = pd.Series(np.diag(sigma), index=sigma.index)

    market_weights = inputs[market][sigma.index] / inputs[market].sum()
    prior = implied_returns(market_weights, sigma, risk_aversion)

    # Compound forecasts become average annual returns, measured above cash
    above_cash = inputs[f"forecast_{year}"] - inputs[f"cash_{year}"]
    forecast = above_cash[sigma.index] / 100 + variance / 2

    # Uncertainty of the views (decision D24)
    omega = 0.3 * np.sqrt(variance)
    omega[["SPY", "SHY", "IEF", "TLT"]] = [0.048, 0.015, 0.031, 0.043]
    omega[["MBB", "TIP", "LQD"]] = omega["IEF"]

    # One view for each asset with a published forecast. T-bills are the starting point
    assets = forecast.dropna().index.drop("BIL")
    views = pd.DataFrame(np.eye(len(sigma)), sigma.index, sigma.index).loc[assets]

    expected, total_risk = prior, sigma * (1 + tau)
    if use_views:
        expected, total_risk = combine_views(
            prior, sigma, views, forecast[assets], omega[assets], tau
        )

    weights = max_cagr_portfolio(expected, total_risk, max_vol)
    table = pd.DataFrame({
        "Market weight": market_weights,
        "Equilibrium return": prior,
        "View": forecast,
        "Omega": omega,
        "Posterior return": expected,
        "Portfolio weight": weights,
    })
    return weights, table * 100
