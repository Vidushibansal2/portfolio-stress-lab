"""
Tests for src/black_litterman.py.

The example is the one in He and Litterman (1999): seven stock markets, risk
aversion of 2.5 and tau of 0.05. The expected answers are their tables.
"""
import numpy as np
import pandas as pd
import pytest

from src.black_litterman import (
    black_litterman_portfolio,
    combine_views,
    implied_returns,
)

NAMES = ["Australia", "Canada", "France", "Germany", "Japan", "UK", "USA"]

# Table 1: correlations. Table 2: volatilities and market weights.
CORRELATION = np.array([
    [1.000, 0.488, 0.478, 0.515, 0.439, 0.512, 0.491],
    [0.488, 1.000, 0.664, 0.655, 0.310, 0.608, 0.779],
    [0.478, 0.664, 1.000, 0.861, 0.355, 0.783, 0.668],
    [0.515, 0.655, 0.861, 1.000, 0.354, 0.777, 0.653],
    [0.439, 0.310, 0.355, 0.354, 1.000, 0.405, 0.306],
    [0.512, 0.608, 0.783, 0.777, 0.405, 1.000, 0.652],
    [0.491, 0.779, 0.668, 0.653, 0.306, 0.652, 1.000],
])
VOLATILITY = np.array([0.160, 0.203, 0.248, 0.271, 0.210, 0.200, 0.187])
SIGMA = pd.DataFrame(CORRELATION * np.outer(VOLATILITY, VOLATILITY), NAMES, NAMES)
MARKET = pd.Series([0.016, 0.022, 0.052, 0.055, 0.116, 0.124, 0.615], NAMES)
PRIOR = implied_returns(MARKET, SIGMA, risk_aversion=2.5)

# View 1: Germany beats France and the UK, weighted by their market size.
GERMANY = pd.Series([0, 0, -0.052 / 0.176, 1, 0, -0.124 / 0.176, 0], NAMES)
# View 2: Canada beats the USA.
CANADA = pd.Series([0, 1, 0, 0, 0, 0, -1], NAMES)


def uncertainty(view, times=1):
    """The paper's choice: as uncertain as the equilibrium return of the view."""
    return np.sqrt(times * 0.05 * (view @ SIGMA @ view))


def optimal_weights(returns, sigma):
    """Weights in percent without limits, for risk aversion of 2.5."""
    return np.linalg.solve(2.5 * sigma.values, returns.values) * 100


def test_implied_returns_match_table_2():
    # What: expected returns worked out backwards from market weights.
    # Why:  every later step starts from these numbers.
    assert (PRIOR * 100).round(1).tolist() == [3.9, 6.9, 8.4, 9.0, 4.3, 6.8, 7.6]


def test_one_view_matches_table_4():
    # What: Germany beats the rest of Europe by 5%.
    # Why:  only the three countries in the view should change weight.
    returns, sigma = combine_views(PRIOR, SIGMA, pd.DataFrame([GERMANY]), [0.05], [uncertainty(GERMANY)])

    assert (returns * 100).tolist() == pytest.approx([4.3, 7.6, 9.3, 11.0, 4.5, 7.0, 8.1], abs=0.06)
    assert optimal_weights(returns, sigma) == pytest.approx(
        [1.5, 2.1, -4.0, 35.4, 11.0, -9.5, 58.6], abs=0.06)


def test_two_views_match_table_7():
    # What: a second view, and twice the error variance for the first.
    # Why:  checks several views at once, with different levels of uncertainty.
    returns, sigma = combine_views(
        PRIOR, SIGMA, pd.DataFrame([GERMANY, CANADA]), [0.05, 0.04], [uncertainty(GERMANY, 2), uncertainty(CANADA)])

    assert optimal_weights(returns, sigma) == pytest.approx(
        [1.5, 53.9, -0.5, 23.6, 11.0, -1.1, 6.8], abs=0.1)


def test_view_equal_to_the_market_changes_nothing():
    # What: a view that repeats what the market already expects.
    # Why:  it adds no information, however certain the investor is.
    returns, _ = combine_views(PRIOR, SIGMA, pd.DataFrame([GERMANY]), [GERMANY @ PRIOR], [0.0001])

    assert returns.tolist() == pytest.approx(PRIOR.tolist())


def test_portfolio_uses_forecasts_only_where_they_exist():
    tickers = ["SPY", "BIL", "SHY", "IEF", "TLT", "MBB", "TIP", "LQD", "UUP"]
    noise = np.random.default_rng(0).normal(0.003, 0.02, (120, len(tickers)))
    returns = pd.DataFrame(noise, columns=tickers)
    inputs = pd.DataFrame(
        {"market": 100 / len(tickers), "forecast_2019": 5.0, "cash_2019": 2.0}, index=tickers
    )
    inputs.loc["UUP", "forecast_2019"] = np.nan

    weights, table = black_litterman_portfolio(returns, inputs, 2019, "market", 0.10)
    assert weights.sum() == pytest.approx(1)
    assert weights.max() <= 0.25 + 1e-6

    # 5% less 2% cash, plus half the variance. The dollar has no view
    variance = returns["SPY"].var() * 12
    assert table.loc["SPY", "View"] == pytest.approx(3 + 50 * variance)
    assert np.isnan(table.loc["UUP", "View"])

    # Without views, the equilibrium returns are used unchanged
    _, table = black_litterman_portfolio(
        returns, inputs, 2019, "market", 0.10, use_views=False
    )
    assert table["Posterior return"].tolist() == pytest.approx(
        table["Equilibrium return"].tolist()
    )

    # Equilibrium returns are proportional to risk aversion
    _, doubled = black_litterman_portfolio(
        returns, inputs, 2019, "market", 0.10, use_views=False, risk_aversion=8.0
    )
    assert doubled["Equilibrium return"].tolist() == pytest.approx(
        (2 * table["Equilibrium return"]).tolist()
    )
