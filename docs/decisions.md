# Decisions log

Why the project is built the way it is. Each decision says what we chose and why. Limitations are listed separately.

## Decisions

### D1. Two data layers
Investable ETFs (Yahoo Finance) for recent history and implementable portfolios; long-history series (Federal Reserve, Ken French) for older crises the ETFs don't cover.

### D2. Adjusted prices
Prices are adjusted for dividends and splits (auto_adjust=True), so returns include income. Without this, bond and dividend-paying ETFs would look like steady losers.

### D3. Month-end prices
Returns are monthly, using the last price of each month. Averaging prices within a month would smooth returns and create false autocorrelation (Working, 1960).

### D4. Simple returns
r_t = P_t / P_{t-1} - 1.

### D5. No filling of missing prices
Missing prices stay missing (fill_method=None). Filling them would create fake 0% returns, which understate volatility and correlation.

### D6. Incomplete months are dropped
If the latest month is still in progress, it is removed so a partial month isn't treated as a full one.

### D7. Only fully empty rows are dropped
Rows are removed only if every asset is missing (dropna(how="all")), so assets with shorter histories keep their data.

### D8. Long-history bond returns are built from yields
**Decision:** For periods before bond ETFs existed, monthly Treasury returns are constructed from daily constant-maturity yields in the Federal Reserve's H.15 release (10-year series RIFLGFCY10_N.B, the same data FRED publishes as DGS10), taking the last available value of each month. The same file provides other maturities, including the 3-month T-bill.

**Why:** Bond ETFs only start around 2002 to 2007, but our stress scenarios include the 1970s and early 1980s. Daily yields are available from 1962. We use daily data and take month-end values ourselves rather than the Fed's monthly averages, consistent with D3.

**Note:** FRED's website blocked automated downloads during development, so the H.15 CSV is downloaded manually into data/ (not committed). The Fed plans to retire this download on 31 March 2027, so the FRED API (with a free key) will become the main route.

### D9. Bonds are repriced exactly, not with the duration shortcut
**Decision:** Each month we assume a new 10-year par bond is bought at last month's yield (so its coupon equals that yield), then repriced from its cash flows at this month's yield with one month less to maturity. Total return = one month of coupon income + price change.

**Why:** Duration is a linear approximation of a convex price-yield relationship. It is accurate for small moves but overstates losses and understates gains when yields move a lot, which is exactly the kind of month stress tests focus on (1979-1981, March 2020, 2022). A duration-based version is kept in the code as a cross-check.

**Evidence:** In 1979-1981 the duration shortcut understated the exact monthly return in almost every month: it overstated losses (February 1980: -8.52% vs -7.89% exact) and understated gains (April 1980: +11.56% vs +12.35% exact). Gaps were close to zero in calm months and reached 0.5 to 0.8 percentage points in the largest yield moves, including October 1979 and November 2008.

**Roll-down:** The first version repriced the aged bond at the full 10-year yield, which ignored roll-down and averaged 3.16% a year against 3.61% for IEF (August 2002 to November 2026). The second used a straight line between the 7-year and 10-year yields and averaged 3.92%. The yield curve flattens towards 10 years (from 1973 to 2018 it rose 0.12 points per year of maturity between 5 and 7 years, but 0.06 between 7 and 10), so the line overstated the effect. We now fit a curve through the 5, 7 and 10-year yields, which averages 3.62%. For 1973 to 2018 it gives 7.43%, against 7.26% for CRSP as reported by Swinkels (2019), so the size of the effect is still uncertain. The 7-year series starts in July 1969, so earlier months are not covered.

### D10. Literature is documented before the code that depends on it
**Decision:** Each paper gets an entry in docs/literature.md (summary, key result, how we use it, limits) before we build on it.

**Why:** So every modeling assumption can be traced to a source, and readers can see where our setup differs from the original papers.

## Limitations

### L1. Short histories
Many ETFs start around 2007, so they miss earlier crises.

### L2. Survivorship
The universe uses ETFs that exist today; funds that closed are not included.

### L3. ETFs are not indices
ETF returns include fees and tracking error.

### L4. Yahoo Finance data
Free data is fine for research but not a professional-grade source.

### L5. Yield-based bond returns are an approximation
- Assumes a bond bought at par each month and rolled into a new 10-year bond every month; real funds hold a mix of bonds, most not at par.
- Constant-maturity yields are interpolated from a yield curve, not the yield of one traded bond.
- Ignores transaction costs and fund fees.
- Some long Treasuries issued before 1985 were callable; we treat all as non-callable.
- The price formula allows a fractional number of coupon periods, a small simplification for mid-period pricing.



