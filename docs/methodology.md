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

- **Short histories.** Most ETFs begin in the 2000s, and several after 2008, so their own data does not cover earlier crises. Longer history for rates, inflation and equity factors comes from FRED and the Fama-French data library (sections 1.7 to 1.10).
- **Survivorship.** Funds that closed are absent from the data. The effect is small for broad index ETFs but is not zero.
- **ETFs are not their indices.** Fees and tracking error make each fund's return differ slightly from the market it represents.
- **Bitcoin** has no meaningful history before 2014 in this source and is not backfilled.
- **Private markets.** True private equity and private credit indices are licensed data. The listed proxies used here (PSP, BIZD) trade daily and behave more like equities, which is why private markets are modeled through cash flows instead (section 7).
- **Base currency.** All returns are in US dollars; results for investors in other currencies will differ.
- **Data source.** Yahoo Finance data is suitable for research and education. Commercial use would require licensed data.

### 1.7 Long-history Treasury returns

Bond ETFs begin in 2002 and do not cover the inflation of the 1970s or the rate shock of 1979-1981. For earlier periods, monthly returns on a 10-year Treasury bond are constructed from Federal Reserve constant-maturity yields, following Swinkels (2019) with two changes: the bond is fully repriced instead of approximated with duration, and roll-down is included.

**Approach.** At each month-end, a new 10-year bond is bought at par. One month later it is repriced at current yields and replaced with a new 10-year bond. This keeps the maturity of the series constant.

**Coupon.** A bond bought at par pays a coupon equal to its yield at purchase, $y^{10}_{t-1}$.

**Yield after one month.** The bond then has $m = 10 - \tfrac{1}{12}$ years to maturity. The Federal Reserve does not publish a yield for this maturity, so it is estimated by fitting a curve through the 5-, 7- and 10-year yields (Lagrange interpolation):

$$y^{m}_t = \sum_{i \in \{5, 7, 10\}} w_i\, y^{i}_t, \qquad w_i = \prod_{j \neq i} \frac{m - j}{i - j}$$

The weights are approximately -0.024, 0.068 and 0.956.

**Price.** With semiannual coupons and $n = 2m$ remaining periods, the price per 1 of face value is:

$$P_t = \frac{y^{10}_{t-1}}{2} \cdot \frac{1 - (1 + y^{m}_t/2)^{-n}}{y^{m}_t/2} + (1 + y^{m}_t/2)^{-n}$$

**Return.** The monthly return is coupon income plus the change in price:

$$r_t = \frac{y^{10}_{t-1}}{12} + (P_t - 1)$$

**Roll-down.** As a bond ages, it is priced at the yield for a shorter maturity. This raises its price when the yield curve slopes upward and lowers it when the curve is inverted.

**Example.** The 10-year yield was 4.00% at purchase. One month later, the 5-, 7- and 10-year yields are 3.50%, 3.80% and 4.10%. The estimated yield is 4.0941%, the price is 0.9924 and the return is -0.43%. Without roll-down, the return would be -0.47%.

**Validation.** The series is compared with IEF, a 7-10 year Treasury ETF, in results.md (R1).

### 1.8 Risk-free rate

The risk-free rate is the benchmark for measuring reward for risk: an asset's excess return is its return minus the risk-free rate over the same period. It is an input to the optimizer and to every Sharpe ratio in this project. We use the return on short-term US Treasury bills, the standard proxy in the literature.

**Calculation.** The Federal Reserve publishes the 3-month Treasury bill yield, $y^{3m}$, as an annual rate. The risk-free return for month $t$ is the yield at the end of the previous month, divided by 12:

$$r^{f}_t = \frac{y^{3m}_{t-1}}{12}$$

The previous month's yield is used because an investor knows the rate at the time of purchase. This matches Fama and French (1993), who use a bill rate observed at the start of each month, and avoids look-ahead bias.

**Excess return.** For an asset with return $r_t$:

$$r^{e}_t = r_t - r^{f}_t$$

**Example.** A yield of 4.40% at the end of November gives a risk-free return of 0.367% for December. An asset that returned 1.00% in December had an excess return of 0.633%.

**Limitations.** Holding a 3-month bill for one month carries a small price risk, which this method ignores. The yield series begins in September 1981, so the first return is for October 1981.

**Validation.** The series is compared with BIL, a Treasury bill ETF, in results.md (R2).

### 1.9 Long-history stock returns and risk-free rate

SPY begins in 1993 and the Federal Reserve's 3-month bill series in 1981. For earlier periods, US stock returns and the risk-free rate are taken from Ken French's data library, which covers July 1926 onward.

**Calculation.** The library reports the market return in excess of the risk-free rate. The total market return is recovered by adding the risk-free rate back:

$$r^{m}_t = (r^{m}_t - r^{f}_t) + r^{f}_t$$

**Use.** The French risk-free rate is the main series because it covers the 1970s. The series in section 1.8 serves as a cross-check. Where ETF data exists, SPY is used for US large-cap stocks.

**Validation.** Both series are compared with independent sources in results.md (R3).

### 1.10 Inflation and real returns

A nominal return measures the change in money, and a real return measures the change in purchasing power. Inflation is calculated from the Consumer Price Index (FRED series CPIAUCNS, all items, not seasonally adjusted), available monthly from January 1913.

**Calculation.** With $CPI_t$ the index level in month $t$:

$$\pi_t = \frac{CPI_t}{CPI_{t-1}} - 1, \qquad r^{real}_t = \frac{1 + r_t}{1 + \pi_t} - 1$$

**Missing month.** The October 2025 index was not published because of the US government shutdown. It is estimated by assuming equal inflation in October and November 2025, so the change from September to November is exact.

**Example.** From December 1972 to December 1974, US stocks returned -41.8% and prices rose 22.1%. The real return was 0.582 / 1.221 - 1 = -52.3%.

### 1.11 Calm and crisis months

Volatility and correlation can differ between calm and stressed markets. To measure them separately, each month is classified using the VIX (FRED series VIXCLS), the market's expectation of S&P 500 volatility over the next 30 days, implied by option prices.

**Classification.** The daily VIX is averaged within each month. A month is classified as a crisis month if its average is above the 90th percentile of the sample (decision D13).

**Result.** From January 1990 to December 2026, the threshold is 28.1 and 45 of 444 months are classified as crisis months. They cluster in 2001-2002, 2008-2009, 2011 and 2020.

**Limitations.** The VIX measures the level of stress, not its cause. Growth and inflation crises are grouped together, although the stock-bond correlation can differ between them. The series does not cover the 1970s.

### 1.12 Long-history gold and commodity returns

The ETFs used for gold (GLD) and commodities (DBC) were launched in 2004 and 2006, so they cannot show how these assets behaved in earlier crises such as 1973-74. For those periods, returns are calculated from two sources with a longer history. Gold prices come from the World Bank, which has published them monthly since 1960. Commodity returns come from Levine et al. (2018), who constructed a portfolio of commodity futures that goes back to 1877 and holds an equal amount in each commodity.

**Gold.** Gold pays no interest or dividends, so its return is simply the change in price from one month to the next:

$$r^{gold}_t = \frac{P_t}{P_{t-1}} - 1$$

**Commodities.** An investor in futures puts down only a small deposit and can keep the rest of the money in Treasury bills. The total return therefore has two parts: the gain or loss on the futures, and the interest earned on the bills. The source reports only the first part, so the Treasury bill return is added to obtain the total:

$$r^{com}_t = r^{futures}_t + r^{f}_t$$

Because the Treasury bill series begins in July 1926, the commodity series used here starts in the same month. It ends in May 2025, when the source data ends.

**Limitations.** The World Bank reports the average gold price over each month instead of the price on the last day. Averaging smooths out part of the price movement, which makes gold appear less volatile than it was. For this reason, the series is used only to calculate crisis losses, and gold's volatility and correlations are estimated from GLD. Neither series includes the fees or trading costs that an investor would have paid.

## 2. Portfolio construction

### 2.1 Mean-variance optimization

The portfolio is built with the mean-variance framework of Markowitz (1952), which judges a portfolio on its expected return and its variance. Markowitz identifies the set of efficient portfolios but does not select one. This project selects the portfolio with the highest compound annual growth rate (CAGR) within a fixed risk limit.

**Inputs.** The optimizer needs the expected return of each asset, $\mu$, and the covariance matrix, $\Sigma$, which describes how the assets move together. Both are estimated from the monthly total returns of 19 ETFs from January 2008 to November 2026, calculated from Yahoo Finance adjusted prices (section 1.2), and annualized by multiplying by 12. The risk-free rate comes from Ken French's data library (section 1.9) and is used only for the Sharpe ratio.

**Objective.** The optimizer maximizes CAGR, approximated as expected return minus half the variance:

$$\max_{w} \; w^\top \mu - \tfrac{1}{2}\, w^\top \Sigma\, w$$

where $w$ are the portfolio weights. CAGR is used because it reflects how wealth grows over time. Returns compound, so a loss does more damage than an equal gain repairs, and a more volatile portfolio grows more slowly than a steadier one with the same average return. The variance term captures this cost, so the objective rewards return and penalizes risk at the same time.

**Constraints.**

$$\sum_i w_i = 1, \qquad 0 \le w_i \le 0.25, \qquad \sqrt{w^\top \Sigma\, w} \le \sigma_{60/40}$$

- *Fully invested, no short selling:* represents a long-only investor who does not borrow.
- *Maximum weight of 25%:* limits concentration in assets whose past returns were unusually high.
- *Volatility no higher than 60/40:* keeps risk at the level of a standard balanced portfolio (60% SPY, 40% IEF) and allows different methods to be compared at equal risk.

**Solution.** The problem is convex, so the solver cannot stop at a solution that is only locally best. It is solved with CVXPY.

**Limitations.** The optimizer treats its inputs as exact, although expected returns in particular are uncertain. The CAGR formula is an approximation and becomes less accurate at very high volatility.

### 2.2 Ledoit-Wolf shrinkage

**Inputs.** The same monthly returns as in section 2.1.

**Method.** Returns are scaled to unit variance, so that only correlations are shrunk. The estimate combines the sample correlation matrix $C$ with the identity matrix $I$, which represents zero correlation between assets:

$$\hat{C} = \delta I + (1 - \delta)\, C$$

The shrinkage intensity $\delta$ is the estimation error of $C$ divided by its squared distance from $I$ (Ledoit and Wolf, 2004b). It rises when the sample is short and falls when the data differs clearly from the target. The original volatilities are then restored.

**Limitations.** The estimator assumes that returns are independent over time and come from one stable distribution.

### 2.3 Inflation, fees and taxes

**Inflation.** Monthly inflation is compounded over the sample and expressed as an annual rate, $\pi$. Growth after inflation is $(1 + CAGR) / (1 + \pi) - 1$.

**Fees.** An annual fee is deducted in equal monthly parts, on top of the fund fees already in ETF returns.

**Taxes.** Interest and dividends are taxed when received, and gains when a fund is sold. Payouts that have been taxed and reinvested are added to the cost, so they are not taxed again. The calculation assumes no rebalancing.

## 6. Stress scenarios

### 6.1 Historical crisis losses

The loss in a crisis is the total return of the portfolio after inflation, from the first to the last month of the crisis. The portfolio is rebalanced to its original weights every month, consistent with the performance results in section 2:

$$R_c = \prod_{t \in c} \left( 1 + \sum_i w_i \, r^{real}_{i,t} \right) - 1$$

Real returns are used because inflation can account for much of the loss in purchasing power, as in 1973-74.

**Limitation.** The measure depends on the chosen dates and uses month-end returns, so it can miss larger falls within the period. Investors who rebalance less often would have had different losses.
