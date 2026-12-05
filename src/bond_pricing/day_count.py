from datetime import date


def year_fraction(start: date, end: date, convention: str) -> float:
    """Return the year fraction between two dates for a supported convention."""
    if end < start:
        raise ValueError("end date must be on or after start date")

    if convention == "ACT/360":
        return (end - start).days / 360.0

    if convention == "ACT/365F":
        return (end - start).days / 365.0

    if convention == "ACT/ACT ISDA":
        return _act_act_isda(start, end)

    if convention == "30E/360":
        start_day = min(start.day, 30)
        end_day = min(end.day, 30)

        days = (
            360 * (end.year - start.year)
            + 30 * (end.month - start.month)
            + (end_day - start_day)
        )
        return days / 360.0

    raise ValueError(f"Unsupported day-count convention: {convention}")


def _act_act_isda(start: date, end: date) -> float:
    """ACT/ACT ISDA: split the interval at calendar-year boundaries."""
    total = 0.0
    current = start

    while current < end:
        next_year = date(current.year + 1, 1, 1)
        segment_end = min(end, next_year)
        days_in_year = 366 if _is_leap_year(current.year) else 365

        total += (segment_end - current).days / days_in_year
        current = segment_end

    return total


def _is_leap_year(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
