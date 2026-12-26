"""
Data loader for the investable (ETF) layer.

Downloads adjusted daily prices from Yahoo Finance and converts them
to month-end simple returns. This is the base data for the optimizer,
backtests and stress tests. The long-history layer (FRED and Ken
French) is loaded separately; see docs/methodology.md, section 1.3.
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
def drop_partial_month(returns, today=None):
    """
    Remove the last row if it is the current, unfinished month.

    If data is loaded mid-month, the final row covers only part of the
    month, so it is not comparable to complete monthly returns.
    """
    # Use today's date unless one is given (a fixed date makes testing repeatable).
    today = pd.Timestamp.today() if today is None else pd.Timestamp(today)

    # The last row's label is a month-end date, e.g. 2026-12-31.
    last_date = returns.index[-1]

    # If that month-end hasn't arrived yet, the month is incomplete.
    if last_date >= today.normalize():
        return returns.iloc[:-1]

    return returns
def find_internal_gaps(returns):
    """
    Count missing values that appear AFTER each asset's first valid date.

    NaNs before an asset's inception are expected and ignored. NaNs after
    inception mean missing data and should be investigated, not filled.

    Returns a Series of gap counts, only for assets that have gaps.
    """
    gaps = {}

    for ticker in returns.columns:
        # First month this asset has a return.
        first = returns[ticker].first_valid_index()

        # Skip assets with no data at all.
        if first is None:
            continue

        # Keep only the months from that first date onward.
        after = returns.loc[first:, ticker]

        # Count missing values in that stretch.
        gaps[ticker] = int(after.isna().sum())

    gaps = pd.Series(gaps, dtype=int)
    return gaps[gaps > 0]