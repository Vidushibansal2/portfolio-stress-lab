"""
Opens the dashboard with made-up data, so no test uses the internet.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from src.universe import FULL_NAMES, UNIVERSE

APP = str(Path(__file__).parents[1] / "app.py")
READY_MADE = ["Equal weight", "60/40", "Optimized", "Ledoit-Wolf", "Resampled", "Crisis limit"]
PORTFOLIOS = [*READY_MADE, "Your own"]
LONG_HISTORY = ["SPY", "IWM", "VNQ", "BIL", "SHY", "IEF", "TLT", "LQD", "GLD", "DBC", "UUP"]


def made_up_returns(tickers, start, seed):
    dates = pd.date_range(start, "2026-10-31", freq="ME")
    random = np.random.default_rng(seed).normal(0.005, 0.03, (len(dates), len(tickers)))
    return pd.DataFrame(random, index=dates, columns=tickers)


@pytest.fixture
def fake_data(monkeypatch):
    """Replace the download and the data files with made-up numbers."""
    def load_cpi(path):
        # Starts before the returns and ends after them, like the real file.
        dates = pd.date_range("1913-01-31", "2026-11-30", freq="ME")
        return pd.Series(100 * 1.003 ** np.arange(len(dates)), index=dates)

    monkeypatch.setattr(
        "src.data_loader.load_monthly_returns",
        lambda tickers: made_up_returns(tickers, "2007-06-30", seed=1),
    )
    monkeypatch.setattr(
        "src.long_history.load_long_history",
        lambda folder: made_up_returns(LONG_HISTORY, "1969-01-31", seed=2),
    )
    monkeypatch.setattr("src.inflation.load_cpi", load_cpi)
    st.cache_data.clear()
    yield
    st.cache_data.clear()


def text_on(page):
    parts = [e.value for e in [*page.markdown, *page.warning, *page.info, *page.caption]]
    parts += [f"{m.label} {m.value} {m.delta}" for m in page.metric]
    return " ".join(parts + [t.value.to_string() for t in page.table])


@pytest.mark.parametrize("portfolio", PORTFOLIOS)
def test_every_portfolio_opens(fake_data, portfolio):
    page = AppTest.from_file(APP, default_timeout=30).run()
    page.selectbox[0].select(portfolio).run()

    assert not page.exception and not page.error
    assert page.selectbox[0].value == portfolio
    assert len(page.metric) == 3
    # Two comparison tables and one crisis table
    assert len(page.table) == 3
    assert "-0%" not in text_on(page)

    # Both comparison tables hold every portfolio, so the dates always match.
    for table in page.table[:2]:
        assert set(READY_MADE) <= set(table.value.index)

    # A portfolio that holds a fund with no older data shows only three crises,
    # and says so. These three may or may not hold one, depending on the numbers.
    crises = len(page.table[2].value)
    if portfolio not in ("Optimized", "Ledoit-Wolf", "Resampled"):
        assert crises == (3 if portfolio == "Equal weight" else 9)
    assert crises in (3, 9)
    assert ("Not shown" in text_on(page)) == (crises == 3)


@pytest.mark.parametrize("portfolio", [p for p in PORTFOLIOS if p != "Crisis limit"])
def test_page_opens_without_the_data_files(fake_data, monkeypatch, portfolio):
    def missing(folder):
        raise FileNotFoundError(folder)

    monkeypatch.setattr("src.long_history.load_long_history", missing)
    page = AppTest.from_file(APP, default_timeout=30).run()
    page.selectbox[0].select(portfolio).run()

    assert not page.exception and not page.error
    assert "older data files are missing" in text_on(page)
    # The crisis limit cannot be built without losses from the 1970s.
    assert "Crisis limit" not in page.selectbox[0].options
    assert "Crisis limit portfolio needs the older data files" in text_on(page)


def test_every_fund_has_a_full_name():
    assert set(FULL_NAMES) == set(UNIVERSE)
    assert all(f"({ticker})" in name for ticker, name in FULL_NAMES.items())
