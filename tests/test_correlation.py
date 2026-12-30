import numpy as np
import pandas as pd
import pytest

from src.correlation import rolling_correlation


def monthly(values):
    return pd.Series(values, index=pd.date_range("2000-01-31", periods=len(values), freq="ME"))


def test_same_and_opposite_moves():
    a = monthly([0.01, -0.02, 0.03, 0.00, 0.02])
    assert rolling_correlation(a, 2 * a, months=3).values == pytest.approx([1, 1, 1])
    assert rolling_correlation(a, -a, months=3).values == pytest.approx([-1, -1, -1])


def test_each_value_uses_only_its_own_window():
    rng = np.random.default_rng(0)
    a, b = monthly(rng.normal(size=60)), monthly(rng.normal(size=60))
    result = rolling_correlation(a, b)

    # 60 months give 25 full windows of 36 months.
    assert len(result) == 25
    assert result.iloc[0] == pytest.approx(np.corrcoef(a[:36], b[:36])[0, 1])
    assert result.iloc[-1] == pytest.approx(np.corrcoef(a[-36:], b[-36:])[0, 1])


def test_a_missing_month_is_not_filled():
    a = monthly([0.01, -0.02, np.nan, 0.03, 0.01, -0.01])
    b = monthly([0.02, 0.01, 0.01, -0.02, 0.03, 0.01])
    # Only the last window (months 4 to 6) has no missing month.
    assert list(rolling_correlation(a, b, months=3).index) == [a.index[-1]]
