import pandas as pd
import pytest

from src.real_assets import load_commodities, load_gold


def test_gold_return_is_the_change_in_price(tmp_path):
    # Same layout as the World Bank file: 4 title rows, names, units, prices
    path = tmp_path / "gold.xlsx"
    table = pd.DataFrame(
        {"Gold": ["($/troy oz)", 100, 110, 99]},
        index=[None, "1973M01", "1973M02", "1973M03"],
    )
    table.to_excel(path, sheet_name="Monthly Prices", startrow=4)

    gold = load_gold(path)

    assert gold["1973-02-28"] == pytest.approx(0.10)
    assert gold["1973-03-31"] == pytest.approx(-0.10)


def test_commodity_return_includes_treasury_bill_interest(tmp_path):
    # Same layout as the AQR file: 10 title rows, names, returns
    path = tmp_path / "commodities.xlsx"
    dates = pd.to_datetime(["1973-01-31"])
    name = "Excess return of equal-weight commodities portfolio"
    pd.DataFrame({name: [-0.010]}, index=dates).to_excel(path, startrow=10)

    commodities = load_commodities(path, rf=pd.Series([0.005], index=dates))

    assert commodities["1973-01-31"] == pytest.approx(-0.005)
