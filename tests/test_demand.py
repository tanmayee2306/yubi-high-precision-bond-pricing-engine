import pytest

from bond_pricing.demand import price_elasticity_of_demand


def test_negative_arc_elasticity_is_independent_of_observation_order():
    assert price_elasticity_of_demand(90, 120, 110, 80) == pytest.approx(-2)
    assert price_elasticity_of_demand(110, 80, 90, 120) == pytest.approx(-2)


def test_unchanged_quantity_has_zero_elasticity():
    assert price_elasticity_of_demand(90, 100, 110, 100) == 0


def test_rejects_equal_prices():
    with pytest.raises(ValueError, match="prices must differ"):
        price_elasticity_of_demand(100, 120, 100, 80)


def test_rejects_price_difference_that_rounds_to_zero():
    with pytest.raises(ValueError, match="price difference rounds to zero"):
        price_elasticity_of_demand(2**53 + 1, 120, float(2**53), 80)


@pytest.mark.parametrize("quantity_1, quantity_2, expected", [
    (100, 0, -10),
    (0, 100, 10),
])
def test_accepts_one_zero_quantity(quantity_1, quantity_2, expected):
    assert price_elasticity_of_demand(90, quantity_1, 110, quantity_2) == pytest.approx(
        expected
    )


@pytest.mark.parametrize("observations, error", [
    ((0, 120, 110, 80), "prices must be positive"),
    ((90, 120, -110, 80), "prices must be positive"),
    ((90, -120, 110, 80), "quantities must be nonnegative"),
    ((90, 120, 110, -80), "quantities must be nonnegative"),
    ((90, 0, 110, 0), "at least one quantity must be positive"),
    ((90, 120, float("inf"), 80), "must be finite"),
    ((90, float("nan"), 110, 80), "must be finite"),
])
def test_rejects_invalid_observations(observations, error):
    with pytest.raises(ValueError, match=error):
        price_elasticity_of_demand(*observations)
