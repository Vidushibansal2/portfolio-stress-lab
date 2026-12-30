import numpy as np
import pandas as pd
import pytest

from src.rebalancing import SCHEDULES, rebalanced_returns
from src.stress import crisis_returns

HALF = pd.Series({"A": 0.5, "B": 0.5})


def monthly(start, a, b):
    dates = pd.date_range(start, periods=len(a), freq="ME")
    return pd.DataFrame({"A": a, "B": b}, index=dates, dtype=float)


def total(returns, months_between, weights=HALF):
    return (1 + rebalanced_returns(returns, weights, months_between)).prod() - 1


def random_returns(start, months):
    random = np.random.default_rng(0).normal(0.005, 0.05, (2, months))
    return monthly(start, *random)


def test_hand_calculation():
    # A doubles in December and in January. B stays flat.
    returns = monthly("2020-12-31", [1, 1], [0, 0])
    # Reset after December: $1 -> 1.50, half of it (0.75) doubles -> 2.25.
    assert total(returns, 12) == pytest.approx(1.25)
    # The same two months from January: no reset, so 0.5 x 4 + 0.5 = 2.50.
    assert total(returns.set_axis(pd.date_range("2021-01-31", periods=2, freq="ME")), 12) == pytest.approx(1.5)


def test_monthly_matches_the_existing_calculation():
    returns = random_returns("2020-01-31", 30)
    period = {"Period": ("2020-01", "2022-06")}
    assert total(returns, 1) == pytest.approx(crisis_returns(returns, HALF, period)["Period"])


def test_within_a_year_yearly_is_the_same_as_never():
    returns = random_returns("2020-01-31", 12)
    period = {"Period": ("2020-01", "2020-12")}
    never = crisis_returns(returns, HALF, period, rebalance=False)["Period"]
    assert total(returns, 12) == pytest.approx(never)


def test_quarterly_resets_only_after_a_quarter_ends():
    # Each quarter is held without trading, then the quarters are compounded.
    returns = random_returns("2020-02-29", 8)
    quarters = {"Q1": ("2020-02", "2020-03"), "Q2": ("2020-04", "2020-06"), "Q3": ("2020-07", "2020-09")}
    each = crisis_returns(returns, HALF, quarters, rebalance=False)
    assert total(returns, 3) == pytest.approx((1 + each).prod() - 1)


def test_one_asset_gives_the_same_result_on_every_schedule():
    returns = random_returns("2020-01-31", 30)
    only_a = pd.Series({"A": 1.0, "B": 0.0})
    for months_between in SCHEDULES.values():
        result = rebalanced_returns(returns, only_a, months_between)
        assert result.values == pytest.approx(returns["A"].values)


def test_bad_input_is_refused():
    returns = random_returns("2020-01-31", 6)
    with pytest.raises(ValueError):
        rebalanced_returns(returns, HALF / 2, 3)
    with pytest.raises(ValueError):
        rebalanced_returns(returns.drop(returns.index[2]), HALF, 3)
    returns.iloc[2, 0] = np.nan
    with pytest.raises(ValueError):
        rebalanced_returns(returns, HALF, 3)
