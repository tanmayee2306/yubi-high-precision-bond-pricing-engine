**Problem Number & Title:** Problem 1 — High-Precision Bond Pricing Engine  
**Candidate Name:** Chepuri Tanmayee  
**Institution & Roll Identifier:** Vellore Institute of Technology, Andhra Pradesh (VIT-AP) University | 23BCE9146  
**GitHub Repository Link:** https://github.com/tanmayee2306/yubi-high-precision-bond-pricing-engine  
**Target Commit Hash:** 3015714f3526d2438402e977445b73e95e2eeea6

## 1. Problem Definition

Problem 1 calls for deterministic, high-throughput bond pricing from market data and term-sheet conventions, and demand elasticity. Given bond terms, a settlement date, and dated discount factors, the engine values future coupons and principal and reports dirty price, accrued interest, and clean price per 100 face value. The project uses signed midpoint elasticity for two comparable observations of clean price and quantity demanded for the same bond. The assignment leaves the calculation method open.

## 2. Approach, Use Case, and Tradeoffs

1. Provide a JSON file with bond terms and a dated discount curve. Include two comparable demand observations if elasticity is needed.
2. After setup, run `python -m bond_pricing <input-file>`. Example: `data/sample_bond.json`.
3. Read dirty price, accrued interest, and clean price per 100 face value, plus elasticity if requested.

The scope covers regular fixed-rate bullet bonds with annual, semiannual, or quarterly coupons and ACT/360, ACT/365F, ACT/ACT ISDA, or 30E/360 day counts. Regular periods simplify verification but exclude irregular stubs. Supplying the curve gives the caller control over market inputs and responsibility for covering settlement and every remaining payment date.

## 3. User Interface Design

The text-only CLI prints labeled results and adds a fourth line when valid demand observations are supplied. Use comparable observations and consistent quantity units. Invalid input exits with code 2 and writes an error to standard error before printing any prices.

## 4. Architecture, Math, Data Structures, and Algorithms

Calendar-month steps generate coupon dates. Coupons equal face value times annual rate divided by payments per year. Only maturity includes principal. Parallel tuples pair dates and factors by index. Linear scans suit three-node curves and cost more as curves grow. Dates must increase strictly and factors must be finite and strictly positive. Linear search finds exact or bracketing nodes, with log-linear interpolation between nodes by elapsed calendar days. Dirty price per 100 discounts future flows using payment-to-settlement factor ratios. Accrued interest per 100 prorates a coupon by elapsed/full-period day-count fractions. Clean price subtracts accrued interest from dirty price. A separate function divides the midpoint percentage change in quantity by that in clean price.

## 5. Invariants, Concurrency & Edge Conditions

Principal is paid exactly once at maturity. Settlement tests verify that paid coupons are excluded while the full schedule is retained for accrual. Settlement on an intermediate coupon date excludes that coupon and yields zero accrued interest. Tests cover leap-year ACT/ACT ISDA, invalid date ordering, irregular stubs, rejection of zero, NaN, and positive infinity, out-of-range queries, and invalid demand input, including equal prices and price differences that round to zero. The CLI runs synchronously, with no established concurrency guarantees or latency bounds.

## 6. Empirical Benchmarks & Performance Metrics

Windows build 26200, Python 3.10.0, 12th Gen Intel Core i5-1235U. Both used the bundled sample inputs, with curve densification as specified. After 100 warm-ups (per curve for densification), five alternating batches used `time.perf_counter()`. Setup and checks were untimed. Only each batch's final valuation was checked against the reference.

Three nodes, 1,000/10,000 calls: medians **0.0094887/0.1071960 s**, **105,389/93,287 valuations/s**, **11.30×** elapsed.

Fixed 10,000 calls, 3/30 nodes: inserted 13/14 whole-day nodes per interval, rounding equally spaced offsets down, using log-linear factors. Schedule, inserted-node lookup, and prices agreed within **1e-12** relative/absolute tolerance (schedule exact). Medians **0.1084410/0.1218522 s**, **92,216/82,067 valuations/s**, **1.124×** elapsed. Separate profiling: lookup **0.027728/0.036413 s** (**12.07%/14.91%**), insufficient to establish the dominant bottleneck.

Single CLI reference **0.146 s**. Fresh venv, constrained editable installation, and sample completed in **23.11 s** on Windows build 26200/Python 3.10.0. Separate test run: **80 tests passed in 4.86 seconds**.

## 7. Trade-Off Analysis & Scalability Limits

Tenfold call volume took **11.30×** median time with the same curve. At 10,000 calls, 30 versus 3 nodes took **1.124×** as long. Profiling did not establish the dominant bottleneck. Schedule storage grows linearly with payments. Linear curve scans cost O((F+1)N) worst-case for F future flows and N nodes. Proposed binary search reduces lookup to O(log N). Proposed in-process batching would reuse curves and avoid per-bond CLI startup.

## 8. AI Assistance Audit Log (Mandatory)

ChatGPT and OpenAI Codex (GPT-6.2-Sol) assisted with implementation, code review, debugging, and documentation. During review of the demand-elasticity calculation, an AI-generated implementation assumed that distinct numeric prices would produce a nonzero difference. However, `2**53 + 1` and `float(2**53)` compare as distinct, while subtracting them rounds to zero because of mixed integer–float precision. This caused division by zero. The fix rejects a computed price change that rounds to zero; a regression test confirms this edge case is rejected with ValueError, preventing division by zero.
