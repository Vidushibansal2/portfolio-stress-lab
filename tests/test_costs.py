import pandas as pd
import pytest

from src.costs import after_fee, after_tax_value


def by_fund(stocks, gold):
    return pd.Series({"stocks": stocks, "gold": gold})


def test_fee_takes_the_full_annual_amount():
    # With no market return, a 1% fee leaves 99% after 12 months.
    returns = pd.Series([0.0] * 12)
    assert (1 + after_fee(returns, 0.01)).prod() == pytest.approx(0.99)


def test_zero_fee_changes_nothing():
    returns = pd.Series([0.02, -0.03])
    assert after_fee(returns, 0.0).tolist() == pytest.approx(returns.tolist())


def test_gains_are_taxed_fund_by_fund():
    # Gains of 4,000 at 15% and 2,000 at 28% are taxed 600 + 560 = 1,160.
    returns = pd.DataFrame({"stocks": [4000 / 6000], "gold": [2000 / 4000]})
    value = after_tax_value(
        returns, by_fund(6000, 4000), by_fund(0, 0), by_fund(0, 0), by_fund(0.15, 0.28)
    )
    assert value == pytest.approx(16000 - 1160)


def test_payouts_are_taxed_once():
    # The whole return is a payout, so nothing is left to tax at the sale.
    returns = pd.DataFrame({"stocks": [0.01], "gold": [0.0]})
    value = after_tax_value(
        returns, by_fund(1000, 0), by_fund(0.12, 0), by_fund(0.30, 0), by_fund(0.15, 0)
    )
    assert value == pytest.approx(1000 + 10 - 3)


def test_reinvested_payouts_are_not_taxed_again():
    # Month 1: payout 10.00, tax 3.00, so 1,007.00 is invested and already taxed.
    # Month 2: payout 10.07, tax 3.02, and the price grows by 100.70.
    # Only the 100.70 is taxed at the sale, at 15%.
    returns = pd.DataFrame({"stocks": [0.01, 0.11], "gold": [0.0, 0.0]})
    value = after_tax_value(
        returns, by_fund(1000, 0), by_fund(0.12, 0), by_fund(0.30, 0), by_fund(0.15, 0)
    )
    assert value == pytest.approx(1007 + 10.07 * 0.70 + 100.70 * 0.85)


def test_no_tax_on_an_overall_loss():
    returns = pd.DataFrame({"stocks": [-0.20], "gold": [0.0]})
    value = after_tax_value(
        returns, by_fund(1000, 0), by_fund(0, 0), by_fund(0, 0), by_fund(0.15, 0.28)
    )
    assert value == pytest.approx(800)
