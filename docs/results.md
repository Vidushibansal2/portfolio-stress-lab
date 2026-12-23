# Results

What we found, with the data and dates behind each number. Formulas are in methodology.md, and the reasons for each choice are in decisions.md.

## R1. Treasury returns built from yields match a real bond fund

**Question:** Can bond returns built from yields be trusted for periods before bond ETFs existed?

**Test:** Compare them with IEF, a 7-10 year Treasury ETF, from August 2002 to November 2026 (292 months).

| | No roll-down | Straight line | Curve (used) | IEF |
|---|---|---|---|---|
| Average annual return | 3.16% | 3.92% | 3.62% | 3.61% |
| Annual volatility | 7.57% | 7.59% | 7.59% | 6.66% |
| Correlation with IEF | 0.99 | 0.99 | 0.99 | - |

**Finding:** Yes. The series moves almost exactly with IEF. Leaving out roll-down understates the average return, and estimating it with a straight line overstates it.

**Remaining gap:** The near-identical average is partly luck. IEF charges a fee of about 0.15% a year and holds slightly shorter bonds, so our series should come out a little higher. It is also more volatile, because its bond is longer.

**Code:** `src/bonds.py` and Check 6 in `notebooks/01_data_check.ipynb`.

## R2. Risk-free rate from T-bill yields matches a real T-bill fund

**Question:** Excess returns and Sharpe ratios need a monthly risk-free rate, but the Fed publishes T-bill yields as annual rates. Does our conversion work?

**Test:** Compare it with BIL, an ETF holding 1-3 month T-bills, from June 2007 to November 2026 (234 months).

| | From yields | BIL |
|---|---|---|
| Average annual return | 1.56% | 1.41% |
| Correlation with BIL | 0.96 | - |

**Finding:** Yes. The two move together, and ours is 0.15 percentage points a year higher.

**Remaining gap:** BIL's fee is about that size. BIL also holds shorter bills, which may be why the correlation isn't higher. Neither has been tested separately.

**Limit:** The 3-month yield starts in September 1981, so it misses the 1970s. The main risk-free rate will come from Ken French's data library, which starts in 1926. This one is the cross-check.

**Code:** `src/cash.py` and Check 7 in `notebooks/01_data_check.ipynb`.
