import pandas as pd
import pytest

from src.performance import cvar, max_drawdown, relative_performance


def test_cvar_averages_the_worst_months():
    # Worst 20% of 10 months are -9% and -4%, with an average of -6.5%
    returns = pd.Series([2, 1, -3, -4, -3, 3, -9, 2, 1, 2]) / 100
    assert cvar(returns, share=0.2) == pytest.approx(-0.065)


def test_max_drawdown_is_the_fall_from_the_peak():
    # 1.10 falls to 0.88, a loss of 20% from the peak
    assert max_drawdown(pd.Series([0.10, -0.20, 0.05])) == pytest.approx(-0.20)


def test_max_drawdown_counts_a_loss_in_the_first_month():
    assert max_drawdown(pd.Series([-0.10, 0.05])) == pytest.approx(-0.10)


def test_alpha_and_beta_are_recovered():
    # Built as 0.1% a month plus half of the benchmark, with rf at zero
    benchmark = pd.Series([0.02, -0.01, 0.03, -0.02])
    result = relative_performance(0.001 + 0.5 * benchmark, benchmark, rf=0.0)

    assert result["Beta"] == pytest.approx(0.5)
    assert result["Alpha"] == pytest.approx(0.012)
