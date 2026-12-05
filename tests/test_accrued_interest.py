from datetime import date

import pytest

from bond_pricing.accrued_interest import accrued_interest_per_100


def test_accrued_interest_at_issue_date_is_zero():
    actual = accrued_interest_per_100(
        settlement_date=date(2026, 1, 15),
        issue_date=date(2026, 1, 15),
        payment_dates=[date(2026, 7, 15), date(2027, 1, 15)],
        face_value=100,
        annual_coupon_rate=0.06,
        payments_per_year=2,
        day_count_convention="ACT/ACT ISDA",
    )

    assert actual == pytest.approx(0.0)


def test_accrued_interest_midway_through_regular_period():
    actual = accrued_interest_per_100(
        settlement_date=date(2026, 4, 15),
        issue_date=date(2026, 1, 15),
        payment_dates=[date(2026, 7, 15), date(2027, 1, 15)],
        face_value=100,
        annual_coupon_rate=0.06,
        payments_per_year=2,
        day_count_convention="ACT/ACT ISDA",
    )

    # Half of the 3.00 semiannual coupon has accrued.
    assert actual == pytest.approx(1.5, abs=0.02)


def test_rejects_settlement_on_or_after_maturity():
    with pytest.raises(ValueError, match="before maturity"):
        accrued_interest_per_100(
            settlement_date=date(2027, 1, 15),
            issue_date=date(2026, 1, 15),
            payment_dates=[date(2026, 7, 15), date(2027, 1, 15)],
            face_value=100,
            annual_coupon_rate=0.06,
            payments_per_year=2,
            day_count_convention="ACT/ACT ISDA",
        )


def test_rejects_unsupported_day_count():
    with pytest.raises(ValueError, match="Unsupported"):
        accrued_interest_per_100(
            settlement_date=date(2026, 4, 15),
            issue_date=date(2026, 1, 15),
            payment_dates=[date(2026, 7, 15), date(2027, 1, 15)],
            face_value=100,
            annual_coupon_rate=0.06,
            payments_per_year=2,
            day_count_convention="ACT/365",
        )
