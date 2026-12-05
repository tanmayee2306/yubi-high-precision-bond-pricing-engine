import pytest

from bond_pricing.pricing import clean_price_per_100


def test_clean_price_is_dirty_price_minus_accrued_interest():
    assert clean_price_per_100(102.4, 1.2) == pytest.approx(101.2)


def test_clean_price_when_accrued_interest_is_zero():
    assert clean_price_per_100(100.5, 0.0) == pytest.approx(100.5)


def test_rejects_negative_accrued_interest():
    with pytest.raises(ValueError, match="non-negative"):
        clean_price_per_100(100.5, -0.1)
