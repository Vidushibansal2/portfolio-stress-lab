import pandas as pd
import pytest

from src.currency import load_dollar
from src.french import load_small_caps
from src.long_history import join_histories, treasury_returns
from src.real_assets import load_property


def test_small_caps_reads_only_the_first_table(tmp_path):
    # The same months appear again in a second table with other returns
    path = tmp_path / "size.csv"
    path.write_text(
        "Notes\n\n  Value Weight Returns\n,<= 0,Lo 30\n"
        "197301,  -99.99,   -2.00\n197302,  -99.99,    1.00\n\n"
        "  Equal Weight Returns\n,<= 0,Lo 30\n197301,  -99.99,    9.00\n"
    )
    returns = load_small_caps(path)

    assert list(returns.round(4)) == [-0.02, 0.01]
    assert returns.index[0] == pd.Timestamp("1973-01-31")


def test_property_uses_the_total_return_of_equity_reits(tmp_path):
    path = tmp_path / "reits.xlsx"
    rows = [[None] * 5 for _ in range(12)]
    rows[5] = [None, "All REITs", None, "All Equity REITs", None]
    rows[10] = [pd.Timestamp("1973-01-31"), 5.0, 105.0, -2.0, 98.0]
    rows[11] = [pd.Timestamp("1973-02-28"), 5.0, 110.0, 1.0, 99.0]
    pd.DataFrame(rows).to_excel(path, sheet_name="Index Data", header=False, index=False)

    assert load_property(path)["1973-01-31"] == pytest.approx(-0.02)


def test_dollar_return_adds_bill_interest_and_keeps_the_first_month(tmp_path):
    # 100 to 99 in January is -1%, and 99 to 99 in February is 0%
    path = tmp_path / "dollar.csv"
    path.write_text(
        "observation_date,DTWEXM\n1973-01-02,100\n1973-01-31,99\n1973-02-28,99\n"
    )
    dates = pd.to_datetime(["1973-01-31", "1973-02-28"])
    returns = load_dollar(path, rf=pd.Series([0.005, 0.005], index=dates))

    assert returns.iloc[0] == pytest.approx(-0.005)
    assert returns.iloc[1] == pytest.approx(0.005)


def test_treasury_return_is_one_month_of_income_when_yields_do_not_change():
    # A flat curve at 6% that stays at 6%: 6% / 12 = 0.5% a month
    dates = pd.date_range("1973-01-31", periods=2, freq="ME")
    yields = pd.DataFrame(6.0, index=dates, columns=[1, 3, 5, 7, 10, 20, 30])
    yields[20] = float("nan")  # as in 1987 to 1993

    assert treasury_returns(yields).iloc[1].tolist() == pytest.approx([0.005] * 3)


def test_join_uses_the_etf_when_both_exist():
    dates = pd.date_range("2004-10-31", periods=2, freq="ME")
    long_history = pd.DataFrame({"GLD": [0.01, 0.02]}, index=dates)
    etfs = pd.DataFrame({"GLD": [None, 0.05], "VWO": [0.1, 0.1]}, index=dates, dtype=float)

    joined = join_histories(etfs, long_history)

    assert joined["GLD"].tolist() == [0.01, 0.05]
    assert list(joined.columns) == ["GLD"]
