"""
Long-history monthly returns for the US dollar.

Used for crises that happened before the dollar ETF (UUP) existed.
"""

import pandas as pd


def load_dollar(path, rf):
    """
    Monthly returns from holding the US dollar against major currencies.

    path: the FRED CSV file for the daily index DTWEXM (1973 to 2019).
    rf: monthly Treasury bill return, added because a dollar fund keeps its
        cash in Treasury bills. The difference between US and foreign
        interest rates, which the fund also earns or pays, is not included.
    """
    raw = pd.read_csv(path, index_col=0, parse_dates=True)
    index = pd.to_numeric(raw["DTWEXM"], errors="coerce").dropna()

    month_end = index.resample("ME").last()
    change = month_end / month_end.shift(1) - 1

    # The index starts on 2 January 1973, so the first month is measured
    # from that day instead of from the end of December.
    change.iloc[0] = month_end.iloc[0] / index.iloc[0] - 1
    return (change + rf).dropna().rename("dollar")
