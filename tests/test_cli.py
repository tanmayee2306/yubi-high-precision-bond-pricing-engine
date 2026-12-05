import json
from math import sqrt
import os
from pathlib import Path
import subprocess
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PATH = Path("data/sample_bond.json")
PRICING_OUTPUT = (
    "Dirty price per 100: 101.25195320346394\n"
    "Accrued interest per 100: 1.4917127071823204\n"
    "Clean price per 100: 99.76024049628163\n"
)
FIRST_OBSERVATION = {"clean_price_per_100": 90, "quantity_demanded": 120}
SECOND_OBSERVATION = {"clean_price_per_100": 110, "quantity_demanded": 80}


def run_cli(input_path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-B", "-m", "bond_pricing", str(input_path)],
        cwd=PROJECT_ROOT,
        env={**os.environ, "PYTHONPATH": str(PROJECT_ROOT / "src")},
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_prices_sample():
    result = run_cli(SAMPLE_PATH)

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert result.stdout == PRICING_OUTPUT


def test_cli_prices_independent_quarterly_bond(tmp_path):
    data = {
        "issue_date": "2026-01-15",
        "settlement_date": "2026-08-15",
        "maturity_date": "2027-01-15",
        "face_value": 1000,
        "annual_coupon_rate": 0.08,
        "payments_per_year": 4,
        "day_count_convention": "ACT/365F",
        "curve": {
            "dates": [
                "2026-01-15", "2026-08-01", "2026-08-29", "2026-10-15", "2027-01-15",
            ],
            "discount_factors": [1.0, 0.98, 0.96, 0.94, 0.91],
        },
        "demand_observations": [
            {"clean_price_per_100": 80, "quantity_demanded": 150},
            {"clean_price_per_100": 120, "quantity_demanded": 50},
        ],
    }
    input_path = tmp_path / "quarterly_bond.json"
    input_path.write_text(json.dumps(data), encoding="utf-8")
    with_demand = run_cli(input_path)

    del data["demand_observations"]
    input_path.write_text(json.dumps(data), encoding="utf-8")
    without_demand = run_cli(input_path)

    assert with_demand.returncode == 0, with_demand.stderr
    assert without_demand.returncode == 0, without_demand.stderr
    assert with_demand.stderr == without_demand.stderr == ""
    pricing, label, elasticity = with_demand.stdout.partition("Price elasticity of demand: ")
    assert pricing == without_demand.stdout
    assert label == "Price elasticity of demand: "

    # Settlement is midway between August 1 and August 29.
    settlement_factor = sqrt(0.98 * 0.96)
    # Only the October coupon and January coupon plus principal remain.
    expected_dirty = (20 * 0.94 + 1020 * 0.91) / settlement_factor / 10
    # July 15 to settlement is 31 days of a 92-day coupon period.
    expected_accrued = 20 * (31 / 365) / (92 / 365) / 10
    expected_clean = expected_dirty - expected_accrued
    expected_elasticity = ((50 - 150) / 100) / ((120 - 80) / 100)

    labels, values = zip(*(line.split(": ") for line in pricing.splitlines()))
    assert labels == (
        "Dirty price per 100",
        "Accrued interest per 100",
        "Clean price per 100",
    )
    assert tuple(map(float, values)) == pytest.approx(
        (expected_dirty, expected_accrued, expected_clean)
    )
    assert float(elasticity) == pytest.approx(expected_elasticity)


def run_cli_with_observations(tmp_path, observations):
    data = json.loads((PROJECT_ROOT / SAMPLE_PATH).read_text(encoding="utf-8"))
    data["demand_observations"] = observations
    input_path = tmp_path / "bond_with_demand.json"
    input_path.write_text(json.dumps(data), encoding="utf-8")
    return run_cli(input_path)


@pytest.mark.parametrize(("quantity", "expected"), [(80, -2), (0, -10), (120, 0)])
def test_cli_appends_demand_elasticity(tmp_path, quantity, expected):
    result = run_cli_with_observations(
        tmp_path, [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "quantity_demanded": quantity}]
    )

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    pricing, label, elasticity = result.stdout.partition("Price elasticity of demand: ")
    assert pricing == PRICING_OUTPUT
    assert label == "Price elasticity of demand: "
    assert float(elasticity) == pytest.approx(expected)


@pytest.mark.parametrize("observations", [
    None,
    {},
    [FIRST_OBSERVATION],
    [FIRST_OBSERVATION, SECOND_OBSERVATION, SECOND_OBSERVATION],
    [FIRST_OBSERVATION, []],
    [FIRST_OBSERVATION, {"clean_price_per_100": 110}],
    [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "extra": 1}],
    [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "clean_price_per_100": "110"}],
    [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "quantity_demanded": True}],
    [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "quantity_demanded": float("inf")}],
    [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "clean_price_per_100": 0}],
    [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "quantity_demanded": -1}],
    [FIRST_OBSERVATION, {**SECOND_OBSERVATION, "clean_price_per_100": 90}],
    [
        {**FIRST_OBSERVATION, "quantity_demanded": 0},
        {**SECOND_OBSERVATION, "quantity_demanded": 0},
    ],
    [
        {**FIRST_OBSERVATION, "clean_price_per_100": 2**53 + 1},
        {**SECOND_OBSERVATION, "clean_price_per_100": float(2**53)},
    ],
])
def test_cli_rejects_invalid_demand_without_printing_prices(tmp_path, observations):
    result = run_cli_with_observations(tmp_path, observations)

    assert result.returncode == 2
    assert result.stdout == ""
    assert "error:" in result.stderr


@pytest.mark.parametrize(
    ("contents", "error"),
    [
        ("{", "Expecting property name"),
        (json.dumps({}), "missing required field"),
        (
            json.dumps({
                "curve": {"dates": [], "discount_factors": []},
                "payments_per_year": True,
            }),
            "payments_per_year must be an integer",
        ),
    ],
)
def test_cli_rejects_invalid_input(tmp_path, contents, error):
    input_path = tmp_path / "invalid.json"
    input_path.write_text(contents, encoding="utf-8")

    result = run_cli(input_path)

    assert result.returncode == 2
    assert result.stdout == ""
    assert error in result.stderr


def test_cli_rejects_curve_ending_before_maturity(tmp_path):
    data = json.loads((PROJECT_ROOT / SAMPLE_PATH).read_text(encoding="utf-8"))
    data["curve"]["dates"].pop()
    data["curve"]["discount_factors"].pop()
    input_path = tmp_path / "short_curve.json"
    input_path.write_text(json.dumps(data), encoding="utf-8")

    result = run_cli(input_path)

    assert result.returncode == 2
    assert result.stdout == ""
    assert "target date is outside the curve range" in result.stderr


def test_cli_rejects_settlement_at_maturity(tmp_path):
    data = json.loads((PROJECT_ROOT / SAMPLE_PATH).read_text(encoding="utf-8"))
    data["settlement_date"] = data["maturity_date"]
    input_path = tmp_path / "settlement_at_maturity.json"
    input_path.write_text(json.dumps(data), encoding="utf-8")

    result = run_cli(input_path)

    assert result.returncode == 2
    assert result.stdout == ""
    assert "settlement date must be before maturity date" in result.stderr
