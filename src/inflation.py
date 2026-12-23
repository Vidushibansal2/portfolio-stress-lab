"""
Inflation from the Consumer Price Index (CPI).

Used to turn nominal returns into real returns, which measure the change
in purchasing power.
"""

import numpy as np
import pandas as pd


def load_cpi(path):
    """
    Monthly CPI level from the FRED CSV file (series CPIAUCNS, all items,
    not seasonally adjusted).

    Returns a Series of index levels with month-end dates.
    """
    raw = pd.read_csv(path, index_col=0, parse_dates=True)
    level = pd.to_numeric(raw["CPIAUCNS"], errors="coerce")

    # FRED dates each month on the 1st. Move to month-end to match returns.
    level.index = level.index + pd.offsets.MonthEnd(0)
    level = level.asfreq("ME")

    # October 2025 was never published (US government shutdown). Fill it by
    # assuming equal inflation in October and November. Only single missing
    # months between two published values are filled.
    filled = np.exp(np.log(level).interpolate(limit=1, limit_area="inside"))
    return filled.rename("cpi")


def inflation_from_cpi(cpi):
    """
    Monthly inflation as decimals (0.005 = 0.5%).

    The first month is NaN because it has no previous level.
    """
    return (cpi / cpi.shift(1) - 1).rename("inflation")


def real_return(nominal, inflation):
    """
    Real return from a nominal return and inflation over the same period.

    Both inputs are decimals. Example: 3% nominal with 1% inflation gives
    1.03 / 1.01 - 1 = 1.98%.
    """
    return (1 + nominal) / (1 + inflation) - 1
