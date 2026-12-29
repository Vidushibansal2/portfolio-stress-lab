"""
How closely two assets have moved together, and how that changed over time.
"""


def rolling_correlation(first, second, months=36):
    """
    Correlation of two monthly return series over a moving window.

    Each value uses that month and the months before it, 36 by default
    (3 years). +1 means the two always moved together, -1 means they always
    moved in opposite directions. Months without a full window are left out.
    """
    return first.rolling(months).corr(second).dropna().rename("correlation")
