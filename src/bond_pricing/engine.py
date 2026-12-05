from dataclasses import dataclass
from datetime import date

from bond_pricing.accrued_interest import accrued_interest_per_100
from bond_pricing.cashflows import generate_cashflows
from bond_pricing.market_data import DiscountCurve
from bond_pricing.pricing import clean_price_per_100, dirty_price_per_100
from bond_pricing.schedule import generate_schedule


@dataclass(frozen=True)
class BondPricingResult:
    payment_dates: tuple[date, ...]
    dirty_price: float
    accrued_interest: float
    clean_price: float


def price_fixed_rate_bond(
    issue_date: date,
    settlement_date: date,
    maturity_date: date,
    face_value: float,
    annual_coupon_rate: float,
    payments_per_year: int,
    day_count_convention: str,
    curve: DiscountCurve,
) -> BondPricingResult:
    """Price a regular fixed-rate bullet bond and return prices per 100 face."""
    if settlement_date < issue_date:
        raise ValueError("settlement date must be on or after issue date")

    if settlement_date >= maturity_date:
        raise ValueError("settlement date must be before maturity date")

    payment_dates = generate_schedule(
        issue_date=issue_date,
        maturity_date=maturity_date,
        payments_per_year=payments_per_year,
    )

    cashflows = generate_cashflows(
        face_value=face_value,
        annual_coupon_rate=annual_coupon_rate,
        payment_dates=payment_dates,
        payments_per_year=payments_per_year,
    )
    remaining_cashflows = [
        flow for flow in cashflows if flow.payment_date > settlement_date
    ]

    dirty_price = dirty_price_per_100(
        settlement_date=settlement_date,
        face_value=face_value,
        cashflows=remaining_cashflows,
        curve=curve,
    )

    accrued_interest = accrued_interest_per_100(
        settlement_date=settlement_date,
        issue_date=issue_date,
        payment_dates=payment_dates,
        face_value=face_value,
        annual_coupon_rate=annual_coupon_rate,
        payments_per_year=payments_per_year,
        day_count_convention=day_count_convention,
    )

    clean_price = clean_price_per_100(
        dirty_price=dirty_price,
        accrued_interest=accrued_interest,
    )

    return BondPricingResult(
        payment_dates=tuple(payment_dates),
        dirty_price=dirty_price,
        accrued_interest=accrued_interest,
        clean_price=clean_price,
    )
