import pytest

from src.inflation import inflation_from_cpi, load_cpi, real_return


def test_growth_equal_to_inflation_is_zero_real_growth():
    # Money grew 6% and prices rose 6%, so it buys the same as before.
    assert real_return(0.06, 0.06) == pytest.approx(0.0)


def test_real_return_divides_by_inflation():
    # 1.03 / 1.01 - 1 = 1.98%. Subtracting would give 2.00%.
    assert real_return(0.03, 0.01) == pytest.approx(0.0198, abs=0.00005)


def test_unpublished_month_is_filled_with_equal_inflation(tmp_path):
    # From 100 to 121 in two months is 10% in each month
    path = tmp_path / "cpi.csv"
    path.write_text(
        "observation_date,CPIAUCNS\n2025-09-01,100\n2025-10-01,\n2025-11-01,121\n"
    )
    cpi = load_cpi(path)
    inflation = inflation_from_cpi(cpi)

    assert cpi["2025-10-31"] == pytest.approx(110)
    assert inflation["2025-10-31"] == pytest.approx(0.10)
    assert inflation["2025-11-30"] == pytest.approx(0.10)


def test_two_missing_months_are_not_filled_completely(tmp_path):
    path = tmp_path / "cpi.csv"
    path.write_text(
        "observation_date,CPIAUCNS\n2025-08-01,100\n2025-09-01,\n"
        "2025-10-01,\n2025-11-01,121\n"
    )
    assert load_cpi(path).isna().any()
