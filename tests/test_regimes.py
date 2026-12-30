import pandas as pd
import pytest

from src.regimes import crisis_months, load_vix


def test_vix_is_the_monthly_average_and_skips_holidays(tmp_path):
    path = tmp_path / "vix.csv"
    path.write_text(
        "observation_date,VIXCLS\n2020-02-27,20\n2020-02-28,40\n"
        "2020-03-02,60\n2020-03-03,\n2020-03-04,80\n"
    )
    vix = load_vix(path)

    assert vix["2020-02-29"] == pytest.approx(30)
    assert vix["2020-03-31"] == pytest.approx(70)


def test_crisis_months_are_the_most_stressed_tenth():
    # Twenty months with VIX levels of 1 to 20: the highest two are 10%
    months = pd.date_range("2020-01-31", periods=20, freq="ME")
    vix = pd.Series(range(1, 21), index=months, dtype=float)

    labels = crisis_months(vix, share=0.10)
    assert list(vix[labels]) == [19, 20]
