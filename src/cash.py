"""
Risk-free rate from T-bill yields.

Used for excess returns and Sharpe ratios. T-bills are also the cash
the portfolio can hold.
"""


def tbill_returns_from_yields(yields_pct):
    """
    Monthly T-bill returns from month-end yields.

    yields_pct: month-end yields in percent per year (4.40 = 4.40%).
    Returns a Series of monthly returns as decimals (0.0037 = 0.37%).
    The first month is NaN because it has no previous yield.
    """
    # The rate is agreed when the money is lent, so this month's return
    # comes from last month's yield. shift(1) moves yields down one month.
    y_prev = yields_pct.shift(1) / 100.0

    # Yearly rate to monthly. No price change: treated as held to payback.
    return (y_prev / 12).rename("tbill")