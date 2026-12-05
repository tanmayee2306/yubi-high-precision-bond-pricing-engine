# High-Precision Bond Pricing Engine

A deterministic bond-pricing engine for regular fixed-rate bullet bonds. It generates coupon payment schedules, calculates cash flows, discounts them using a dated discount curve, and reports dirty price, accrued interest, and clean price.

## Current scope

- Fixed-rate bullet bonds
- Annual, semiannual, and quarterly coupon schedules
- ACT/360, ACT/365F, ACT/ACT ISDA, and 30E/360 day-count conventions
- Dated discount factors with log-linear interpolation
- Dirty price, accrued interest, and clean price per 100 face value
- Regular schedules only; irregular stubs are rejected

## Project structure

```text
src/bond_pricing/   Pricing engine modules
tests/              Automated tests
data/               Input data
README.md           Project overview and instructions
SUBMISSION.md       Submission report
pyproject.toml      Project configuration and pinned development dependency
```

## Setup

Use Python 3.10 or later. From the project root, create a virtual environment and install the project with its test dependency.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -c constraints-dev.txt -e ".[dev]"
```

## Run the sample

From the project root, run this single PowerShell invocation with Python 3.10 or later and access to the configured package index.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed' }

    $venvPython = '.\.venv\Scripts\python.exe'
    & $venvPython -m pip install -c constraints-dev.txt -e ".[dev]"
    if ($LASTEXITCODE -ne 0) { throw 'Package build or install failed' }

    & $venvPython -m bond_pricing data/sample_bond.json
    if ($LASTEXITCODE -ne 0) { throw 'Sample pricing failed' }
}
```

A fresh Windows build 26200 setup-and-sample run with Python 3.10.0 completed in 23.11 seconds using an equivalent sequence. The exact README invocation was not timed.

The command prints dirty price, accrued interest, and clean price per 100 face value.

The input is a UTF-8 JSON object. See [sample_bond.json](data/sample_bond.json) for a complete example.

| Field | Format |
| --- | --- |
| `issue_date`, `settlement_date`, `maturity_date` | Date strings in `YYYY-MM-DD` format |
| `face_value` | Positive number |
| `annual_coupon_rate` | Nonnegative decimal rate, such as `0.06` for 6% |
| `payments_per_year` | Integer `1`, `2`, or `4` |
| `day_count_convention` | `ACT/360`, `ACT/365F`, `ACT/ACT ISDA`, or `30E/360` |
| `curve.dates` | Array of at least two strictly increasing date strings in `YYYY-MM-DD` format |
| `curve.discount_factors` | Array with one finite, strictly positive number per curve date, in the same order |

## Run tests

```powershell
python -m pytest
```

The test suite contains 80 tests. The latest recorded run passed all 80 in 4.86 seconds.

## Pricing conventions

- The discount curve supplies discount factors at specified dates.
- Between curve dates, interpolate linearly in the logarithm of the discount factors.
- Dates outside the curve range are rejected. The curve does not extrapolate.
- Dirty price, accrued interest, and clean price are reported per 100 face value.

## Price elasticity of demand

The model assumes two observations for the same bond that are comparable apart from price. Each observation supplies a clean price per 100 face value (`P`) and a quantity demanded (`Q`). Pass the observations as `price_elasticity_of_demand(P1, Q1, P2, Q2)` from `bond_pricing.demand`.

To calculate elasticity from the CLI, add this optional top-level field to a copy of the bond JSON and run `python -m bond_pricing <input-file>` with that file.

```json
{
  "demand_observations": [
    {"clean_price_per_100": 90, "quantity_demanded": 120},
    {"clean_price_per_100": 110, "quantity_demanded": 80}
  ]
}
```

The array must contain exactly two objects, each with exactly the two fields shown. Both values must be finite JSON numbers. Prices must be positive and must produce a nonzero floating-point price change. Quantities must be nonnegative, and at least one must be positive. The caller is responsible for supplying comparable observations for the same bond and using the same quantity units.

Valid observations add a fourth line labeled `Price elasticity of demand`. The example has elasticity −2. Omitting the field gives the standard three pricing lines. Invalid observations produce an error before any pricing output is printed.

The function returns signed midpoint (arc) elasticity.

```text
((Q2 - Q1) / ((Q1 + Q2) / 2)) / ((P2 - P1) / ((P1 + P2) / 2))
```

Prices must be finite, positive, and distinct. Quantities must be finite and nonnegative, with at least one positive quantity. If exactly one quantity is zero, the midpoint quantity is positive and the signed quantity change is either +200% or −200%. A negative elasticity means quantity demanded fell as price rose.
