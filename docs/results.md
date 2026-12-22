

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
