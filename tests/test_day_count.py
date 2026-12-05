from datetime import date

import pytest

from bond_pricing.day_count import year_fraction


def test_act_360():
    assert year_fraction(date(2026, 1, 1), date(2026, 7, 1), "ACT/360") == 181 / 360


def test_act_365f():
    assert year_fraction(date(2026, 1, 1), date(2027, 1, 1), "ACT/365F") == 365 / 365


def test_act_act_isda_across_leap_year():
    # 2024 has 366 days; 2025 has 365 days.
    expected = 1 + 1 / 365
    actual = year_fraction(date(2024, 1, 1), date(2025, 1, 2), "ACT/ACT ISDA")
    assert actual == pytest.approx(expected)


def test_30e_360():
    actual = year_fraction(date(2026, 1, 30), date(2026, 2, 28), "30E/360")
    assert actual == 28 / 360


def test_rejects_end_date_before_start_date():
    with pytest.raises(ValueError, match="on or after"):
        year_fraction(date(2026, 2, 1), date(2026, 1, 1), "ACT/360")


def test_rejects_unsupported_convention():
    with pytest.raises(ValueError, match="Unsupported"):
        year_fraction(date(2026, 1, 1), date(2027, 1, 1), "ACT/365")
