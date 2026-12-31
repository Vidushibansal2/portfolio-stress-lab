import pandas as pd
import pytest

from src.liquidity import investor_path, max_private_equity_share

HOLDINGS = {"Cash": 10, "Bonds": 30, "Stocks": 100}


def make_inputs(stock_returns, net_cash, nav):
    years = range(1, len(net_cash) + 1)
    returns = pd.DataFrame(
        {"Cash": 0.0, "Bonds": 0.0, "Stocks": stock_returns}, index=years
    )
    return returns, pd.DataFrame({"Net cash": net_cash, "NAV": nav}, index=years)


def test_two_crisis_years_by_hand():
    # Year 1: stocks fall to 60. The investor needs 14 + 8 = 22: 10 cash, 12 bonds.
    # Year 2: the investor needs 8 + 8 = 16, all from bonds.
    returns, program = make_inputs([-0.40, 0.0], [-14, -8], [63, 77])
    path = investor_path(HOLDINGS, returns, program, spending=8)
    assert path["Cash"].tolist() == pytest.approx([0, 0])
    assert path["Bonds"].tolist() == pytest.approx([18, 2])
    assert path["Stocks"].tolist() == pytest.approx([60, 60])
    assert path["Private equity share"].tolist() == pytest.approx([63 / 141, 77 / 139])
    assert path["Unpaid"].tolist() == [0, 0]


def test_stocks_are_sold_when_cash_and_bonds_are_gone():
    returns, program = make_inputs([0.0], [-50], [60])
    path = investor_path(HOLDINGS, returns, program, spending=0)
    assert path["Stocks"].tolist() == pytest.approx([90])


def test_amount_larger_than_all_assets_is_unpaid():
    returns, program = make_inputs([0.0], [-150], [60])
    path = investor_path(HOLDINGS, returns, program, spending=0)
    assert path["Unpaid"].tolist() == pytest.approx([10])


def test_money_left_over_goes_to_cash():
    # Distributions are 5 more than calls and spending is 3, so 2 is left.
    returns, program = make_inputs([0.0], [5], [60])
    path = investor_path(HOLDINGS, returns, program, spending=3)
    assert path["Cash"].tolist() == pytest.approx([12])
    assert path["Unpaid"].tolist() == [0]


def test_safe_assets_are_just_used_up_at_the_largest_share():
    # Private equity takes 14 and 8 for each 61 of value, and spending is 4% a year.
    years = [1, 2]
    program = pd.DataFrame({"Net cash": [0, -14, -8], "NAV": [61, 63, 77]}, index=[0, 1, 2])
    share = max_private_equity_share(0.30, 0.04, program, years)
    assert share == pytest.approx((0.30 - 0.08) / (0.30 + 22 / 61))

    # The same investor, year by year, with total assets of 100
    size = 100 * share / 61
    holdings = {"Treasuries": 30 * (1 - share), "Stocks": 70 * (1 - share)}
    returns = pd.DataFrame({"Treasuries": 0.0, "Stocks": 0.0}, index=years)
    path = investor_path(holdings, returns, program * size, spending=4)
    assert path["Treasuries"].iloc[-1] == pytest.approx(0)
    assert path["Stocks"].iloc[-1] == pytest.approx(holdings["Stocks"])


def test_no_private_equity_when_spending_uses_all_safe_assets():
    program = pd.DataFrame({"Net cash": [0, -14, -8], "NAV": [61, 63, 77]}, index=[0, 1, 2])
    assert max_private_equity_share(0.05, 0.04, program, [1, 2]) == 0


def test_loss_on_safe_assets_and_reserve_lower_the_share():
    program = pd.DataFrame({"Net cash": [0, -14, -8], "NAV": [61, 63, 77]}, index=[0, 1, 2])
    drain = 22 / 61

    # 0.30 of safe assets less 10% leaves 0.27
    share = max_private_equity_share(0.30, 0.04, program, [1, 2], safe_loss=0.10)
    assert share == pytest.approx((0.27 - 0.08) / (0.27 + drain))

    # Three years of spending instead of two
    share = max_private_equity_share(0.30, 0.04, program, [1, 2], reserve_years=1)
    assert share == pytest.approx((0.30 - 0.12) / (0.30 + drain))
