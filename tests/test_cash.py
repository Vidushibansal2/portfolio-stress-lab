"""
Tests for src/cash.py.

Each test compares the code with an answer we already know.
Run all tests from the project folder: python -m pytest
"""
import pandas as pd
import pytest

from src.cash import tbill_returns_from_yields


def test_return_uses_last_months_yield_not_this_months():
    # What: a month's T-bill return comes from the PREVIOUS month-end yield.
    # Why:  the rate is agreed on the day the money is lent. Using this month's
    #       yield would mean using information nobody had yet (look-ahead).
    #
    # Example:            yield    return
    #   October 2020      4.20%    none (no earlier yield)
    #   November 2020     4.40%    4.20 / 12 = 0.350%
    #   December 2020     4.30%    4.40 / 12 = 0.367%  (not 4.30 / 12 = 0.358%)
    dates = pd.date_range("2020-10-31", periods=3, freq="ME")
    returns = tbill_returns_from_yields(pd.Series([4.20, 4.40, 4.30], index=dates))

    assert pd.isna(returns.iloc[0])
    assert returns.iloc[1] == pytest.approx(0.0420 / 12)
    assert returns.iloc[2] == pytest.approx(0.0440 / 12)
