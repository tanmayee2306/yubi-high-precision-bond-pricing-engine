from datetime import date

import pytest

from bond_pricing.schedule import generate_schedule


def test_annual_schedule():
    actual = generate_schedule(
        date(2026, 1, 15),
        date(2029, 1, 15),
        payments_per_year=1,
    )

    assert actual == [
        date(2027, 1, 15),
        date(2028, 1, 15),
        date(2029, 1, 15),
    ]


def test_semiannual_schedule():
    actual = generate_schedule(
        date(2026, 1, 15),
        date(2027, 1, 15),
        payments_per_year=2,
    )

    assert actual == [
        date(2026, 7, 15),
        date(2027, 1, 15),
    ]


def test_quarterly_schedule():
    actual = generate_schedule(
        date(2026, 1, 15),
        date(2026, 10, 15),
        payments_per_year=4,
    )

    assert actual == [
        date(2026, 4, 15),
        date(2026, 7, 15),
        date(2026, 10, 15),
    ]


def test_rejects_irregular_stub():
    with pytest.raises(ValueError, match="stub"):
        generate_schedule(
            date(2026, 1, 15),
            date(2027, 2, 15),
            payments_per_year=2,
        )


def test_rejects_unsupported_frequency():
    with pytest.raises(ValueError, match="payments_per_year"):
        generate_schedule(
            date(2026, 1, 15),
            date(2027, 1, 15),
            payments_per_year=3,
        )


def test_rejects_maturity_before_issue():
    with pytest.raises(ValueError, match="maturity date"):
        generate_schedule(
            date(2027, 1, 15),
            date(2026, 1, 15),
            payments_per_year=1,
        )
