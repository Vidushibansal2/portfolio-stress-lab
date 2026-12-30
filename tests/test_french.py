import pandas as pd
import pytest

from src.french import load_french_factors


def test_market_return_adds_the_risk_free_rate_and_uses_decimals(tmp_path):
    # The yearly table below the monthly one must not be read
    path = tmp_path / "factors.csv"
    path.write_text(
        "Notes\n\n,Mkt-RF,SMB,HML,RF\n"
        "202001,  -0.11,  -3.00,  -6.00,   0.13\n"
        "202002,  -8.13,   1.00,  -3.00,   0.12\n\n"
        " Annual Factors\n,Mkt-RF,SMB,HML,RF\n  2020,  23.00,  13.00, -46.00,   0.44\n"
    )
    factors = load_french_factors(path)

    assert len(factors) == 2
    assert factors.index[1] == pd.Timestamp("2020-02-29")
    # -8.13% above the risk-free rate of 0.12% is a total return of -8.01%
    assert factors["market"].iloc[1] == pytest.approx(-0.0801)
    assert factors["rf"].iloc[1] == pytest.approx(0.0012)
