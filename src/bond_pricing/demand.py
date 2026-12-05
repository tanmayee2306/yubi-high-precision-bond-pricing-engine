from math import isfinite


def price_elasticity_of_demand(
    clean_price_1: float,
    quantity_1: float,
    clean_price_2: float,
    quantity_2: float,
) -> float:
    """Return signed midpoint elasticity for two comparable bond observations.

    Prices are clean prices per 100 face value. One quantity may be zero.
    """
    if not all(isfinite(value) for value in (
        clean_price_1, quantity_1, clean_price_2, quantity_2
    )):
        raise ValueError("prices and quantities must be finite")
    if clean_price_1 <= 0 or clean_price_2 <= 0:
        raise ValueError("clean prices must be positive")
    if quantity_1 < 0 or quantity_2 < 0:
        raise ValueError("quantities must be nonnegative")
    if quantity_1 == quantity_2 == 0:
        raise ValueError("at least one quantity must be positive")
    if clean_price_1 == clean_price_2:
        raise ValueError("clean prices must differ")

    price_scale = max(clean_price_1, clean_price_2)
    quantity_scale = max(quantity_1, quantity_2)
    # Scale each pair to avoid overflow in its sum. The midpoint factors cancel.
    price_change = ((clean_price_2 - clean_price_1) / price_scale) / (
        clean_price_1 / price_scale + clean_price_2 / price_scale
    )
    if price_change == 0:
        raise ValueError("clean price difference rounds to zero in floating-point arithmetic")
    quantity_change = ((quantity_2 - quantity_1) / quantity_scale) / (
        quantity_1 / quantity_scale + quantity_2 / quantity_scale
    )
    return quantity_change / price_change
