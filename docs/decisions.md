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

**Evidence:** The largest differences occur in the most volatile months. In February 1980 the duration estimate was -8.52%, against -7.89% with full repricing. In April 1980 it was +11.56%, against +12.35%. In calm months the two methods are nearly identical.

### D10. Literature is documented before the code that depends on it
**Decision:** Each paper gets an entry in docs/literature.md (summary, key result, how we use it, limits) before we build on it.

**Why:** So every modeling assumption can be traced to a source, and readers can see where our setup differs from the original papers.

### D11. The risk-free rate is time-varying and based on Treasury bills
**Decision:** Excess returns are calculated with the Treasury bill return for the same month, not with a single average rate.

**Why:** Treasury bill yields ranged from about 15% in 1981 to near zero in the 2010s. A constant rate would overstate excess returns when rates were high and understate them when rates were low.

**Note:** The Federal Reserve's 3-month series begins in September 1981 and does not cover the 1970s. A longer series from Ken French's data library is the main source, and this one is a cross-check.

### D12. Roll-down is estimated from a fitted yield curve
**Decision:** The bond is repriced at a yield for 9 years and 11 months, estimated from a curve through the 5-, 7- and 10-year yields.

**Alternatives considered:** Repricing at the 10-year yield ignores roll-down and understates returns relative to IEF. Linear interpolation between the 7- and 10-year yields overstates roll-down, because the yield curve typically flattens as maturity approaches 10 years.

**Evidence:** From August 2002 to November 2026, average annual returns were 3.16% without roll-down, 3.92% with linear interpolation and 3.62% with the fitted curve, against 3.61% for IEF. From 1973 to 2018, the fitted curve gives 7.43%, against 7.26% for the CRSP series reported by Swinkels (2019).

**Limitation:** The size of roll-down is an estimate. The 7-year yield begins in July 1969, so earlier months are not covered.

### D13. Crisis months are defined by a VIX percentile
**Decision:** The daily VIX is averaged by month. Months above the 90th percentile of the sample, which begins in January 1990, are classified as crisis months and all others as calm. The analysis is repeated at the 95th and 80th percentiles.

**Why:** A percentile fixes the number of crisis months in advance and can be applied to any stress measure, including the returns-based measure needed for the 1970s. A fixed level such as 30 is a market convention specific to the VIX, and the number of months above it is not known in advance. The 90th percentile gives about 44 crisis months, enough to estimate correlations while keeping the group unusual. The 80th percentile tests whether relevant months were left out, and the 95th whether milder months dilute the result. The rule was set before the VIX data was examined.

**Limitation:** Months close to the threshold are classified differently despite similar conditions. The threshold uses the full sample, so it is suitable for historical analysis but would introduce look-ahead bias in a backtest. The VIX does not cover the 1970s.

### D14. The optimizer maximizes CAGR at the volatility of 60/40
**Decision:** Portfolios maximize CAGR, with volatility no higher than that of 60/40.

**Why:** CAGR measures how wealth grows over time and includes the cost of volatility. It is also closely aligned with investor welfare when borrowing is not allowed, as in this project (Levy, 2026). Growth-focused portfolios tend to be more volatile and less diversified (Estrada, 2010), so volatility and individual weights are limited.

**Alternatives considered:**
- *Sharpe ratio:* the standard criterion, but it assumes that an investor can borrow to scale up a low-risk portfolio. Without borrowing, it can favor a very safe portfolio that earns little.
- *Expected return:* ignores the cost of volatility.
- *Probability of meeting a spending goal:* depends on the investor and is evaluated in the Monte Carlo simulation.

**Limitation:** CAGR suits investors focused on long-run growth, not every investor. The 60/40 limit and the 25% maximum weight are conventions, so results are also reported at other risk levels and without the maximum weight.

### D15. Portfolios are estimated on 19 assets from January 2008
**Decision:** BIZD, Bitcoin and DBMF are excluded from the main sample.

**Why:** The optimizer needs a return for every asset in every month. Including all 22 assets would start the sample in June 2019 and remove the 2008 financial crisis.

**Limitation:** The sample covers one period, in which US stocks and gold performed strongly.

### D16. Correlations are shrunk toward zero
**Decision:** Correlations are estimated with Ledoit-Wolf shrinkage. The target is zero correlation, and volatilities are not changed.

**Why:** Correlations estimated from a limited sample contain error, and the optimizer gives the most weight to the most extreme estimates. Shrinkage makes them less extreme, by an amount estimated from the data.

**Alternative considered:** Ledoit and Wolf (2004a) shrink toward the average correlation. They note that this is not appropriate across asset classes such as stocks and bonds, which this portfolio combines.

**Limitation:** Shrinkage reduces estimation error. It does not capture correlations that change over time, or errors in expected returns.

### D17. Results are shown before and after inflation
**Decision:** Growth is reported before and after inflation. Advisor fees and taxes are optional inputs, set to zero by default.

**Why:** Inflation affects every investor, so it belongs in the main results. Fees and taxes depend on the investor. A flat fee lowers every portfolio by about the same amount and does not change which one performs best.

**Limitation:** Taxes can change the ranking, because interest and long-term gains are often taxed at different rates. The main results do not show this.

### D18. Gold and commodities use long-history sources for early crises
**Decision:** For crises that happened before GLD and DBC existed, losses are calculated from the World Bank gold prices and the commodity futures portfolio of Levine et al. (2018). Volatilities and correlations are still estimated from ETF returns.

**Why:** In 1973-74, stocks, Treasuries and Treasury bills all lost purchasing power, so no combination of the three could have protected an investor. Gold and commodities are the traditional protection against inflation, but their ETFs have no data for that period. Without a longer history, the portfolio could not be built or tested against an inflation crisis of that size. The longer gold series is not used for volatility because it is based on monthly average prices. These make gold look less risky than it was, which would lead the optimizer to hold too much of it.

**Limitation:** The official price of gold was fixed until 1971, and most US investors were not allowed to own gold bullion until the end of 1974. The results for 1973-74 therefore show how gold behaved during an inflation crisis, and not a return that a US investor could have earned at the time.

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
