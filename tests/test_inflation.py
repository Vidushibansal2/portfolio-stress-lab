import pytest

from src.inflation import real_return


def test_growth_equal_to_inflation_is_zero_real_growth():
    # Money grew 6% and prices rose 6%, so it buys the same as before.
    assert real_return(0.06, 0.06) == pytest.approx(0.0)


def test_real_return_divides_by_inflation():
    # 1.03 / 1.01 - 1 = 1.98%. Subtracting would give 2.00%.
    assert real_return(0.03, 0.01) == pytest.approx(0.0198, abs=0.00005)
