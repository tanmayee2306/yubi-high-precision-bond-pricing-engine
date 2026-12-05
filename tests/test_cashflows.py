from datetime import date

import pytest

from bond_pricing.cashflows import generate_cashflows


def test_coupon_and_principal_are_paid_at_maturity():
    payment_dates = [
        date(2026, 7, 15),
        date(2027, 1, 15),
    ]

    cashflows = generate_cashflows(
        face_value=1000,
        annual_coupon_rate=0.06,
        payment_dates=payment_dates,
        payments_per_year=2,
    )

    assert [flow.coupon_amount for flow in cashflows] == [30, 30]
    assert [flow.principal_amount for flow in cashflows] == [0, 1000]
    assert [flow.total_amount for flow in cashflows] == [30, 1030]


def test_principal_is_repaid_exactly_once():
    cashflows = generate_cashflows(
        face_value=100,
        annual_coupon_rate=0.05,
        payment_dates=[
            date(2026, 4, 15),
            date(2026, 7, 15),
            date(2026, 10, 15),
        ],
        payments_per_year=4,
    )

    assert sum(flow.principal_amount for flow in cashflows) == 100
    assert sum(flow.principal_amount > 0 for flow in cashflows) == 1


def test_rejects_empty_payment_dates():
    with pytest.raises(ValueError, match="must not be empty"):
        generate_cashflows(100, 0.05, [], 1)


def test_rejects_unsorted_or_duplicate_dates():
    with pytest.raises(ValueError, match="strictly increasing"):
        generate_cashflows(
            100,
            0.05,
            [date(2026, 7, 15), date(2026, 7, 15)],
            2,
        )


def test_rejects_invalid_face_value():
    with pytest.raises(ValueError, match="face_value"):
        generate_cashflows(
            0,
            0.05,
            [date(2027, 1, 15)],
            1,
        )
