import numpy as np
import pandas as pd
import pytest

from src.stress import crisis_returns

CRISIS = {"test": ("2000-01", "2000-02")}
WEIGHTS = pd.Series({"stocks": 0.5, "gold": 0.5})


def make_returns(stocks, gold):
    """Monthly returns for two assets, starting in January 2000."""
    dates = pd.date_range("2000-01-31", periods=len(stocks), freq="ME")
    return pd.DataFrame({"stocks": stocks, "gold": gold}, index=dates)


def test_without_rebalancing_each_asset_is_compounded_first():
    # Stocks: 0.5 * 1.5 - 1 = -25%. Gold: +10%. Portfolio: -7.5%.
    returns = make_returns([-0.50, 0.50], [0.10, 0.0])
    result = crisis_returns(returns, WEIGHTS, CRISIS, rebalance=False)
    assert result["test"] == pytest.approx(-0.075)


def test_with_rebalancing_the_portfolio_is_compounded():
    # Month 1: -20%. Month 2: +25%. Portfolio: 0.8 * 1.25 - 1 = 0%.
    returns = make_returns([-0.50, 0.50], [0.10, 0.0])
    assert crisis_returns(returns, WEIGHTS, CRISIS)["test"] == pytest.approx(0.0)


def test_months_outside_the_crisis_are_ignored():
    returns = make_returns([-0.50, 0.50, -0.90], [0.10, 0.0, -0.90])
    assert crisis_returns(returns, WEIGHTS, CRISIS)["test"] == pytest.approx(0.0)


def test_missing_return_raises():
    returns = make_returns([-0.50, np.nan], [0.10, 0.0])
    with pytest.raises(ValueError):
        crisis_returns(returns, WEIGHTS, CRISIS)


def test_crisis_before_data_starts_raises():
    returns = make_returns([-0.50, 0.50], [0.10, 0.0])
    with pytest.raises(ValueError):
        crisis_returns(returns, WEIGHTS, {"early": ("1999-12", "2000-02")})


def test_assets_with_zero_weight_can_have_gaps():
    returns = make_returns([-0.50, 0.50], [np.nan, np.nan])
    weights = pd.Series({"stocks": 1.0, "gold": 0.0})
    assert crisis_returns(returns, weights, CRISIS)["test"] == pytest.approx(-0.25)
