import pandas as pd
import pytest

from src.optimizer import max_cagr_portfolio
from src.stress import crisis_limits

CRISIS = {"crash": ("2008-01", "2008-02")}


def crisis_data():
    # Stocks lose 40% in the first month. Bonds stay flat.
    dates = pd.to_datetime(["2008-01-31", "2008-02-29"])
    return pd.DataFrame({"stocks": [-0.4, 0.0], "bonds": [0.0, 0.0]}, index=dates)


def test_limit_is_two_thirds_of_the_benchmark_loss():
    # All stocks lose 40%. Two-thirds is 26.7%, so $1 may fall to 73.3 cents.
    benchmark = pd.Series({"stocks": 1.0})
    returns, lowest_value = crisis_limits(crisis_data(), benchmark, CRISIS)["crash"]

    assert lowest_value == pytest.approx(1 - 0.4 * 2 / 3)


def test_optimizer_stops_at_the_crisis_limit():
    # Stocks grow faster, so without a limit the optimizer holds only stocks.
    mu = pd.Series({"stocks": 0.10, "bonds": 0.02})
    sigma = pd.DataFrame(0.0, index=mu.index, columns=mu.index)
    free = max_cagr_portfolio(mu, sigma, max_vol=1, max_weight=1)

    # With a 20% limit it can hold half: 50% x 40% = 20%.
    limits = {"crash": (crisis_data(), 0.8)}
    limited = max_cagr_portfolio(mu, sigma, max_vol=1, max_weight=1, crisis_limits=limits)

    assert free["stocks"] == pytest.approx(1.0, abs=1e-4)
    assert limited["stocks"] == pytest.approx(0.5, abs=1e-4)


def test_missing_month_is_an_error():
    returns = crisis_data()
    returns.iloc[1, 1] = None

    with pytest.raises(ValueError, match="incomplete"):
        crisis_limits(returns, pd.Series({"stocks": 1.0}), CRISIS)
