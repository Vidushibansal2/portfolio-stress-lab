"""
Mean-variance optimizer (Markowitz, 1952).

Finds the weights with the highest CAGR within a risk limit. Expected
returns and covariances are passed in, so other estimators (Ledoit-Wolf,
Black-Litterman) can be used without changing the optimizer.
"""

import cvxpy as cp
import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf


def sample_estimates(returns):
    """
    Annual expected returns and covariance matrix from monthly returns.

    Every asset needs a return in every month, so all estimates cover the
    same period.
    """
    if returns.isna().any().any():
        raise ValueError("Returns contain missing months. Use a common period.")

    mu = returns.mean() * 12
    sigma = returns.cov() * 12
    return mu, sigma


def shrunk_estimates(returns):
    """
    Same as sample_estimates, with correlations shrunk toward zero.

    The amount of shrinkage is estimated from the data (Ledoit and Wolf, 2004).
    Volatilities are not changed. Returns mu, sigma and the shrinkage (0 to 1).
    """
    mu, sigma = sample_estimates(returns)

    # With every asset scaled to a volatility of 1, only correlations are left.
    scaled = (returns - returns.mean()) / returns.std(ddof=0)
    model = LedoitWolf(assume_centered=True).fit(scaled.values)

    # Put each asset's own volatility back.
    volatility = np.sqrt(np.diag(sigma))
    shrunk = model.covariance_ * np.outer(volatility, volatility)
    return mu, pd.DataFrame(shrunk, index=mu.index, columns=mu.index), model.shrinkage_


def max_cagr_portfolio(mu, sigma, max_vol, max_weight=0.25, crisis_limits=None):
    """
    Weights with the highest CAGR, with volatility no higher than max_vol.

    mu, sigma:  annual expected returns and covariance matrix
    max_vol:    annual volatility limit (0.10 = 10%)
    max_weight: largest weight allowed in one asset
    crisis_limits: optional loss limits, from stress.crisis_limits

    Raises ValueError if no portfolio meets the limits.
    """
    w = cp.Variable(len(mu))

    # Portfolio variance: w' * sigma * w (Markowitz, 1952, p. 81)
    variance = cp.quad_form(w, cp.psd_wrap(sigma.values))

    # CAGR is approximately return minus half the variance (variance drain).
    cagr = mu.values @ w - variance / 2

    constraints = [
        cp.sum(w) == 1,             # fully invested
        w >= 0,                     # no short selling
        w <= max_weight,            # no single asset dominates
        variance <= max_vol**2,     # risk limit
    ]

    # Each crisis: the money left at the end must not fall below the limit.
    # Logs turn the monthly multiplication into a sum the solver can handle.
    for returns, lowest_value in (crisis_limits or {}).values():
        monthly_growth = 1 + returns[mu.index].values @ w
        constraints.append(cp.sum(cp.log(monthly_growth)) >= np.log(lowest_value))

    problem = cp.Problem(cp.Maximize(cagr), constraints)
    problem.solve(solver=cp.CLARABEL)

    if problem.status != cp.OPTIMAL:
        raise ValueError(f"No portfolio meets these limits ({problem.status}).")
    return pd.Series(w.value, index=mu.index, name="weight")


def portfolio_stats(weights, mu, sigma, rf):
    """
    Annual expected return, volatility, CAGR and Sharpe ratio of a portfolio.

    rf: annual risk-free rate as a decimal (0.02 = 2%)
    """
    expected_return = weights @ mu
    variance = weights @ sigma @ weights
    volatility = np.sqrt(variance)

    return pd.Series({
        "Expected return": expected_return,
        "Volatility": volatility,
        "CAGR": expected_return - variance / 2,
        "Sharpe": (expected_return - rf) / volatility,
    })


def efficient_frontier(mu, sigma, rf, max_vols, max_weight=0.25):
    """
    Statistics of the highest-CAGR portfolio at each volatility limit.

    max_vols: annual volatility limits to try (0.10 = 10%)
    Limits that are too low for any portfolio are skipped.
    """
    points = []
    for max_vol in max_vols:
        try:
            weights = max_cagr_portfolio(mu, sigma, max_vol, max_weight)
        except ValueError:
            continue
        points.append(portfolio_stats(weights, mu, sigma, rf))
    return pd.DataFrame(points)
