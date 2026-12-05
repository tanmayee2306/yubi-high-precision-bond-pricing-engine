from datetime import date

import pytest

from bond_pricing.engine import price_fixed_rate_bond
from bond_pricing.market_data import DiscountCurve


def test_engine_returns_schedule_and_price_components():
    curve = DiscountCurve(
        dates=(
            date(2026, 1, 15),
            date(2026, 7, 15),
            date(2027, 1, 15),
        ),
        discount_factors=(1.0, 0.97, 0.94),
    )

    result = price_fixed_rate_bond(
        issue_date=date(2026, 1, 15),
        settlement_date=date(2026, 4, 15),
        maturity_date=date(2027, 1, 15),
        face_value=100,
        annual_coupon_rate=0.06,
        payments_per_year=2,
        day_count_convention="ACT/ACT ISDA",
        curve=curve,
    )

    assert result.payment_dates == (
        date(2026, 7, 15),
        date(2027, 1, 15),
    )
    assert result.dirty_price > 0
    assert result.accrued_interest > 0
    assert result.clean_price == pytest.approx(
        result.dirty_price - result.accrued_interest
    )


@pytest.mark.parametrize(
    ("settlement_date", "expected_accrued"),
    [
        pytest.param(date(2026, 10, 15), 1.5, id="between-coupons"),
        pytest.param(date(2026, 7, 15), 0.0, id="on-intermediate-coupon"),
    ],
)
def test_engine_prices_only_cashflows_after_settlement(settlement_date, expected_accrued):
    maturity_date = date(2027, 7, 15)
    next_coupon_date = date(2027, 1, 15)
    curve = DiscountCurve(
        dates=(settlement_date, next_coupon_date, maturity_date),
        discount_factors=(0.98, 0.96, 0.94),
    )

    result = price_fixed_rate_bond(
        issue_date=date(2026, 1, 15),
        settlement_date=settlement_date,
        maturity_date=maturity_date,
        face_value=100,
        annual_coupon_rate=0.06,
        payments_per_year=2,
        day_count_convention="30E/360",
        curve=curve,
    )

    expected_dirty = (3 * 0.96 + 103 * 0.94) / 0.98
    assert result.payment_dates == (
        date(2026, 7, 15),
        next_coupon_date,
        maturity_date,
    )
    assert result.dirty_price == pytest.approx(expected_dirty)
    assert result.accrued_interest == pytest.approx(expected_accrued)
    assert result.clean_price == pytest.approx(expected_dirty - expected_accrued)


def test_engine_rejects_settlement_before_issue():
    curve = DiscountCurve(
        dates=(date(2025, 1, 1), date(2027, 1, 1)),
        discount_factors=(1.0, 0.9),
    )

    with pytest.raises(ValueError, match="on or after issue"):
        price_fixed_rate_bond(
            issue_date=date(2026, 1, 1),
            settlement_date=date(2025, 12, 31),
            maturity_date=date(2027, 1, 1),
            face_value=100,
            annual_coupon_rate=0.05,
            payments_per_year=1,
            day_count_convention="ACT/ACT ISDA",
            curve=curve,
        )
