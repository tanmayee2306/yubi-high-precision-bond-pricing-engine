from datetime import date

import pytest

from bond_pricing.cashflows import CashFlow
from bond_pricing.market_data import DiscountCurve
from bond_pricing.pricing import dirty_price_per_100


def test_prices_cashflows_using_discount_factor_ratio():
    curve = DiscountCurve(
        dates=(date(2026, 1, 1), date(2027, 1, 1), date(2028, 1, 1)),
        discount_factors=(1.0, 0.95, 0.90),
    )
    cashflows = [
        CashFlow(date(2027, 1, 1), 5.0, 0.0),
        CashFlow(date(2028, 1, 1), 5.0, 100.0),
    ]

    actual = dirty_price_per_100(
        settlement_date=date(2026, 1, 1),
        face_value=100,
        cashflows=cashflows,
        curve=curve,
    )

    assert actual == pytest.approx(5 * 0.95 + 105 * 0.90)


def test_price_is_per_100_face_value():
    curve = DiscountCurve(
        dates=(date(2026, 1, 1), date(2027, 1, 1)),
        discount_factors=(1.0, 0.95),
    )
    cashflows = [CashFlow(date(2027, 1, 1), 5.0, 1000.0)]

    actual = dirty_price_per_100(
        settlement_date=date(2026, 1, 1),
        face_value=1000,
        cashflows=cashflows,
        curve=curve,
    )

    assert actual == pytest.approx(1005 * 0.95 / 1000 * 100)


def test_rejects_cashflow_on_or_before_settlement():
    curve = DiscountCurve(
        dates=(date(2026, 1, 1), date(2027, 1, 1)),
        discount_factors=(1.0, 0.95),
    )

    with pytest.raises(ValueError, match="after settlement"):
        dirty_price_per_100(
            settlement_date=date(2026, 1, 1),
            face_value=100,
            cashflows=[CashFlow(date(2026, 1, 1), 5.0, 0.0)],
            curve=curve,
        )


def test_rejects_non_positive_face_value():
    curve = DiscountCurve(
        dates=(date(2026, 1, 1), date(2027, 1, 1)),
        discount_factors=(1.0, 0.95),
    )

    with pytest.raises(ValueError, match="face_value"):
        dirty_price_per_100(
            settlement_date=date(2026, 1, 1),
            face_value=0,
            cashflows=[CashFlow(date(2027, 1, 1), 5.0, 100.0)],
            curve=curve,
        )
