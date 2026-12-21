"""
Data loader for the investable (ETF) layer.

Downloads adjusted daily prices from Yahoo Finance and converts them
to month-end simple returns. This is the base data for the optimizer,
backtests and stress tests. The long-history layer (FRED and Ken
French) is loaded separately; see docs/methodology.md, section 2.
"""

import pandas as pd
import yfinance as yf


def load_monthly_returns(tickers, start="1990-01-01", end=None):
    """
    Load monthly simple returns for a list of tickers.

    Parameters
    ----------
    tickers : list of str
        Ticker symbols, e.g. ["SPY", "TLT"].
    start : str
        Start date, "YYYY-MM-DD". The default is earlier than any asset
        in the universe, so each asset's full history is kept.
    end : str or None
        End date. None means up to the latest available.

    Returns
    -------
    pandas.DataFrame
        Monthly simple returns; rows are month-end dates, columns are
        tickers. Missing values are kept as NaN because assets have
        different start dates.

    Notes
    -----
    If run mid-month, the last row is a partial month.
    """
    # auto_adjust=True adds dividend and interest payments back into the
    # price history, so returns reflect what an investor actually earned.
    # Without it, each payout shows up as a price drop. For bond ETFs,
    # which pay most of their return as monthly income, that would turn
    # a positive year into an apparent loss.
    data = yf.download(
        tickers, start=start, end=end, auto_adjust=True, progress=False
    )
    prices = data["Close"]

    # Resample daily closes to month-end instead of using Yahoo's monthly
    # bars, which are labeled on the first of the month. Month-end labels
    # match FRED and Ken French data, so all sources share one calendar.
    monthly_prices = prices.resample("ME").last()

    # fill_method=None stops pandas from filling a missing price with the
    # previous one. That would create fake 0% returns, which understate
    # volatility, the exact error a risk model must avoid.
    monthly_returns = monthly_prices.pct_change(fill_method=None)

    # Drop a row only if every asset is missing. A plain .dropna() would
    # delete every month before the newest asset's start date, removing
    # 2008, 2020 and 2022 from the data entirely.
    monthly_returns = monthly_returns.dropna(how="all")

    return monthly_returns


def first_valid_dates(returns):
    """
    Return each asset's first month of data, sorted oldest to newest.

    Used to verify inception dates from the data itself and to see which
    historical crises each asset's own history covers.
    """
    return returns.apply(lambda col: col.first_valid_index()).sort_values()