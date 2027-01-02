# Methodology

This document describes the data, models and assumptions behind portfolio-stress-lab, with references to the research each method comes from. Design decisions and their alternatives are logged in [decisions.md](decisions.md).

1. Data
2. Portfolio construction
3. Backtesting
4. Monte Carlo simulation
5. Crisis correlations
6. Crises and stress scenarios
7. Private markets
8. Reverse liquidity stress test

---

## 1. Data

### 1.1 Overview

The project uses two layers of data. Exchange-traded funds (ETFs) are used to build portfolios, because they are what an investor can buy. Most of them began in the 2000s, so they cannot show how their assets behaved in earlier crises. For those periods, returns come from longer series that represent the same assets.

| Asset | ETF | Long-history source | From | Method | Correlation with ETF |
|---|---|---|---|---|---|
| US large companies | SPY | Ken French, US market | 1926 | Risk-free rate added to the excess return | 0.99 |
| US small companies | IWM | Ken French, smallest 30% | 1926 | Used as reported | 0.97 |
| US property | VNQ | Nareit, equity REITs | 1972 | Used as reported | 0.998 |
| Treasury bills | BIL | Ken French, 1-month bill | 1926 | Used as reported | Note 1 |
| Short Treasuries | SHY | Federal Reserve yields | 1962 | 2-year bond priced from yields | 0.98 |
| Intermediate Treasuries | IEF | Federal Reserve yields | 1969 | 10-year bond priced from yields | 0.99 |
| Long Treasuries | TLT | Federal Reserve yields | 1962 | 20-year bond priced from yields | 0.99 |
| Corporate bonds | LQD | Moody's Baa yield | 1919 | 20-year bond priced from yields | 0.90 |
| Gold | GLD | World Bank price | 1960 | Change in the monthly average price | 0.998 |
| Commodities | DBC | Levine et al. (2018) | 1926 | Risk-free rate added to the futures return | 0.92 |
| US dollar | UUP | Federal Reserve dollar index | 1973 | Change in the index plus the risk-free rate | 0.97 |

*Note 1: compared with a Treasury bill series built from Federal Reserve yields (0.99), which was in turn compared with BIL (0.96).*

The remaining ETFs in the universe have no suitable history for the 1970s. Some of their assets did not exist, such as inflation-linked Treasuries, which were first issued in 1997. For developed markets outside the US, an index exists from 1969, but no reliable free source in US dollars was found. These assets are left out of any analysis that covers the 1970s. They are not given a return of zero, because an optimizer would treat them as free of risk.

The comparisons with the ETFs are reported in [results.md](results.md) (R1, R2, R3 and R7). The full universe of 22 ETFs is listed in `src/universe.py`.

### 1.2 ETF returns

**Prices.** Daily closing prices come from Yahoo Finance. They are adjusted for splits and for distributions, so returns include dividends and interest. Without this adjustment, each payment would appear as a fall in price, and a bond fund could show a loss in a year when it made a gain.

**Returns.** The monthly return is the change between the last prices of two consecutive months:

$$r_t = \frac{P_t}{P_{t-1}} - 1$$

Month-end prices are used because averaging prices within a month smooths the series, which understates volatility and creates false autocorrelation between months (Working, 1960). Where a long-history source reports only monthly averages, this is stated in section 1.3 and the series is not used to measure volatility.

**Missing data.** Assets enter the data on different dates. Missing prices are left missing. Filling them with the previous price would create a return of zero followed by a sudden adjustment, which makes an asset look calm while markets are falling. A month is removed only if every asset is missing, because removing every incomplete month would delete 2008, 2020 and 2022. Gaps that appear after an asset's first price are flagged for investigation (`find_internal_gaps`).

**Incomplete months.** If the latest month has not ended, its return covers only part of the month and is not comparable with the others. It is removed (`drop_partial_month`).

### 1.3 Long-history returns

These series are used only to calculate losses in crises that happened before the ETFs existed. Expected returns, volatilities and correlations are always estimated from the ETFs (decision D18).

**US large companies.** Ken French's data library reports the return of the US market above the risk-free rate. The total return is recovered by adding the risk-free rate back. The series covers almost all listed US companies, while SPY holds about 500 of the largest.

**US small companies.** The same library sorts US companies by market value. The smallest 30% are used, weighted by market value.

**US property.** Nareit publishes the total return of listed property companies (REITs). The index of equity REITs is used because VNQ does not hold mortgage REITs.

**Treasuries.** The Federal Reserve publishes yields and not returns, so returns are constructed from yields, following Swinkels (2019) with two changes: the bond is fully repriced instead of approximated with duration, and roll-down is included.

At each month-end, a new bond with maturity $M$ is bought at par, so its coupon equals the yield at purchase, $y^{M}_{t-1}$. One month later the bond has $m = M - \tfrac{1}{12}$ years left. No yield is published for that maturity, so it is estimated by fitting a curve through nearby published yields (Lagrange interpolation). For the 10-year bond:

$$y^{m}_t = \sum_{i \in \{5, 7, 10\}} w_i\, y^{i}_t, \qquad w_i = \prod_{j \neq i} \frac{m - j}{i - j}$$

With semiannual coupons and $n = 2m$ remaining periods, the price per 1 of face value is:

$$P_t = \frac{y^{M}_{t-1}}{2} \cdot \frac{1 - (1 + y^{m}_t/2)^{-n}}{y^{m}_t/2} + (1 + y^{m}_t/2)^{-n}$$

The monthly return is one month of income plus the change in price:

$$r_t = \frac{y^{M}_{t-1}}{12} + (P_t - 1)$$

*Example.* The 10-year yield was 4.00% at purchase. One month later, the 5-, 7- and 10-year yields are 3.50%, 3.80% and 4.10%. The estimated yield is 4.0941%, the price is 0.9924 and the return is -0.43%.

The 2-year yield is estimated from the 1- and 3-year yields, because it was not published before 1976. The 20-year yield was not published from 1987 to 1993, and the average of the 10- and 30-year yields is used for that period. The method assumes that the whole position is replaced with a new bond at par every month, whereas a fund holds many bonds that were bought at different times. The published yields are themselves read from a fitted curve and not from a single traded bond, and long Treasuries issued before 1985, some of which could be repaid early by the government, are treated as non-callable.

**Corporate bonds.** The same method is applied to Moody's yield on Baa-rated bonds, with a maturity of 20 years and no roll-down. The yields are monthly averages, so volatility is understated. Losses from defaults and downgrades are not included, so returns are overstated.

**Gold.** Gold pays no interest or dividends, so its return is the change in price from one month to the next. The World Bank reports the average price over each month, which makes gold appear less volatile than it was.

**Commodities.** An investor in futures puts down only a small deposit and can keep the rest of the money in Treasury bills. The total return is therefore the gain or loss on the futures plus the interest on the bills. The source reports only the first part, so the risk-free rate is added. The portfolio holds each commodity in equal weight, while DBC is concentrated in energy.

**US dollar.** The return is the monthly change in the Federal Reserve's index of the dollar against major currencies, plus the risk-free rate, because a dollar fund keeps its cash in Treasury bills. The difference between US and foreign interest rates is not included. The index begins on 2 January 1973, so the first month is measured from that day.

### 1.4 Risk-free rate and inflation

**Risk-free rate.** The return on 1-month US Treasury bills from Ken French's data library is used, because it covers the 1970s. An asset's excess return is its return minus the risk-free rate for the same month. A second series was built from the Federal Reserve's 3-month yield, using the yield at the end of the previous month divided by 12, to check the first.

**Inflation.** Inflation is measured with the Consumer Price Index (FRED series CPIAUCNS), available monthly from 1913. A real return shows the change in what the money can buy:

$$\pi_t = \frac{CPI_t}{CPI_{t-1}} - 1, \qquad r^{real}_t = \frac{1 + r_t}{1 + \pi_t} - 1$$

The October 2025 index was not published because of the US government shutdown. It is estimated by assuming equal inflation in October and November 2025.

*Example.* From December 1972 to December 1974, US stocks returned -41.8% and prices rose 22.1%. The real return was 0.582 / 1.221 - 1 = -52.3%.

### 1.5 Calm and crisis months

Volatility and correlation can differ between calm and stressed markets. To measure them separately, each month is classified using the VIX (FRED series VIXCLS), the market's expectation of S&P 500 volatility over the next 30 days. The daily VIX is averaged within each month, and months above the 90th percentile of the sample are classified as crisis months (decision D13).

From January 1990 to December 2026, the threshold is 28.1 and 45 of 444 months are crisis months. They cluster in 2001-2002, 2008-2009, 2011 and 2020. The VIX measures the level of stress and not its cause, and it does not cover the 1970s.

### 1.6 Limitations

- **Two layers of data.** Early crises are measured with indices and constructed returns, and later ones with funds. The long-history series exclude fund fees and trading costs, and they earned more than their ETFs in the years when both exist (results R7).
- **Assets that could not be bought.** The long-history series show how an asset behaved, not what an investor could have earned. For example, most US investors were not allowed to own gold bullion until the end of 1974.
- **Funds and indices.** ETF returns include fees and tracking error, so they differ slightly from the markets the funds represent.
- **Survivorship.** The universe consists of ETFs that exist today. Funds that closed are not included.
- **Monthly data.** Falls within a month are not visible. The S&P 500 fell about 34% from its peak in February 2020 to its low in March, while the two monthly returns show a combined fall of about 20%.
- **Private markets.** The listed proxies PSP and BIZD trade daily and behave more like public equities than like private funds, which is why private markets are modeled separately (section 7).
- **Currency and source.** All returns are in US dollars. Yahoo Finance data is suitable for research, and commercial use would require licensed data.

## 2. Portfolio construction

### 2.1 Inputs

The optimizer needs the expected return of each asset, $\mu$, and the covariance matrix, $\Sigma$, which describes how the assets move together. Both are estimated from the monthly total returns of 19 ETFs from January 2008 to December 2019 and annualized by multiplying by 12. Later months are used only for testing. The other three ETFs, BIZD, Bitcoin and DBMF, are excluded because their short histories would remove 2008 from the sample (decision D15). The risk-free rate is used only for the Sharpe ratio.

### 2.2 Mean-variance optimization

The portfolio is built with the mean-variance framework of Markowitz (1952), which judges a portfolio on its expected return and its variance. Markowitz identifies the set of efficient portfolios but does not select one. This project selects the portfolio with the highest compound annual growth rate (CAGR) within a fixed risk limit.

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

### 2.3 Ledoit-Wolf shrinkage

**Inputs.** The same monthly returns as in section 2.1.

**Method.** Returns are scaled to unit variance, so that only correlations are shrunk. The estimate combines the sample correlation matrix $C$ with the identity matrix $I$, which represents zero correlation between assets:

$$\hat{C} = \delta I + (1 - \delta)\, C$$

The shrinkage intensity $\delta$ is the estimation error of $C$ divided by its squared distance from $I$ (Ledoit and Wolf, 2004b). It rises when the sample is short and falls when the data differs clearly from the target. The original volatilities are then restored.

**Limitations.** The estimator assumes that returns are independent over time and come from one stable distribution.

### 2.4 Resampled optimization

Mean-variance optimization treats its inputs as exact, so a small change in expected returns can change the weights substantially. Resampling (Michaud, 1998; Michaud and Michaud, 2008) reduces this sensitivity by averaging over many plausible versions of the inputs.

**Method.** Monthly returns are simulated from a multivariate normal distribution with the estimated means and covariances. New inputs are calculated from the simulated returns, and the optimizer is run with the same constraints as in section 2.2. This is repeated 500 times, and the resampled portfolio is the average of the 500 sets of weights.

**Length of each history.** Each simulated history has 144 months, the number available from 2008 to 2019. Longer histories give results closer to standard mean-variance optimization, while shorter ones spread the weights more evenly. The length was fixed before the results were seen.

**Limitations.** Every simulated history is based on the same estimates, so resampling reduces the effect of noise but does not correct for an unusual sample period. Because short selling is not allowed, volatile assets can receive a higher average weight than their expected return justifies.

### 2.5 Black-Litterman model

Mean-variance optimization is highly sensitive to expected returns, and expected returns estimated from historical averages are noisy. The Black-Litterman model (Black and Litterman, 1992) addresses the input and leaves the optimizer unchanged. It replaces historical averages with a stable, neutral prior derived from the global market portfolio, and combines this prior with investor views in proportion to their reliability.

The optimal portfolio is the market portfolio plus a weighted sum of portfolios that represent the views (He and Litterman, 1999). The market portfolio is the anchor, each view tilts the portfolio away from it, and the confidence in a view determines the size of the tilt. Without views, the model holds the market portfolio.

**Prior: equilibrium returns.** Standard optimization derives weights from expected returns. Reverse optimization does the opposite and derives expected returns from observed market weights:

$$\Pi = \lambda\, \Sigma\, w_{mkt}$$

where $\Pi$ (pi) are the equilibrium excess returns, $\lambda$ (lambda) is the risk aversion of the average investor, $\Sigma$ (sigma) is the covariance matrix and $w_{mkt}$ are the market weights. These are the excess returns at which investors are content to hold the market portfolio. The prior contains no forecast. Assets with a higher covariance with the market portfolio have higher equilibrium returns.

The equilibrium returns are themselves estimates. Their uncertainty is $\tau\Sigma$, where $\tau$ (tau) is a small scalar.

**Views.** A view is a forecast of the return of an asset or a portfolio of assets. The vector $Q$ contains the forecasts, the pick matrix $P$ identifies the assets each forecast refers to, and the diagonal matrix $\Omega$ (omega) contains the variance of the error of each forecast. A lower value represents higher confidence. This project uses one absolute view for each asset that has a published forecast ([views.md](views.md)).

**Posterior: combined returns.** The posterior expected returns combine the prior and the views:

$$E[R] = \Pi + \tau\Sigma P^\top \left(P\,\tau\Sigma\, P^\top + \Omega\right)^{-1} \left(Q - P\,\Pi\right)$$

The term $Q - P\,\Pi$ is the difference between each view and the equilibrium. The term before it is the confidence, which determines how much of that difference is applied. The source of omega and the resulting confidence for each asset are listed in [views.md](views.md), section 4. It depends on the uncertainty of the prior relative to that of the view. As $\Omega$ approaches zero, the posterior converges to the view. As $\Omega$ increases, it converges to the prior. A view equal to the equilibrium return has no effect, regardless of confidence.

For example, with an equilibrium return of 5.0% for stocks, a view of 4.4% and a confidence of 33%, the posterior return is 5.0% + 0.33 × (4.4% - 5.0%) = 4.8%.

**Optimization.** The posterior returns replace historical averages in the optimizer described in section 2.2. The objective and constraints are unchanged. The covariance matrix is increased by the remaining uncertainty of the posterior returns.

**Parameters.**

| Parameter | Value | Basis |
|---|---|---|
| Market weights, $w_{mkt}$ | End of 2019 for the test, end of 2023 for the current portfolio | Doeswijk, Lam and Swinkels; decision D25 |
| Risk aversion, $\lambda$ | 4.0 | Excess return of the global market portfolio divided by its variance, 1970 to 2022; decision D23 |
| Uncertainty of the prior, $\tau$ | 0.05 | He and Litterman (1999); decision D26 |
| Views, $Q$ | One for each asset with a published forecast | Published forecasts; decision D22 |
| Uncertainty of the views, $\Omega$ | Square of the typical ten-year forecast error | Measured for US stocks and Treasuries, applied to similar bonds, otherwise 0.3 times volatility; decision D24 |

**Data preparation.** Published market weights are available by asset class and are divided among the corresponding ETFs. Stocks are divided into 52% US large, 4% US small, 32% other developed and 12% emerging markets, government bonds into 30% short, 50% intermediate and 20% long, and investment-grade bonds into 62% corporate and 38% mortgage bonds. These divisions are approximations. Forecasts are published as compound returns. They are converted to arithmetic returns by adding half the variance, and to excess returns by subtracting the cash forecast of the same source.

**Verification.** The implementation reproduces Tables 2, 4 and 7 of He and Litterman (1999), who use an equivalent form of the posterior formula.

**Limitations.** The model improves expected returns but not the covariance matrix, which is still estimated from historical data and can change in a crisis. An incorrect view held with high confidence leads to an incorrect tilt. The value of $\tau$ is a convention. US Treasuries represent the government bonds of all countries. The interpretation of the portfolio as the market plus tilts is exact only without constraints on the weights.

Currency risk is not a separate decision. The model takes the perspective of a US investor. The funds that hold foreign assets are not hedged, so changes in exchange rates are part of their returns and of the covariance matrix. Black and Litterman (1992) also determine how much currency exposure to hedge, which this model does not.

### 2.6 Inflation, fees and taxes

**Inflation.** Monthly inflation is compounded over the sample and expressed as an annual rate, $\pi$. Growth after inflation is $(1 + CAGR) / (1 + \pi) - 1$.

**Fees.** An annual fee is deducted in equal monthly parts, on top of the fund fees already in ETF returns.

**Taxes.** Interest and dividends are taxed when received, and gains when a fund is sold. Payouts that have been taxed and reinvested are added to the cost, so they are not taxed again. The calculation assumes no rebalancing.

## 6. Crises and stress scenarios

### 6.1 Definition of a crisis

A crisis is a period in which US stocks or 10-year US Treasuries lost at least 20% after inflation within about two years. The threshold follows the market convention that a fall of 20% separates a bear market from a correction. Losses are measured after inflation because rising prices can cause much of the damage, as in 1973-74.

Nine periods since 1973 meet this definition:

| Crisis | Period | Largest fall | Use |
|---|---|---|---|
| Oil shock | Jan 1973 to Sep 1974 | Stocks, 55% | Build |
| Rate shock | Jul 1979 to Mar 1980 | Treasuries, 23% | Test |
| Recession | Dec 1980 to Jul 1982 | Stocks, 27% | Build |
| Crash of 1987 | Sep to Nov 1987 | Stocks, 31% | Test |
| Gulf War | Sep 1989 to Oct 1990 | Stocks, 20% | Test |
| Technology bubble | Sep 2000 to Sep 2002 | Stocks, 48% | Test |
| Financial crisis | Jan 2008 to Feb 2009 | Stocks, 48% | Build |
| Pandemic | Jan to Mar 2020 | Stocks, 21% | Test |
| Inflation | Jan to Sep 2022 | Stocks, 29% | Test |

The definition classifies past periods. It is not a trading signal: by the time a fall reaches 20%, most of the protection would come too late.

### 6.2 Historical crisis losses

The loss in a crisis is the total return of the portfolio after inflation, from the first to the last month of the crisis. The portfolio is rebalanced to its original weights every month, consistent with the performance results in section 2:

$$R_c = \prod_{t \in c} \left( 1 + \sum_i w_i \, r^{real}_{i,t} \right) - 1$$

Real returns are used because inflation can account for much of the loss in purchasing power, as in 1973-74.

**Limitation.** The measure depends on the chosen dates and uses month-end returns, so it can miss larger falls within the period. Investors who rebalance less often would have had different losses.

### 6.3 Crisis limits in the optimizer

The optimizer of section 2.2 is given one additional constraint for each build crisis $c$. The portfolio may lose at most a share $s$ of the loss of 60/40 in the same crisis:

$$\sum_{t \in c} \ln\left(1 + w^\top r^{real}_t\right) \;\ge\; \ln\left(1 + s\, R^{60/40}_c\right)$$

where $R^{60/40}_c$ is the return of 60/40 in the crisis, a negative number. The logarithm turns the product of monthly returns into a sum. This keeps the problem convex and includes monthly rebalancing exactly.

The main case is $s = 2/3$, and results are also shown for 80% and one-half. The objective and all other constraints are unchanged. The volatility limit applies to every month and the crisis limits to three specific periods, so the two address different risks.

*Example.* In 1973-74, 60/40 lost 41.5%. Two-thirds of that is 27.7%, so $1 may not fall below $0.723.

### 6.4 Building and testing

Three crises are used to build the portfolio: 1973-74, 1980-82 and 2008. They were chosen because their causes differ: an oil shock, a recession that followed high interest rates, and a banking crisis. The other six are used only for testing.

Expected returns and correlations are estimated from ETF returns from January 2008 to December 2019, so the pandemic and the inflation of 2022 have no influence on the portfolio. The weights are fixed before the test and are not revised afterwards.

**Limitations.** The portfolio is designed to withstand crises similar to those it was built on, and a crisis with a new cause could lead to larger losses. The constraint limits losses in the past and does not guarantee them in the future. Only 11 assets have the history required.

## 7. Private markets

### 7.1 Cash flows of a private equity fund

An investor in a private equity fund commits an amount at the start and pays it in parts, when the fund calls it. The cash flows are modeled with Takahashi and Alexander (2002). In each year $t$, the fund grows, pays a distribution and calls capital:

$$D_t = RD_t \, NAV_{t-1} (1 + G), \qquad RD_t = \left( \frac{t}{L} \right)^B$$

$$C_t = RC_t \, (CC - PIC_t)$$

$$NAV_t = NAV_{t-1} (1 + G) - D_t + C_t$$

where $D$ is the distribution, $C$ the capital call and $NAV$ the net asset value at the end of the year. $G$ is growth, $L$ the life of the fund, and $B$ the bow, which determines how late distributions arrive. $RC$ is the call rate, $CC$ the commitment and $PIC$ the capital paid in before the call, so $CC - PIC$ is the unfunded commitment. The minimum yield in the original model is omitted because it is zero for private equity. The inputs are explained in decision D29.

*Example.* With the 13% growth of the paper's sample fund, a fund worth $82.94 after three years grows to $93.72 in year 4. The distribution rate is 4/12 to the power of 2.5, or 6.4%, so $6.01 is paid out. Half of the unfunded $25 is called. The fund ends the year at $100.21.

### 7.2 Crisis years

In a crisis year, growth is replaced by a loss, and the distribution and call rates are multiplied by the factors below. A call can never exceed the unfunded commitment. Years before the crisis are unaffected, because the investor has no advance knowledge of it.

| | Normal | 2008 replay, year 1 | 2008 replay, year 2 | Buyout stress, both years | Severe case, both years |
|---|---|---|---|---|---|
| Distributions | 100% | 80% | 35% | 20% | 20% |
| Capital calls | 100% | 100% | 50% | 100% | 160% |

*Percent of the normal rate.*

In the first crisis year, the fund loses half as much as US stocks. In the second, it grows at the normal rate. A fund that is due to close in a crisis stays open until the crisis is over, and then distributes its remaining value. The three crises are explained in decision D30.

**Limitations.** The model is deterministic: the same inputs always produce the same cash flows. Calls are paid at the end of the year, whereas real funds call capital throughout the year.

### 7.3 Several funds

Investors usually commit to new funds every year, so that they hold funds of different ages at the same time. Each fund is modeled as in section 7.1, and the cash flows are added by calendar year. A crisis reaches every fund in the same calendar year but at a different age, and therefore affects each one differently.

### 7.4 The whole investor

Private equity is combined with the assets that can be sold: stocks, Treasuries and cash. In each year, the investor has to pay capital calls and spending. Distributions are used first, then cash, then Treasuries, and stocks last. If all of these are used up, the remaining amount is recorded as unpaid.

When stocks fall, private equity becomes a larger share of the portfolio although nothing new is bought. This is known as the denominator effect. The share of private equity is measured by net asset value. The unfunded commitment is not included, because it is still held in other assets.

**Limitations.** The investor does not rebalance and never sells private equity. The order of payment protects stocks from being sold at a low price, but leaves a riskier portfolio at the end of the crisis.

## 8. Reverse liquidity stress test

### 8.1 Method

A conventional stress test selects a crisis and measures the loss. A reverse stress test first defines the point at which the portfolio breaks, and then identifies the crisis that would cause it. This avoids the main weakness of hand-picked scenarios, which may be implausible or may overlook a plausible danger (Breuer et al., 2009).

**Definition of the breaking point.** A portfolio breaks when cash and Treasuries no longer cover spending and the net payments to private equity funds, so that stocks have to be sold at depressed prices. This happens long before the investor is bankrupt. The investor can still pay, but only by selling stocks after a large fall, and those shares no longer benefit from a recovery.

**Measuring plausibility.** The plausibility of a crisis is measured by its Mahalanobis distance:

$$d = \sqrt{r^\top \Sigma^{-1} r}$$

where $r$ contains the returns of stocks and Treasuries in the crisis and $\Sigma$ (sigma) is their annualized covariance matrix. Expected returns are set to zero. For a single asset, the distance is the number of standard deviations. For several assets, it also reflects whether they usually move together in that way. The smaller the distance, the more plausible the crisis.

**Search procedure.** Many combinations of losses in stocks and Treasuries could break a portfolio. The test identifies the most plausible one.

1. Assume a fall in stocks. The larger the fall, the more severe the private equity crisis.
2. Calculate the cash needed to survive the crisis, which is spending plus net payments to the private equity funds.
3. Determine the fall in Treasuries at which the investor can no longer cover this amount without selling stocks.
4. Measure the distance of this combination.

The procedure is repeated for a range of falls in stocks. The combination with the smallest distance is the most plausible crisis that breaks the portfolio, and its distance is the **breaking distance**. The larger the breaking distance, the more resilient the portfolio.

Breuer et al. (2009) search in the opposite direction: they fix the plausibility and look for the largest loss.

**Reference values.** The distance has no fixed threshold. It is therefore compared with calendar years since 2000:

| Distance | Interpretation | Examples |
|---|---|---|
| Below 1 | Ordinary year | 2018 (0.3), 2001 (0.9) |
| About 2 | Unusual year | 2022 (2.1), 2002 (2.2) |
| About 3 | Extreme year | 2008 (3.3), the highest since 2000 |

*Based on US stocks and 10-year Treasuries. Years up to 2020 use the covariance matrix of 2000 to 2020, and later years use the matrix since 2021.*

A portfolio with a breaking distance of 3 breaks in a crisis about as unusual as 2008. A distance of 7 is far beyond any calendar year since 2000.

**Limitations.** The distance relies on one covariance matrix, although correlations change over time. Measured with the correlation of 2000 to 2020, the losses of 2022 have a distance of 3.1 instead of 2.1. Results are therefore reported for both periods. The distance treats returns as approximately normal and understates the frequency of extreme losses, so it is used to compare crises and not to estimate their probability. It is based on yearly returns, whereas the crisis lasts two years. Private equity is assumed to respond in proportion to the fall in stocks. Cash and Treasuries are treated as one asset.
