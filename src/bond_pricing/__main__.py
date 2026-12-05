import argparse
import json
from datetime import date
from math import isfinite
from pathlib import Path

from bond_pricing.demand import price_elasticity_of_demand
from bond_pricing.engine import BondPricingResult, price_fixed_rate_bond
from bond_pricing.market_data import DiscountCurve


def _parse_date(value: object, field: str) -> date:
    if isinstance(value, str):
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            pass
        else:
            if parsed.isoformat() == value:
                return parsed
    raise ValueError(f"{field} must be a date in YYYY-MM-DD format")


def _parse_number(value: object, field: str) -> float:
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError(f"{field} must be a finite number")
    return float(value)


def _demand_elasticity(observations: object) -> float:
    if not isinstance(observations, list) or len(observations) != 2:
        raise ValueError("demand_observations must be an array of exactly two objects")

    parsed = []
    for index, observation in enumerate(observations):
        field = f"demand_observations[{index}]"
        if not isinstance(observation, dict) or observation.keys() != {
            "clean_price_per_100", "quantity_demanded"
        }:
            raise ValueError(
                f"{field} must be an object with exactly clean_price_per_100 "
                "and quantity_demanded"
            )
        parsed.append((
            _parse_number(observation["clean_price_per_100"], f"{field}.clean_price_per_100"),
            _parse_number(observation["quantity_demanded"], f"{field}.quantity_demanded"),
        ))

    first, second = parsed
    return price_elasticity_of_demand(*first, *second)


def _price_bond(data: dict) -> BondPricingResult:
    curve = data["curve"]
    if not isinstance(curve, dict):
        raise ValueError("curve must be a JSON object")
    dates = curve["dates"]
    factors = curve["discount_factors"]
    if not isinstance(dates, list) or not isinstance(factors, list):
        raise ValueError("curve dates and discount_factors must be arrays")

    payments_per_year = data["payments_per_year"]
    if type(payments_per_year) is not int:
        raise ValueError("payments_per_year must be an integer")
    convention = data["day_count_convention"]
    if not isinstance(convention, str):
        raise ValueError("day_count_convention must be a string")

    return price_fixed_rate_bond(
        issue_date=_parse_date(data["issue_date"], "issue_date"),
        settlement_date=_parse_date(data["settlement_date"], "settlement_date"),
        maturity_date=_parse_date(data["maturity_date"], "maturity_date"),
        face_value=_parse_number(data["face_value"], "face_value"),
        annual_coupon_rate=_parse_number(data["annual_coupon_rate"], "annual_coupon_rate"),
        payments_per_year=payments_per_year,
        day_count_convention=convention,
        curve=DiscountCurve(
            dates=tuple(_parse_date(value, "curve date") for value in dates),
            discount_factors=tuple(
                _parse_number(value, "discount factor") for value in factors
            ),
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python -m bond_pricing", description="Price a fixed-rate bond from JSON."
    )
    parser.add_argument("input", type=Path, help="path to the bond and discount curve JSON")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("input must be a JSON object")
        elasticity = None
        if "demand_observations" in data:
            elasticity = _demand_elasticity(data["demand_observations"])
        result = _price_bond(data)
    except KeyError as error:
        parser.error(f"missing required field {error}")
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))

    print(f"Dirty price per 100: {result.dirty_price}")
    print(f"Accrued interest per 100: {result.accrued_interest}")
    print(f"Clean price per 100: {result.clean_price}")
    if elasticity is not None:
        print(f"Price elasticity of demand: {elasticity}")


if __name__ == "__main__":
    main()
