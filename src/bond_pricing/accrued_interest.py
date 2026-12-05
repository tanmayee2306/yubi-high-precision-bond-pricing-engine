from datetime import date

from bond_pricing.day_count import year_fraction


def accrued_interest_per_100(
    settlement_date: date,
    issue_date: date,
    payment_dates: list[date],
    face_value: float,
    annual_coupon_rate: float,
    payments_per_year: int,
    day_count_convention: str,
) -> float:
    """Calculate accrued interest per 100 face value for a regular coupon period."""
    if face_value <= 0:
        raise ValueError("face_value must be positive")

    if annual_coupon_rate < 0:
        raise ValueError("annual_coupon_rate must be non-negative")

    if payments_per_year not in (1, 2, 4):
        raise ValueError("payments_per_year must be 1, 2, or 4")

    if not payment_dates:
        raise ValueError("payment_dates must not be empty")

    if any(
        later <= earlier
        for earlier, later in zip(payment_dates, payment_dates[1:])
    ):
        raise ValueError("payment_dates must be strictly increasing")

    if payment_dates[0] <= issue_date:
        raise ValueError("payment dates must be after issue date")

    if settlement_date < issue_date or settlement_date >= payment_dates[-1]:
        raise ValueError("settlement must be on or after issue date and before maturity")

    previous_coupon_date = issue_date
    next_coupon_date = None

    for payment_date in payment_dates:
        if settlement_date < payment_date:
            next_coupon_date = payment_date
            break
        previous_coupon_date = payment_date

    if next_coupon_date is None:
        raise ValueError("could not find next coupon date")

    elapsed_fraction = year_fraction(
        previous_coupon_date,
        settlement_date,
        day_count_convention,
    )
    full_period_fraction = year_fraction(
        previous_coupon_date,
        next_coupon_date,
        day_count_convention,
    )

    if full_period_fraction <= 0:
        raise ValueError("coupon period must have positive year fraction")

    coupon_amount = face_value * annual_coupon_rate / payments_per_year
    accrued = coupon_amount * elapsed_fraction / full_period_fraction

    return accrued / face_value * 100.0
