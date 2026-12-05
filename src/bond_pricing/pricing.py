from datetime import date

from bond_pricing.cashflows import CashFlow
from bond_pricing.market_data import DiscountCurve


def dirty_price_per_100(
    settlement_date: date,
    face_value: float,
    cashflows: list[CashFlow],
    curve: DiscountCurve,
) -> float:
    """Present value of remaining cash flows, quoted per 100 face value."""
    if face_value <= 0:
        raise ValueError("face_value must be positive")

    if not cashflows:
        raise ValueError("cashflows must not be empty")

    if any(flow.payment_date <= settlement_date for flow in cashflows):
        raise ValueError("all cash flows must occur after settlement")

    settlement_df = curve.discount_factor(settlement_date)

    present_value = 0.0
    for flow in cashflows:
        payment_df = curve.discount_factor(flow.payment_date)
        relative_df = payment_df / settlement_df
        present_value += flow.total_amount * relative_df

    return present_value / face_value * 100.0


def clean_price_per_100(
    dirty_price: float,
    accrued_interest: float,
) -> float:
    """Calculate clean price from dirty price and accrued interest per 100."""
    if accrued_interest < 0:
        raise ValueError("accrued_interest must be non-negative")

    return dirty_price - accrued_interest
