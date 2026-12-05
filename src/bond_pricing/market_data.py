from dataclasses import dataclass
from datetime import date
from math import exp, isfinite, log


@dataclass(frozen=True)
class DiscountCurve:
    """Dated discount factors with log-linear interpolation."""

    dates: tuple[date, ...]
    discount_factors: tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.dates) < 2:
            raise ValueError("curve must contain at least two dated points")

        if len(self.dates) != len(self.discount_factors):
            raise ValueError("dates and discount_factors must have equal length")

        if any(
            later <= earlier
            for earlier, later in zip(self.dates, self.dates[1:])
        ):
            raise ValueError("curve dates must be strictly increasing")

        if any(
            not isfinite(factor) or factor <= 0
            for factor in self.discount_factors
        ):
            raise ValueError("discount factors must be finite and positive")

    def discount_factor(self, target_date: date) -> float:
        """Return the discount factor at target_date; no extrapolation."""
        if target_date < self.dates[0] or target_date > self.dates[-1]:
            raise ValueError("target date is outside the curve range")

        for index, node_date in enumerate(self.dates):
            if target_date == node_date:
                return self.discount_factors[index]

            if target_date < node_date:
                left_date = self.dates[index - 1]
                right_date = node_date
                left_df = self.discount_factors[index - 1]
                right_df = self.discount_factors[index]

                total_days = (right_date - left_date).days
                elapsed_days = (target_date - left_date).days
                weight = elapsed_days / total_days

                log_df = log(left_df) + weight * (log(right_df) - log(left_df))
                return exp(log_df)

        # The range check above and the loop should make this unreachable.
        raise RuntimeError("could not interpolate discount factor")
