from datetime import date, timedelta

import pytest

from bond_pricing.market_data import DiscountCurve


def test_returns_discount_factor_at_curve_node():
    curve = DiscountCurve(
        dates=(date(2026, 1, 1), date(2027, 1, 1)),
        discount_factors=(1.0, 0.95),
    )

    assert curve.discount_factor(date(2027, 1, 1)) == pytest.approx(0.95)


def test_interpolates_between_nodes():
    curve = DiscountCurve(
        dates=(date(2026, 1, 1), date(2027, 1, 1)),
        discount_factors=(1.0, 0.81),
    )

    actual = curve.discount_factor(date(2026, 7, 2))
    assert actual == pytest.approx(0.9, abs=0.002)


def test_uneven_mixed_shape_curve_lookup_and_upper_boundary():
    start = date(2026, 1, 1)
    dates = tuple(start + timedelta(days=4 * index**2) for index in range(36))
    factors = (1.00, 1.00, 1.04, 0.96) * 9
    curve = DiscountCurve(dates=dates, discount_factors=factors)

    assert curve.discount_factor(dates[30]) == 1.04

    # Nodes 30 and 31 are 244 days apart, so 61 days gives a quarter weight.
    target = dates[30] + timedelta(days=61)
    expected = (1.04**3 * 0.96) ** 0.25
    assert curve.discount_factor(target) == pytest.approx(expected)

    with pytest.raises(ValueError, match="outside the curve range"):
        curve.discount_factor(dates[-1] + timedelta(days=1))


def test_rejects_target_outside_curve():
    curve = DiscountCurve(
        dates=(date(2026, 1, 1), date(2027, 1, 1)),
        discount_factors=(1.0, 0.95),
    )

    with pytest.raises(ValueError, match="outside"):
        curve.discount_factor(date(2025, 12, 31))


def test_rejects_non_increasing_curve_dates():
    with pytest.raises(ValueError, match="strictly increasing"):
        DiscountCurve(
            dates=(date(2027, 1, 1), date(2026, 1, 1)),
            discount_factors=(0.95, 1.0),
        )


@pytest.mark.parametrize("factor", [float("nan"), float("inf"), float("-inf"), 0.0])
def test_rejects_invalid_discount_factor(factor):
    with pytest.raises(ValueError, match="discount factors must be finite and positive"):
        DiscountCurve(
            dates=(date(2026, 1, 1), date(2027, 1, 1)),
            discount_factors=(1.0, factor),
        )


def test_rejects_mismatched_curve_lengths():
    with pytest.raises(ValueError, match="equal length"):
        DiscountCurve(
            dates=(date(2026, 1, 1), date(2027, 1, 1)),
            discount_factors=(1.0,),
        )
