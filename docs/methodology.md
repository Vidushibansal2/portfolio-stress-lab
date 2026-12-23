# Methodology

This document describes the data, models and assumptions behind portfolio-stress-lab, with references to the research each method comes from. Design decisions and their alternatives are logged in [decisions.md](decisions.md).

1. Data
2. Portfolio construction
3. Backtesting
4. Monte Carlo simulation
5. Crisis correlations
6. Stress scenarios
7. Private markets
8. Reverse liquidity stress test

---

## 1. Data
### 1.1 Sources

The investable universe is 22 exchange-traded funds, chosen so that each major risk driver an institutional portfolio holds is represented at least once: equity, interest rates, inflation, credit, real assets, private-market proxies, currency, trend-following and crypto. The full list is in `src/universe.py`.

Prices are daily closing prices from Yahoo Finance, accessed with the `yfinance` library. Single stocks are excluded from the universe; single-stock shocks are handled separately in the scenario module (section 6).
### 1.2 From prices to returns

Prices are adjusted for splits and for distributions (dividends and interest), so that returns reflect total return to an investor. Unadjusted prices would record each distribution as a price fall; for bond funds, which earn most of their return as income, this can turn a positive year into an apparent loss.

For each asset, the monthly simple return is computed from adjusted month-end prices:
$$
r_t = \frac{P_t}{P_{t-1}} - 1
$$
where $P_t$ is the adjusted closing price on the last trading day of month $t$.


### 1.3 Frequency and calendar

All returns are monthly and measured month-end to month-end. Daily prices are downloaded and the last trading day's close in each calendar month is kept, rather than using the data provider's pre-built monthly bars. This gives every row a true month-end date, which matches the convention used by FRED and the Fama-French data library, so all sources share one calendar and can be joined row by row.

Monthly averages of prices are deliberately avoided. Averaging smooths the series, which understates volatility and introduces spurious autocorrelation between consecutive returns (Working, 1960).

**Limitation.** Month-end returns cannot see moves within a month. The S&P 500 fell roughly 34% from its peak on 19 February 2020 to its low on 23 March 2020, but monthly returns for February and March show a combined fall of about 20%. Maximum drawdowns and liquidity stress measured at monthly frequency are therefore understated; daily data is used where intra-month severity matters.

### 1.4 Missing data

Assets enter the data on different dates, from SPY in 1993 to managed-futures funds in 2019. Missing values are kept as missing rather than filled:

- **No forward-filling.** Filling a missing price with the previous one creates a fake 0% return followed by a catch-up move the next month. The asset then appears calm while the market falls, which understates its correlation with other assets and often its volatility. Returns are computed with forward-filling explicitly disabled.
- **One missing price affects two returns.** Because each return needs two consecutive prices, a single missing month-end price leaves both that month's and the following month's return missing.
- **Only fully empty rows are dropped.** A row is removed only if every asset is missing. Dropping every row with any missing value would discard all history before the newest asset's start date, removing 2008, 2020 and 2022 from the data.
- **Gaps are checked, not assumed away.** Missing values before an asset's first observation are expected. Missing values after it are flagged by a data-quality check (`find_internal_gaps`) for investigation.

How each later analysis handles assets with different histories is described in its own section; combining long and short histories follows Stambaugh (1997).

### 1.5 Incomplete months

If data is loaded before a month has ended, the final row carries that month's end-of-month label but covers only part of it: loaded on 20 December, the "December" row is really the return from 30 November to 20 December. Because it is a real number rather than a missing value, it would silently mix with complete monthly returns. Before any analysis, the last row is removed if its month-end date has not yet passed (`drop_partial_month`). The function accepts an explicit reference date so results can be reproduced exactly.

### 1.6 Limitations

- **Short histories.** Most ETFs begin in the 2000s, and several after 2008, so their own data does not cover earlier crises. Longer history for rates, inflation and equity factors comes from FRED and the Fama-French data library (section 1.7, to follow).
- **Survivorship.** Funds that closed are absent from the data. The effect is small for broad index ETFs but is not zero.
- **ETFs are not their indices.** Fees and tracking error make each fund's return differ slightly from the market it represents.
- **Bitcoin** has no meaningful history before 2014 in this source and is not backfilled.
- **Private markets.** True private equity and private credit indices are licensed data. The listed proxies used here (PSP, BIZD) trade daily and behave more like equities, which is why private markets are modeled through cash flows instead (section 7).
- **Base currency.** All returns are in US dollars; results for investors in other currencies will differ.
- **Data source.** Yahoo Finance data is suitable for research and education. Commercial use would require licensed data.

### 1.7 Long-history bond returns

Building bond returns from published yields follows Swinkels (2019). We differ by repricing the bond from its cash flows and by including roll-down.

Bond ETFs only start in 2002, so earlier Treasury returns are built from month-end constant-maturity yields. Each month we buy a new 10-year bond at par, hold it for one month, then sell it and buy a new one.

**Coupon.** A bond bought at par has a coupon equal to its yield, so the coupon is last month's 10-year yield, $y^{10}_{t-1}$.

**Yield of the aged bond.** After one month the bond has $m = 10 - \tfrac{1}{12}$ years left. No yield is published for that maturity, so it is read off a smooth curve through today's 5-year, 7-year and 10-year yields (Lagrange interpolation):

$$y^{m}_t = w_5\, y^{5}_t + w_7\, y^{7}_t + w_{10}\, y^{10}_t, \qquad w_i = \prod_{j \neq i} \frac{m - j}{i - j}$$

where $i$ and $j$ are the maturities 5, 7 and 10. The weights are about -0.024, 0.068 and 0.956, and add up to 1. A straight line between the 7-year and 10-year yields was used at first, but the yield curve usually flattens towards 10 years, so the line overstated roll-down (decision D9).

**Price.** Per 1 of face value, with semiannual coupons and $n = 2m$ periods left:

$$P_t = \frac{y^{10}_{t-1}}{2} \cdot \frac{1 - (1 + y^{m}_t/2)^{-n}}{y^{m}_t/2} + (1 + y^{m}_t/2)^{-n}$$

**Monthly return.** Income plus price change:

$$r_t = \frac{y^{10}_{t-1}}{12} + (P_t - 1)$$

**Roll-down.** As a bond ages, it is priced at the yield for its shorter remaining maturity. When the curve slopes upward, that yield is lower, so the price rises even if the curve does not move. When the curve is inverted, the same formula gives a loss.

**Example.** Last month's 10-year yield is 4.00%. Today the 5-year is 3.50%, the 7-year is 3.80% and the 10-year is 4.10%. The curve gives 4.0941% for the aged bond. Its price is 0.9924, and the return is 0.33% - 0.76% = -0.43%. Pricing it at the full 10-year yield would give -0.47%.

**Validation.** The constructed series is checked against IEF over the period where both exist. See results.md, R1.