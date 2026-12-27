"""
Tests for src/optimizer.py.

Small examples with answers we can work out by hand.
Run all tests from the project folder: python -m pytest
"""
import numpy as np
import pandas as pd
import pytest

from src.optimizer import (
    efficient_frontier,
    max_cagr_portfolio,
    portfolio_stats,
    resampled_weights,
    sample_estimates,
)


def assets(names, returns, volatilities, correlation):
    """Expected returns and covariance matrix for two assets."""
    mu = pd.Series(returns, index=names)
    corr = np.array([[1, correlation], [correlation, 1]])
    sigma = pd.DataFrame(corr * np.outer(volatilities, volatilities), names, names)
    return mu, sigma


# Stocks return 8% with 15% volatility, bonds 4% with 6%, correlation -0.2.
MU, SIGMA = assets(["Stocks", "Bonds"], [0.08, 0.04], [0.15, 0.06], -0.2)
SIXTY_FORTY = pd.Series({"Stocks": 0.6, "Bonds": 0.4})


def test_statistics_match_hand_calculation():
    # What: return, volatility, CAGR and Sharpe of 60/40.
    # Why:  every comparison between portfolios uses these numbers.
    #
    # Example:
    #   return      0.6 x 8% + 0.4 x 4%                        = 6.40%
    #   variance    0.6^2 x 0.15^2 + 0.4^2 x 0.06^2
    #               + 2 x 0.6 x 0.4 x (-0.2 x 0.15 x 0.06)     = 0.007812
    #   volatility  square root of 0.007812                    = 8.84%
    #   CAGR        6.40% - 0.7812% / 2                        = 6.01%
    #   Sharpe      (6.40% - 2%) / 8.84%                       = 0.498
    stats = portfolio_stats(SIXTY_FORTY, MU, SIGMA, rf=0.02)

    assert stats["Expected return"] == pytest.approx(0.064)
    assert stats["Volatility"] == pytest.approx(0.007812**0.5)
    assert stats["CAGR"] == pytest.approx(0.060094)
    assert stats["Sharpe"] == pytest.approx(0.044 / 0.007812**0.5)


def test_sixty_forty_risk_limit_gives_back_sixty_forty():
    # What: with 60/40's volatility as the limit, the best mix is 60/40.
    # Why:  stocks earn more, so the optimizer adds them until it reaches
    #       the limit, and that happens at exactly 60%.
    limit = portfolio_stats(SIXTY_FORTY, MU, SIGMA, rf=0)["Volatility"]
    weights = max_cagr_portfolio(MU, SIGMA, limit, max_weight=1.0)

    assert weights["Stocks"] == pytest.approx(0.6, abs=1e-4)
    assert weights["Bonds"] == pytest.approx(0.4, abs=1e-4)


def test_all_limits_hold():
    # What: weights sum to 100%, stay between 0% and 25%, and respect the
    #       volatility limit.
    # Why:  a portfolio that breaks a limit cannot be compared with the others.
    #
    # Example: six unrelated assets. The first has by far the highest return,
    # so without the 25% maximum it would receive much more.
    names = list("ABCDEF")
    mu = pd.Series([0.20, 0.08, 0.07, 0.06, 0.05, 0.01], index=names)
    sigma = pd.DataFrame(np.diag([0.20**2] * 6), names, names)
    weights = max_cagr_portfolio(mu, sigma, max_vol=0.095)

    assert weights.sum() == pytest.approx(1)
    assert weights.min() >= -1e-6
    assert weights.max() <= 0.25 + 1e-6
    assert weights["A"] == pytest.approx(0.25, abs=1e-4)
    assert portfolio_stats(weights, mu, sigma, rf=0)["Volatility"] <= 0.095 + 1e-6


def test_objective_is_cagr_not_expected_return():
    # What: when the risk limit is loose, the higher CAGR wins, not the
    #       higher expected return.
    # Why:  volatility slows compounding, so the average return can mislead.
    #
    # Example:   return   volatility   CAGR
    #   A         10%        20%       8.0%   <- should be chosen
    #   B         11%        35%       4.9%
    mu, sigma = assets(["A", "B"], [0.10, 0.11], [0.20, 0.35], 0.9)
    weights = max_cagr_portfolio(mu, sigma, max_vol=0.40, max_weight=1.0)

    assert weights["A"] == pytest.approx(1, abs=1e-4)


def test_impossible_risk_limit_raises_error():
    # What: a limit that no portfolio can meet gives an error.
    # Why:  returning a portfolio that breaks the limit would be misleading.
    #
    # Example: the least risky mix of stocks and bonds has about 5.1%
    # volatility, so a limit of 4% is impossible.
    with pytest.raises(ValueError, match="No portfolio meets these limits"):
        max_cagr_portfolio(MU, SIGMA, max_vol=0.04, max_weight=1.0)


def test_missing_months_raise_error():
    # What: returns with a gap are rejected.
    # Why:  assets with different histories would be estimated on different
    #       periods, so their numbers could not be compared.
    returns = pd.DataFrame({"Old": [0.01, 0.02, 0.03], "New": [np.nan, 0.02, 0.01]})

    with pytest.raises(ValueError, match="missing months"):
        sample_estimates(returns)


def test_monthly_estimates_are_annualized():
    # What: monthly averages and covariances are multiplied by 12.
    #
    # Example: returns of 1% and 3% average 2% a month, or 24% a year.
    # Their variance is 0.0002 a month, or 0.0024 a year.
    mu, sigma = sample_estimates(pd.DataFrame({"X": [0.01, 0.03]}))

    assert mu["X"] == pytest.approx(0.24)
    assert sigma.loc["X", "X"] == pytest.approx(0.0024)


def test_frontier_never_falls_as_risk_limit_rises():
    # What: a higher risk limit never gives a lower CAGR.
    # Why:  the limit is a maximum, not a target. Every portfolio allowed at
    #       a low limit is still allowed at a higher one.
    #
    # The 3% limit is impossible, so it is skipped: 5 points remain of 6.
    limits = [0.03, 0.06, 0.08, 0.10, 0.15, 0.30]
    frontier = efficient_frontier(MU, SIGMA, 0.02, limits, max_weight=1.0)

    assert len(frontier) == 5
    assert (frontier["CAGR"].diff().dropna() >= -1e-6).all()


def test_resampled_weights_stay_within_the_limits():
    # What: the average of the simulated portfolios is a valid portfolio.
    # Why:  every run is fully invested with no short selling and a maximum
    #       weight, so the average must be too.
    weights = resampled_weights(MU, SIGMA, 0.09, months=144, runs=20, max_weight=0.6)
    average = weights.mean()

    assert weights.shape == (20, 2)
    assert average.sum() == pytest.approx(1)
    assert average.min() >= -1e-6
    assert average.max() <= 0.6 + 1e-6


def test_resampling_is_repeatable():
    # What: the same seed gives the same weights.
    # Why:  results in the notebooks must not change between runs.
    first = resampled_weights(MU, SIGMA, 0.09, months=144, runs=5, max_weight=1, seed=1)
    second = resampled_weights(MU, SIGMA, 0.09, months=144, runs=5, max_weight=1, seed=1)

    pd.testing.assert_frame_equal(first, second)


def test_very_long_histories_give_normal_mvo():
    # What: with a very long simulated history, resampling changes nothing.
    # Why:  the estimates are then almost exact, so every run solves the
    #       original problem.
    normal = max_cagr_portfolio(MU, SIGMA, 0.09, max_weight=1)
    weights = resampled_weights(MU, SIGMA, 0.09, months=1_000_000, runs=5, max_weight=1)

    assert np.allclose(weights.mean(), normal, atol=0.02)


def test_identical_assets_get_similar_weights():
    # What: two assets with the same return and risk share the portfolio.
    # Why:  single runs favor whichever asset was lucky, and averaging should
    #       remove that luck.
    mu, sigma = assets(["A", "B"], [0.07, 0.07], [0.15, 0.15], 0.0)
    weights = resampled_weights(mu, sigma, 0.30, months=144, runs=500, max_weight=1)

    assert weights["A"].std() > 0.2
    assert abs(weights["A"].mean() - weights["B"].mean()) < 0.1
