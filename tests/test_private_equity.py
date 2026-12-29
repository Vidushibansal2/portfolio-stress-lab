import pytest

from src.private_equity import fund_cash_flows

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
