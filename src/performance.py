"""
Performance measures calculated from monthly portfolio returns.
"""

import numpy as np
import pandas as pd


def cvar(returns, share=0.05):
    """Average return in the worst months. share=0.05 uses the worst 5%."""
    worst = returns.sort_values().iloc[: max(1, round(len(returns) * share))]
    return worst.mean()


def max_drawdown(returns):
    """Largest fall from a peak, using month-end values."""
    value = (1 + returns).cumprod()
    # The starting value of 1 counts as the first peak.
    peak = value.cummax().clip(lower=1)
    return (value / peak - 1).min()


def relative_performance(returns, benchmark, rf):
    """
    Performance relative to a benchmark, as annual figures.

    Alpha is the return left after accounting for beta, the sensitivity to
    the benchmark. Its t-statistic comes from the same regression.
    """
    active = returns - benchmark
    tracking_error = active.std() * np.sqrt(12)

    # Regression of excess returns: portfolio = alpha + beta * benchmark
    x = np.column_stack([np.ones(len(returns)), benchmark - rf])
    y = (returns - rf).values
    (alpha, beta), *_ = np.linalg.lstsq(x, y, rcond=None)
    residuals = y - x @ [alpha, beta]
    variance = residuals @ residuals / (len(y) - 2)
    alpha_error = np.sqrt(variance * np.linalg.inv(x.T @ x)[0, 0])

    return pd.Series({
        "Extra return": active.mean() * 12,
        "Tracking error": tracking_error,
        "Information ratio": active.mean() * 12 / tracking_error,
        "Beta": beta,
        "Alpha": alpha * 12,
        "Alpha t-statistic": alpha / alpha_error,
    })
