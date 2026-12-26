"""
US stock returns and the risk-free rate from Ken French's data library.

The series are monthly and start in July 1926, so they cover crises that
happened before ETFs existed.
"""
import io
import re

import pandas as pd


def _read_monthly_table(path, header_start):
    """
    Read the first monthly table in a French CSV file, as decimals.

    header_start: the text that the table's header line begins with.
    """
    with open(path) as file:
        lines = file.read().splitlines()

    # The files have notes at the top and more tables further down.
    # Monthly rows start with a six-digit date (YYYYMM). Read until they stop.
    start = next(i for i, line in enumerate(lines) if line.startswith(header_start))
    rows = [lines[start]]
    for line in lines[start + 1:]:
        if not re.match(r"\s*\d{6},", line):
            break
        rows.append(line)
    raw = pd.read_csv(io.StringIO("\n".join(rows)), index_col=0, skipinitialspace=True)

    # 192607 becomes 1926-07-31, the same month-end dates as our other data.
    raw.index = pd.to_datetime(raw.index.astype(str), format="%Y%m") + pd.offsets.MonthEnd(0)
    raw.index.name = "Date"

    # Missing values are marked as -99.99 or -999. Make them blank.
    # The file is in percent.
    return raw.mask(raw <= -99.99) / 100.0


def load_small_caps(path):
    """
    Monthly total returns of small US companies.

    path: the "Portfolios Formed on Size" CSV file (monthly version).
    Uses the smallest 30% of companies, weighted by market value.
    """
    return _read_monthly_table(path, ",<= 0")["Lo 30"].rename("small_caps")


def load_french_factors(path):
    """
    Load the monthly market return and risk-free rate.

    path: the "Fama/French 3 Factors" CSV file (monthly version).
    Returns a DataFrame of decimals (0.01 = 1%) with month-end dates:
        market: total return of the US stock market
        rf: one-month Treasury bill return
    """
    # Total market return = premium + risk-free rate.
    factors = _read_monthly_table(path, ",Mkt-RF")
    return pd.DataFrame({
        "market": factors["Mkt-RF"] + factors["RF"],
        "rf": factors["RF"],
    })
