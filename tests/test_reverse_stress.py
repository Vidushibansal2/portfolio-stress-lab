import numpy as np
import pandas as pd
import pytest

from src.liquidity import investor_path
from src.private_equity import program_cash_flows
from src.reverse_stress import (
    breaking_crises,
    crisis_distance,
    most_plausible_crisis,
    scale_crisis,
)

FUND = {"call_rates": [0.25, 1 / 3, 0.50], "life": 12, "bow": 2.5, "growth": 0.092}
INVESTOR = {"safe_assets": 33, "spending": 8, "private_equity": 30}
CRISIS = {
    15: {"growth": -0.20, "payouts": 0.2, "calls": 1.6},
    16: {"growth": 0.092, "payouts": 0.2, "calls": 1.6},
}


def covariance(correlation, stocks=0.16, treasuries=0.07):
    link = correlation * stocks * treasuries
    return np.array([[stocks**2, link], [link, treasuries**2]])


def find_crises(investor, correlation, stock_falls):
    """breaking_crises with one new fund every year and the crisis above."""
    return breaking_crises(
        investor, [1] * 16, FUND, CRISIS, 0.40, covariance(correlation), stock_falls
    )


def test_distance_of_one_asset_counts_standard_deviations():
    # Stocks fall 32% with a volatility of 16%.
    assert crisis_distance([-0.32], [[0.16**2]]) == pytest.approx(2)


def test_distance_depends_on_the_correlation():
    # Stocks fall by 2 and Treasuries by 1 standard deviation.
    moves = [-0.32, -0.07]
    assert crisis_distance(moves, covariance(0)) == pytest.approx(5**0.5)
    assert crisis_distance(moves, covariance(0.49)) == pytest.approx(2.00, abs=0.01)
    assert crisis_distance(moves, covariance(-0.33)) == pytest.approx(2.66, abs=0.01)


def test_scaled_crisis_runs_from_normal_to_full():
    normal = {"growth": 0.092, "payouts": 1, "calls": 1}
    assert scale_crisis(CRISIS, 0, 0.092)[15] == pytest.approx(normal)
    assert scale_crisis(CRISIS, 1, 0.092)[15] == pytest.approx(CRISIS[15])

    # Halfway between a normal year and the full crisis
    half = {"growth": -0.054, "payouts": 0.6, "calls": 1.3}
    assert scale_crisis(CRISIS, 0.5, 0.092)[15] == pytest.approx(half)


def test_payouts_never_fall_below_zero():
    assert scale_crisis(CRISIS, 1.5, 0.092)[15]["payouts"] == 0


def test_without_private_equity_only_treasuries_matter():
    # Two years of spending are 80, so 100 of Treasuries can fall by 20%.
    investor = {"safe_assets": 100, "spending": 40, "private_equity": 0}
    crises = find_crises(investor, 0, [0, 0.2, 0.4])
    assert crises["Treasuries"].tolist() == pytest.approx([-0.2] * 3)
    assert most_plausible_crisis(crises)["Stocks"] == 0
    assert most_plausible_crisis(crises)["Distance"] == pytest.approx(0.2 / 0.07)


def test_treasuries_are_just_used_up_in_the_crisis_found():
    found = find_crises(INVESTOR, -0.33, [0.40]).iloc[0]

    # The same crisis, year by year
    program = program_cash_flows([1] * 16, FUND, CRISIS)
    program = program * 30 / program.loc[14, "NAV"]
    returns = pd.DataFrame(
        {"Treasuries": [found["Treasuries"], 0], "Stocks": [-0.4, 0]}, index=[15, 16]
    )
    path = investor_path({"Treasuries": 33, "Stocks": 137}, returns, program, 8)
    assert path["Treasuries"].iloc[-1] == pytest.approx(0, abs=1e-9)
    assert path["Stocks"].iloc[-1] == pytest.approx(137 * 0.6)


def test_treasuries_follow_stocks_when_that_is_more_plausible():
    # With this fall and correlation, Treasuries are expected to fall past the limit.
    found = find_crises(INVESTOR, 0.49, [0.60]).iloc[0]
    assert found["Treasuries"] == pytest.approx(-0.60 * 0.49 * 0.07 / 0.16)
    assert found["Distance"] == pytest.approx(0.60 / 0.16)


def test_more_safe_assets_make_the_investor_harder_to_break():
    falls = np.arange(0, 0.8, 0.05)
    distances = [
        most_plausible_crisis(
            find_crises({**INVESTOR, "safe_assets": safe}, 0.49, falls)
        )["Distance"]
        for safe in (33, 45, 60)
    ]
    assert distances[0] < distances[1] < distances[2]
