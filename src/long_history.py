"""
Long-history monthly returns for the assets that existed before their ETFs.

Each column is named after the ETF it stands in for, so the series can be
joined to the ETF returns.
"""

from pathlib import Path

import pandas as pd

from src.bonds import bond_returns_from_yields, yield_from_curve
from src.currency import load_dollar
from src.french import load_french_factors, load_small_caps
from src.real_assets import load_commodities, load_gold, load_property


def load_fed_yields(path):
    """
    Month-end US Treasury yields in percent, one column per maturity in years.

    path: the Federal Reserve's H.15 constant maturity file.
    """
    daily = pd.read_csv(
        path, skiprows=5, index_col=0, parse_dates=True, na_values=["ND", ""]
    )
    monthly = daily.resample("ME").last()
    maturities = [1, 3, 5, 7, 10, 20, 30]
    return pd.DataFrame({m: monthly[f"RIFLGFCY{m:02d}_N.B"] for m in maturities})


def treasury_returns(yields):
    """
    Monthly returns of 2, 10 and 20-year Treasury bonds, priced from yields.

    yields: the output of load_fed_yields.
    """
    # The 2-year yield is published only from 1976. It is estimated from
    # the 1 and 3-year yields throughout, so the method never changes.
    y2 = yield_from_curve(yields[[1, 3]], 2)
    y2_aged = yield_from_curve(yields[[1, 3]], 2 - 1 / 12)

    y10_aged = yield_from_curve(yields[[5, 7, 10]], 10 - 1 / 12)

    # The 20-year yield was not published from 1987 to 1993. The average of
    # the 10 and 30-year yields is used for those months.
    y20 = yields[20].fillna((yields[10] + yields[30]) / 2)
    y20_aged = yield_from_curve(pd.DataFrame({10: yields[10], 20: y20}), 20 - 1 / 12)

    return pd.DataFrame({
        "SHY": bond_returns_from_yields(y2, 2, aged_yields_pct=y2_aged),
        "IEF": bond_returns_from_yields(yields[10], 10, aged_yields_pct=y10_aged),
        "TLT": bond_returns_from_yields(y20, 20, aged_yields_pct=y20_aged),
    })


def corporate_bond_returns(path):
    """
    Monthly returns of a 20-year US corporate bond, priced from yields.

    path: the FRED CSV file for Moody's Baa yield (series BAA).
    The yields are monthly averages, so volatility is understated. Losses
    from defaults and downgrades are not included, so returns are overstated.
    """
    raw = pd.read_csv(path, index_col=0, parse_dates=True)
    yields = pd.to_numeric(raw["BAA"], errors="coerce")

    # FRED dates each month on the 1st. Move to month-end to match returns.
    yields.index = yields.index + pd.offsets.MonthEnd(0)
    return bond_returns_from_yields(yields, 20)


def load_long_history(folder):
    """
    Monthly returns of 11 assets, one column per ETF ticker.

    folder: the folder that holds the downloaded data files.
    Series start on different dates, so earlier months are blank.
    """
    folder = Path(folder)
    french = load_french_factors(folder / "F-F_Research_Data_Factors.csv")
    treasuries = treasury_returns(load_fed_yields(folder / "H15_TCM.csv"))

    return pd.DataFrame({
        "SPY": french["market"],
        "IWM": load_small_caps(folder / "Portfolios_Formed_on_ME.csv"),
        "VNQ": load_property(folder / "MonthlyHistoricalReturns.xls"),
        "BIL": french["rf"],
        "SHY": treasuries["SHY"],
        "IEF": treasuries["IEF"],
        "TLT": treasuries["TLT"],
        "LQD": corporate_bond_returns(folder / "BAA.csv"),
        "GLD": load_gold(folder / "world_bank_prices.xlsx"),
        "DBC": load_commodities(folder / "aqr_commodities.xlsx", french["rf"]),
        "UUP": load_dollar(folder / "DTWEXM.csv", french["rf"]),
    })


def join_histories(etf_returns, long_history):
    """
    ETF returns where they exist, and long-history returns before that.

    Only assets with a long history are kept.
    """
    return etf_returns.reindex(columns=long_history.columns).combine_first(long_history)
