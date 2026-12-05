from datetime import date
import calendar


_SUPPORTED_FREQUENCIES = {
    1: 12,  # annual
    2: 6,   # semiannual
    4: 3,   # quarterly
}


def generate_schedule(
    issue_date: date,
    maturity_date: date,
    payments_per_year: int,
) -> list[date]:
    """Generate regular coupon dates, including maturity but excluding issue date."""
    if maturity_date <= issue_date:
        raise ValueError("maturity date must be after issue date")

    if payments_per_year not in _SUPPORTED_FREQUENCIES:
        raise ValueError(
            "payments_per_year must be 1 (annual), 2 (semiannual), or 4 (quarterly)"
        )

    months_per_period = _SUPPORTED_FREQUENCIES[payments_per_year]
    dates = []
    current = issue_date

    while True:
        next_date = _add_months(current, months_per_period)

        if next_date > maturity_date:
            raise ValueError(
                "irregular stub schedule is not supported"
            )

        dates.append(next_date)
        current = next_date

        if current == maturity_date:
            return dates


def _add_months(value: date, months: int) -> date:
    """Add calendar months, clipping the day to the target month's last day."""
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])

    return date(year, month, day)
