from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class CashFlow:
    payment_date: date
    coupon_amount: float
    principal_amount: float

    @property
    def total_amount(self) -> float:
        return self.coupon_amount + self.principal_amount


def generate_cashflows(
    face_value: float,
    annual_coupon_rate: float,
    payment_dates: list[date],
    payments_per_year: int,
) -> list[CashFlow]:
    """Create coupon cash flows and repay principal on the final payment date."""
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

    coupon_amount = face_value * annual_coupon_rate / payments_per_year

    cashflows = []
    for index, payment_date in enumerate(payment_dates):
        principal_amount = face_value if index == len(payment_dates) - 1 else 0.0

        cashflows.append(
            CashFlow(
                payment_date=payment_date,
                coupon_amount=coupon_amount,
                principal_amount=principal_amount,
            )
        )

    return cashflows
