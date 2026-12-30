import pytest

from src.private_equity import fund_cash_flows, program_cash_flows

# The inputs of the sample fund in Takahashi and Alexander (2002), page 7
PAPER = {"call_rates": [0.25, 1 / 3, 0.50], "life": 12, "bow": 2.5, "growth": 0.13}


def test_calls_are_a_share_of_the_unfunded_commitment():
    # 25% of 100, 33.3% of 75, 50% of 50, then 50% of 25.
    calls = fund_cash_flows(100, **PAPER)["Call"]
    assert calls.iloc[:4].tolist() == pytest.approx([25, 25, 25, 12.5])


def test_two_years_by_hand():
    # Bow 1 and a 2-year life: the payout rate is 50%, then 100%.
    # Year 1: nothing has grown yet, a call of 50 is added. NAV 50.
    # Year 2: 50 grows to 55, all of it is paid out, a call of 25 is added.
    table = fund_cash_flows(100, [0.5], life=2, bow=1, growth=0.10)
    assert table["Distribution"].tolist() == pytest.approx([0, 55])
    assert table["NAV"].tolist() == pytest.approx([50, 25])
    assert table["Net cash, cumulative"].tolist() == pytest.approx([-50, -20])


def test_year_four_of_the_sample_fund():
    # 82.94 grows to 93.72, pays out 6.4%, and 12.50 is called.
    year = fund_cash_flows(100, **PAPER).loc[4]
    assert year["Distribution"] == pytest.approx(6.01, abs=0.01)
    assert year["NAV"] == pytest.approx(100.21, abs=0.01)


def test_without_growth_no_money_is_created():
    # What was paid in is either paid out or still in the fund.
    table = fund_cash_flows(100, **{**PAPER, "growth": 0.0})
    assert table["Call"].sum() == pytest.approx(
        table["Distribution"].sum() + table["NAV"].iloc[-1]
    )


def test_higher_bow_pays_back_later():
    normal = fund_cash_flows(100, **PAPER)["Distribution"]
    late = fund_cash_flows(100, **{**PAPER, "bow": 4})["Distribution"]
    assert late.loc[:6].sum() < normal.loc[:6].sum()


def test_two_crisis_years_by_hand():
    # A 4-year fund with bow 1 and no normal growth. Calls are 50% of the unfunded.
    # Year 1: call 50. NAV 50.
    # Year 2: 50 falls to 40. Payout rate 50% x 0.8 = 40%, so 16. Call 25. NAV 49.
    # Year 3: payout rate 75% x 0.4 = 30%, so 14.7. Call rate 50% x 0.5, so 6.25.
    crisis = {
        2: {"growth": -0.20, "payouts": 0.8, "calls": 1.0},
        3: {"growth": 0.0, "payouts": 0.4, "calls": 0.5},
    }
    table = fund_cash_flows(100, [0.5], life=4, bow=1, growth=0.0, crisis=crisis)
    assert table["Distribution"].iloc[:3].tolist() == pytest.approx([0, 16, 14.7])
    assert table["Call"].iloc[:3].tolist() == pytest.approx([50, 25, 6.25])
    assert table["NAV"].iloc[:3].tolist() == pytest.approx([50, 49, 40.55])


def test_years_before_the_crisis_are_unchanged():
    # The investor does not know that a crisis is coming.
    crisis = {5: {"growth": -0.20, "payouts": 0.8, "calls": 1.0}}
    normal = fund_cash_flows(100, **PAPER)
    shocked = fund_cash_flows(100, **PAPER, crisis=crisis)
    assert shocked.loc[:4].equals(normal.loc[:4])
    assert shocked.loc[5, "NAV"] < normal.loc[5, "NAV"]


def test_calls_never_exceed_the_commitment():
    # 50% x 3 would be 150% of the unfunded commitment.
    crisis = {4: {"growth": 0.0, "payouts": 1.0, "calls": 3.0}}
    table = fund_cash_flows(100, **PAPER, crisis=crisis)
    assert table.loc[4, "Call"] == pytest.approx(25)
    assert table.loc[4, "Unfunded"] == pytest.approx(0)
    assert table["Call"].sum() == pytest.approx(100)


def test_program_with_one_fund_is_that_fund():
    program = program_cash_flows([100] + [0] * 11, PAPER)
    fund = fund_cash_flows(100, **PAPER)
    for column in ["Call", "Distribution", "Unfunded", "NAV"]:
        assert program[column].tolist() == pytest.approx(fund[column].tolist())


def test_program_crisis_hits_each_fund_at_its_own_age():
    # A crisis in calendar year 15 is year 5 for the fund that started in year 11.
    shock = {"growth": -0.20, "payouts": 0.8, "calls": 1.0}
    program = program_cash_flows([0] * 10 + [100] + [0] * 9, PAPER, {15: shock})
    fund = fund_cash_flows(100, **PAPER, crisis={5: shock})
    assert program.loc[15:20, "NAV"].tolist() == pytest.approx(
        fund.loc[5:10, "NAV"].tolist()
    )


def test_program_crisis_does_not_touch_later_funds():
    shock = {"growth": -0.20, "payouts": 0.8, "calls": 1.0}
    commitments = [0] * 5 + [100] + [0] * 9
    normal = program_cash_flows(commitments, PAPER)
    shocked = program_cash_flows(commitments, PAPER, {5: shock})
    assert shocked.equals(normal)


def test_fund_that_ends_in_a_crisis_pays_out_the_rest_later():
    # A 2-year fund with bow 1 and no growth. Everything is called in year 1.
    # Year 2 should pay out 100, but the crisis cuts it to 20. Year 3 pays 80.
    crisis = {2: {"growth": 0.0, "payouts": 0.2, "calls": 1.0}}
    table = fund_cash_flows(100, [1.0], life=2, bow=1, growth=0.0, crisis=crisis)
    assert table["Distribution"].tolist() == pytest.approx([0, 20, 80])
    assert table["NAV"].iloc[-1] == pytest.approx(0)
