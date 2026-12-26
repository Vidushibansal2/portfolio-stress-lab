"""
Long-history monthly returns for gold and commodities.

Used for crises that happened before gold and commodity ETFs existed.
"""

import pandas as pd


def load_gold(path):
    """
    Monthly gold returns from the World Bank "Pink Sheet" (starts in 1960).

    Prices are monthly averages, not month-end prices, so volatility is understated.
    """
    prices = pd.read_excel(path, sheet_name="Monthly Prices", skiprows=4, index_col=0)

    # The first row holds the units. Dates look like "1960M01".
    gold = pd.to_numeric(prices["Gold"].iloc[1:])
    gold.index = pd.to_datetime(gold.index, format="%YM%m") + pd.offsets.MonthEnd(0)
    return (gold / gold.shift(1) - 1).rename("gold")


def load_commodities(path, rf):
    """
    Monthly returns of an equal-weight portfolio of commodity futures,
    from AQR (Levine et al., 2018; starts in 1877).

    rf: monthly Treasury bill return. The file reports returns above the
        bill rate, so it is added back to get the total return.
    """
    data = pd.read_excel(path, skiprows=10, index_col=0)

    excess = data["Excess return of equal-weight commodities portfolio"]
    excess.index = pd.to_datetime(excess.index) + pd.offsets.MonthEnd(0)
    return (excess + rf).dropna().rename("commodities")
