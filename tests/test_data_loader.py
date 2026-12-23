"""
Tests for src/data_loader.py.

They use small made-up tables, so nothing is downloaded and the answers
never change. They check our handling of the data, not Yahoo's prices.
Run all tests from the project folder: python -m pytest
"""
import numpy as np
import pandas as pd
import pytest

from src import data_loader
from src.data_loader import drop_partial_month, find_internal_gaps, load_monthly_returns


@pytest.fixture
def returns():
    """Three months of returns: October, November and December 2026."""
    dates = pd.date_range("2026-10-31", periods=3, freq="ME")
    return pd.DataFrame({"A": [0.01, 0.02, 0.03]}, index=dates)


def test_unfinished_month_is_dropped(returns):
    # What: on 20 December, the December row is removed.
    # Why:  it is labelled 31 December but covers only 20 days, so it would
    #       be mixed in with full months.
    kept = drop_partial_month(returns, today="2026-12-20")

    assert kept.index[-1] == pd.Timestamp("2026-11-30")


def test_finished_month_is_kept(returns):
    # What: on 3 January, December is complete, so all three months stay.
    # Why:  the opposite mistake, throwing away good data, matters too.
    assert len(drop_partial_month(returns, today="2027-01-03")) == 3


def test_gaps_are_counted_only_after_an_asset_starts():
    # What: a blank before a fund existed is fine. A blank in the middle of
    #       its history is a gap.
    # Why:  otherwise every newer fund would look broken, and a real problem
    #       would be lost among false alarms.
    #
    # Example:
    #   NEW      -     -    1%   2%    started late: no gap
    #   BROKEN   1%    -    2%   3%    missing in the middle: one gap
    data = pd.DataFrame({
        "NEW": [np.nan, np.nan, 0.01, 0.02],
        "BROKEN": [0.01, np.nan, 0.02, 0.03],
    })

    assert find_internal_gaps(data).to_dict() == {"BROKEN": 1}


def test_prices_become_month_end_returns_and_are_never_filled(monkeypatch):
    # What: (1) returns use the last price of each month.
    #       (2) a missing price stays missing.
    # Why:  filling a gap creates a fake 0% month, which makes an asset look
    #       calmer than it was.
    #
    # Example A: 15 Jan $90, 31 Jan $100, 28 Feb $110, 31 Mar $121
    #   February = 110 / 100 - 1 = 10%, March = 121 / 110 - 1 = 10%
    #   (the $90 in mid-January is ignored)
    #
    # Example B: January $50, February missing, March $60
    #   filled in (wrong):  February 0%, March 20%
    #   ours:               February blank, March blank
    prices = pd.DataFrame(
        {"A": [90.0, 100.0, 110.0, 121.0], "B": [50.0, 50.0, np.nan, 60.0]},
        index=pd.to_datetime(["2020-01-15", "2020-01-31", "2020-02-28", "2020-03-31"]),
    )
    # Replace the Yahoo download with the made-up prices above.
    monkeypatch.setattr(
        data_loader.yf, "download", lambda *args, **kwargs: pd.concat({"Close": prices}, axis=1)
    )
    result = load_monthly_returns(["A", "B"])

    assert result["A"].tolist() == pytest.approx([0.10, 0.10])
    assert result["B"].isna().all()
