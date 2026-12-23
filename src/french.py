"""
US market return and risk-free rate from Ken French's data library.

Both series are monthly and start in July 1926, so they cover crises that
happened before ETFs existed.
"""
import io
import re

import pandas as pd


def load_french_factors(path):
    """
    Load the monthly market return and risk-free rate.

    path: the "Fama/French 3 Factors" CSV file (monthly version).
    Returns a DataFrame of decimals (0.01 = 1%) with month-end dates:
        market: total return of the US stock market
        rf: one-month Treasury bill return
    """
    with open(path) as file:
        lines = file.read().splitlines()

    # The file has notes at the top and an annual table at the bottom.
    # Monthly rows are the ones that start with a six-digit date (YYYYMM).
    header = next(line for line in lines if line.startswith(",Mkt-RF"))
    monthly_rows = [line for line in lines if re.match(r"\s*\d{6},", line)]
    raw = pd.read_csv(io.StringIO("\n".join([header] + monthly_rows)), index_col=0)

    # 192607 becomes 1926-07-31, the same month-end dates as our other data.
    raw.index = pd.to_datetime(raw.index.astype(str), format="%Y%m") + pd.offsets.MonthEnd(0)
    raw.index.name = "Date"

    # Missing values are marked as -99.99 or -999. Make them blank.
    raw = raw.mask(raw <= -99.99)

    # The file is in percent. Total market return = premium + risk-free rate.
    factors = raw / 100.0
    return pd.DataFrame({
        "market": factors["Mkt-RF"] + factors["RF"],
        "rf": factors["RF"],
    })