"""
Calm and crisis months, based on the VIX.

Used to measure volatility and correlation separately in each regime.
The VIX is not an input to the optimizer.
"""

import pandas as pd


def load_vix(path):
    """
    Monthly average VIX from the FRED CSV file (series VIXCLS, daily close).

    Returns a Series in percent per year with month-end dates.
    """
    raw = pd.read_csv(path, index_col=0, parse_dates=True)

    # Market holidays are blank and become NaN. The average skips them.
    daily = pd.to_numeric(raw["VIXCLS"], errors="coerce")

    # Average, not last day: returns cover the whole month, so the label should too.
    return daily.resample("ME").mean().rename("vix")


def crisis_months(vix, share=0.10):
    """
    Label the most stressed months as crisis (True) and the rest as calm (False).

    share: fraction of months labelled crisis. 0.10 is the main definition;
    0.05 and 0.20 are used as checks (decision D13).

    The threshold uses the full sample, so these labels describe history.
    Using them in a backtest would introduce look-ahead bias.
    """
    # share=0.10 gives the 90th percentile: 90% of months are at or below it.
    cutoff = vix.quantile(1 - share)
    return (vix > cutoff).rename("crisis")
