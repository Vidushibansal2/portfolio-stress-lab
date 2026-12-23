"""
Tests for src/bonds.py.

Each test compares the code with an answer we already know: a hand
calculation, a rule that must always hold, or a published number.
Run all tests from the project folder: python -m pytest

Prices are per 1 of face value, so 0.85 means $85 for a $100 bond.
"""
import pandas as pd
import pytest

from src.bonds import (
    bond_price,
    bond_returns_duration_approx,
    bond_returns_from_yields,
    yield_from_curve,
)

# A 10-year bond after one month: 9 years 11 months left.
ONE_MONTH_LATER = 10 - 1 / 12


def monthly(*values):
    """Make a short monthly series, e.g. monthly(4.0, 4.1)."""
    dates = pd.date_range("2020-01-31", periods=len(values), freq="ME")
    return pd.Series(values, index=dates, dtype=float)


# ---------------------------------------------------------------- Pricing

def test_bond_is_worth_par_when_coupon_equals_yield():
    # What: a bond paying exactly the market rate is worth its face value.
    # Why:  every return starts from a bond bought at $100, so this must hold.
    #
    # Example: 4% coupon, 4% yield, 10 years, per $100
    #   20 coupons of $2, discounted at 2% per half-year   $32.70
    #   $100 at the end: 100 / 1.02^20                     $67.30
    #   total                                             $100.00
    assert bond_price(0.04, 0.04, 10) == pytest.approx(1.0)


def test_price_falls_when_yield_rises_and_rises_when_yield_falls():
    # What: price and yield move in opposite directions.
    # Why:  if this were reversed, every crisis result would be backwards.
    #
    # Example: a 4% bond is worth $92.21 at a 5% yield and $108.58 at 3%.
    assert bond_price(0.04, 0.05, 10) < 1 < bond_price(0.04, 0.03, 10)


@pytest.mark.parametrize("coupon, bond_yield", [(0.02, 0.06), (0.05, 0.01), (0.13, 0.15)])
def test_price_matches_adding_up_every_payment(coupon, bond_yield):
    # What: the short formula in the code gives the same price as the long way,
    #       discounting all 20 coupons one by one and adding the final payment.
    # Why:  two different routes to the same answer catch a mistake in either.
    #       The three cases cover a price below par, above par, and 1980s rates.
    periods = 20
    coupons = sum(coupon / 2 / (1 + bond_yield / 2) ** k for k in range(1, periods + 1))
    principal = 1 / (1 + bond_yield / 2) ** periods

    assert bond_price(coupon, bond_yield, 10) == pytest.approx(coupons + principal)


# -------------------------------------------------------- Monthly returns

@pytest.mark.parametrize("previous, current, published", [
    (4.10, 4.00, 0.011537),     # February 1962
    (11.13, 12.72, -0.078929),  # February 1980, a large loss
    (12.64, 10.76, 0.123456),   # April 1980, a large gain
    (3.15, 3.83, -0.053044),    # September 2022
])
def test_returns_match_swinkels_published_data(previous, current, published):
    # What: without roll-down, we match the improved US series that
    #       Swinkels published, in four real months.
    # Why:  this checks us against someone else's work, not only our own.
    #
    # Example: February 1962, yield 4.10% -> 4.00%, per $100
    #   coupons of $2.05 for 19.83 half-years, at 2%    $33.29
    #   $100 at the end                                 $67.52
    #   price                                          $100.81  -> +0.812%
    #   interest: 4.10 / 12                                       +0.342%
    #   return                                                    +1.154%
    result = bond_returns_from_yields(monthly(previous, current)).iloc[1]

    assert result == pytest.approx(published, abs=1e-6)


def test_first_month_has_no_return():
    # What: the first month is blank.
    # Why:  a return needs last month's yield, and there isn't one. A number
    #       here would mean the code had invented it.
    assert pd.isna(bond_returns_from_yields(monthly(4.0, 4.0)).iloc[0])


def test_unchanged_yield_without_rolldown_earns_only_the_coupon():
    # What: if the yield doesn't move, the only return is the interest.
    # Why:  it separates income from price change, so an error in one can't
    #       hide behind the other.
    #
    # Example: yield stays at 4% -> 4 / 12 = 0.333%, with no price change.
    result = bond_returns_from_yields(monthly(4.0, 4.0)).iloc[1]

    assert result == pytest.approx(0.04 / 12)


# -------------------------------------------------------------- Roll-down

@pytest.mark.parametrize("five, seven, direction", [
    (3.5, 3.8, 1),    # curve slopes up: gain
    (4.0, 4.0, 0),    # flat curve: no effect
    (4.6, 4.3, -1),   # inverted curve: loss
])
def test_rolldown_has_the_right_sign(five, seven, direction):
    # What: with the 10-year yield fixed at 4%, roll-down is a gain when the
    #       curve slopes up, nothing when it is flat, a loss when inverted.
    # Why:  roll-down is our addition to Swinkels' method, so there is no
    #       published answer to compare with. The direction we do know.
    #
    # Example:     5y     7y     10y    9y 11m    effect per $100
    #   slopes up  3.5%   3.8%   4.0%   3.9985%   +$0.01
    #   flat       4.0%   4.0%   4.0%   4.0000%    $0.00
    #   inverted   4.6%   4.3%   4.0%   4.0059%   -$0.05
    ten = monthly(4.0, 4.0)
    curve = pd.DataFrame({5: monthly(five, five), 7: monthly(seven, seven), 10: ten})
    aged = yield_from_curve(curve, ONE_MONTH_LATER)
    effect = (
        bond_returns_from_yields(ten, aged_yields_pct=aged)
        - bond_returns_from_yields(ten)
    ).iloc[1]

    if direction == 0:
        assert effect == pytest.approx(0, abs=1e-12)
    else:
        assert effect * direction > 0


def test_curve_passes_through_the_published_yields():
    # What: at 5, 7 and 10 years, the fitted curve gives back the Fed's yields.
    # Why:  we only want to estimate what the Fed doesn't publish, never to
    #       change what it does.
    curve = pd.DataFrame({5: [3.5], 7: [3.8], 10: [4.1]})

    for maturity in (5, 7, 10):
        assert yield_from_curve(curve, maturity).iloc[0] == pytest.approx(curve[maturity].iloc[0])


def test_curve_with_two_points_equals_the_straight_line():
    # What: given only the 7 and 10-year yields, the curve function gives the
    #       same return as our earlier straight-line method.
    # Why:  two pieces of code written separately should agree where they
    #       describe the same thing.
    #
    # Example: 7y = 3.80%, 10y = 4.10% -> 4.10 - 0.10 / 12 = 4.0917% for both.
    seven, ten = monthly(3.7, 3.8), monthly(4.0, 4.1)
    aged = yield_from_curve(pd.DataFrame({7: seven, 10: ten}), ONE_MONTH_LATER)
    from_curve = bond_returns_from_yields(ten, aged_yields_pct=aged).iloc[1]
    from_line = bond_returns_from_yields(ten, short_yields_pct=seven).iloc[1]

    assert from_curve == pytest.approx(from_line)


# ------------------------------------------------------ Duration shortcut

@pytest.mark.parametrize("new_yield", [2.0, 6.0])
def test_duration_shortcut_is_too_low_in_big_moves(new_yield):
    # What: in a big move, duration overstates losses and understates gains,
    #       so it always comes out below the exact return (convexity).
    # Why:  this is the reason we reprice the bond instead of using duration.
    #
    # Example: yield 4% -> 6%
    #   duration: -8.18 x 2 + 0.33 = -16.02%
    #   exact:    -14.79   + 0.33 = -14.45%
    yields = monthly(4.0, new_yield)
    exact = bond_returns_from_yields(yields).iloc[1]
    shortcut = bond_returns_duration_approx(yields).iloc[1]

    assert shortcut < exact
