# Decisions log

Why the project is built the way it is. Each decision says what we chose and why. Decisions are grouped by topic and keep their original numbers. Limitations of the data are described in [methodology.md](methodology.md), section 1.6.

## Data

### D1. Two data layers
Investable ETFs (Yahoo Finance) for recent history and implementable portfolios; long-history series for older crises the ETFs do not cover (D18).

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

### D11. The risk-free rate is time-varying and based on Treasury bills
**Decision:** Excess returns are calculated with the Treasury bill return for the same month, not with a single average rate.

**Why:** Treasury bill yields ranged from about 15% in 1981 to near zero in the 2010s. A constant rate would overstate excess returns when rates were high and understate them when rates were low.

**Note:** The Federal Reserve's 3-month series begins in September 1981 and does not cover the 1970s. A longer series from Ken French's data library is the main source, and this one is a cross-check.

### D12. Roll-down is estimated from a fitted yield curve
**Decision:** The bond is repriced at a yield for 9 years and 11 months, estimated from a curve through the 5-, 7- and 10-year yields.

**Alternatives considered:** Repricing at the 10-year yield ignores roll-down and understates returns relative to IEF. Linear interpolation between the 7- and 10-year yields overstates roll-down, because the yield curve typically flattens as maturity approaches 10 years.

**Evidence:** From August 2002 to November 2026, average annual returns were 3.16% without roll-down, 3.92% with linear interpolation and 3.62% with the fitted curve, against 3.61% for IEF. From 1973 to 2018, the fitted curve gives 7.43%, against 7.26% for the CRSP series reported by Swinkels (2019).

**Limitation:** The size of roll-down is an estimate. The constructed series and the ETF can also differ because recently issued Treasuries trade at slightly lower yields than older ones, and because IEF holds bonds with maturities of 7 to 10 years. The 7-year yield begins in July 1969, so earlier months are not covered.

### D18. Early crises use long-history sources

**Decision:** For crises that happened before the ETFs existed, losses are calculated from long-history series for 11 assets (methodology 1.1). Expected returns, volatilities and correlations are estimated only from the ETFs.

**Why:** In 1973-74, stocks, Treasuries and Treasury bills all lost purchasing power, so no combination of the three could have protected an investor. Testing whether other assets could have done so requires returns that the ETFs do not have. The long-history series are not used as inputs for expected return or risk, because they earned more than the ETFs in the years when both exist, and those based on monthly averages understate volatility. The optimizer would hold too much of these assets.

**Alternative considered:** Including assets without a history by assuming a crisis loss of zero. The optimizer would treat them as free of risk in the 1970s and prefer them for that reason alone.

**Limitation:** Assets without a long history, including emerging markets, inflation-linked Treasuries and high-yield bonds, cannot be part of a portfolio that is tested against the 1970s. The official price of gold was fixed until 1971, and most US investors were not allowed to own gold bullion until the end of 1974, so the results show how gold behaved and not a return that a US investor could have earned.

## Portfolios

### D14. The optimizer maximizes CAGR at the volatility of 60/40
**Decision:** Portfolios maximize CAGR, with volatility no higher than that of 60/40.

**Why:** CAGR measures how wealth grows over time and includes the cost of volatility. It is also closely aligned with investor welfare when borrowing is not allowed, as in this project (Levy, 2026). Growth-focused portfolios tend to be more volatile and less diversified (Estrada, 2010), so volatility and individual weights are limited.

**Alternatives considered:**
- *Sharpe ratio:* the standard criterion, but it assumes that an investor can borrow to scale up a low-risk portfolio. Without borrowing, it can favor a very safe portfolio that earns little.
- *Expected return:* ignores the cost of volatility.
- *Probability of meeting a spending goal:* depends on the investor and is evaluated in the Monte Carlo simulation.

**Limitation:** CAGR suits investors focused on long-run growth, not every investor. The 60/40 limit and the 25% maximum weight are conventions, so results are also reported at other risk levels and without the maximum weight.

### D15. Portfolios are estimated on 19 assets from 2008 to 2019
**Decision:** Portfolios are estimated on data from January 2008 to December 2019, and later months are used only for testing. BIZD, Bitcoin and DBMF are excluded from the main sample.

**Why:** The optimizer needs a return for every asset in every month. Including all 22 assets would start the sample in June 2019 and remove the 2008 financial crisis. Ending the sample in 2019 keeps the crises of 2020 and 2022 for testing.

**Limitation:** The sample covers one period, in which US stocks and long-term Treasuries performed strongly.

### D16. Correlations are shrunk toward zero
**Decision:** Correlations are estimated with Ledoit-Wolf shrinkage. The target is zero correlation, and volatilities are not changed.

**Why:** Correlations estimated from a limited sample contain error, and the optimizer gives the most weight to the most extreme estimates. Shrinkage makes them less extreme, by an amount estimated from the data.

**Alternative considered:** Ledoit and Wolf (2004a) shrink toward the average correlation. They note that this is not appropriate across asset classes such as stocks and bonds, which this portfolio combines.

**Limitation:** Shrinkage reduces estimation error. It does not capture correlations that change over time, or errors in expected returns.

### D17. Results are shown before and after inflation
**Decision:** Growth is reported before and after inflation. Advisor fees and taxes are optional inputs, set to zero by default.

**Why:** Inflation affects every investor, so it belongs in the main results. Fees and taxes depend on the investor. A flat fee lowers every portfolio by about the same amount and does not change which one performs best.

**Limitation:** Taxes can change the ranking, because interest and long-term gains are often taxed at different rates. The main results do not show this.

### D21. Resampling uses 500 histories of 144 months
**Decision:** The resampled portfolio is the average of 500 optimized portfolios. Each one is built from a simulated history of 144 months, using estimates from January 2008 to December 2019.

**Why:** The length of each history represents how much the estimates are trusted. Setting it to the number of months actually observed adds no further assumption. The data ends in 2019 so that later months can be used to test the portfolio.

**Alternative considered:** A shorter history would spread the weights more evenly. There was no objective basis for choosing a particular length, and selecting one after seeing the results would favor whichever performed best.

**Limitation:** Simulated returns follow a normal distribution, which understates extreme months. The simulations are therefore used only to construct weights and not to measure crisis losses.

### D22. Views come from published forecasts
**Decision:** The Black-Litterman model uses forecasts from a survey of investment firms, one asset manager and Treasury yields. An asset has a view only if a forecast has been published for its asset class. The forecast that matches the fund most closely is used, and each view is measured above the cash forecast of the same source. The US dollar and listed private equity have no view.

**Why:** Published forecasts can be checked and dated. A substitute chosen by the authors would enter the model with the same authority as a real forecast. Combining the forecast of one firm with the cash rate of another would create differences that neither firm predicted. Including every asset with a published forecast avoids selecting only the views that improve the result. The 2019 forecasts also allow a test on later years without hindsight.

**Alternatives considered:** Personal opinions were not used, because there is no record against which their accuracy could be measured. News was not used, because it is reflected in prices quickly and concerns shorter horizons than this portfolio.

**Limitation:** The firms use similar methods and can be wrong at the same time.

### D23. Risk aversion is 4.0
**Decision:** Risk aversion (lambda) is the excess return of the global market portfolio divided by its variance, from 1970 to 2022.

**Why:** Doeswijk and Swinkels (2024) report an average excess return of 0.34% a month and a standard deviation of 2.90% a month, or about 4.1% and 10% a year. The ratio is 4.0.

**Alternative considered:** He and Litterman (1999) use 2.5, for a market that contains only stocks. The reward for each unit of volatility is almost the same (0.42 in their example and 0.41 here). The value differs because a portfolio that also holds bonds is less volatile.

**Limitation:** The estimate includes data to 2022, so the test from 2020 is not entirely free of later information.

### D24. Uncertainty of the views is measured from past errors
**Decision:** The uncertainty of a view (omega) is based on the typical error of a comparable forecast over ten years: 4.8 percentage points for US stocks, and 1.5, 3.1 and 4.3 for short, intermediate and long Treasuries. Mortgage, corporate and inflation-linked bonds use the value of intermediate Treasuries, which have a similar sensitivity to interest rates. For other assets it is 0.3 times volatility.

**Why:** He and Litterman (1999) take the confidence in each view as given. Measuring it replaces a subjective choice with evidence. The full error is used, including the part caused by chance, so the views have less influence and the portfolio stays closer to the market.

Treasury errors are measured on returns above cash, because the views are defined in the same way. Volatility alone understates the uncertainty of bonds with stable prices. For short Treasuries it would give 0.3, against a measured error of 1.5.

**Alternative considered:** Disagreement between the firms in the survey. It understates the uncertainty, because the firms can all be wrong in the same direction (views.md, section 4).

**Limitation:** The rule for other assets is an assumption, and the evidence covers only about five or six separate ten-year periods.

### D25. Two adjustments to the global market portfolio
**Decision:** Gold is included with a weight of 2%, and the other weights are reduced in proportion. Infrastructure, Treasury bills, commodities and the US dollar have a market weight of zero.

**Why:** The published weights for 2019 do not include gold, although it is widely held as an investment. In the later version of the dataset, commodities held for investment, which are mainly gold, average 2.4% (Doeswijk and Swinkels, 2024).

Infrastructure companies are already included in the weight of stocks. Treasury bills are not part of the published portfolio. Commodity futures and currency positions have an equal buyer and seller, so their total value for all investors is zero. These assets can still enter the portfolio if their expected return or their diversification benefit justifies it.

**Limitation:** The weight of gold at the end of 2019 is not known exactly.

### D26. Tau is 0.05
**Decision:** The uncertainty of the equilibrium returns (tau) is set at 0.05, as in He and Litterman (1999). This is equivalent to an estimate based on 20 years of data.

**Why:** Tau cannot be observed, and there is no agreed method of estimating it. A published value avoids choosing one that improves the results.

**Limitation:** The choice affects the portfolio. With a value of 0.02, the forecast for US stocks has about one-fifth of the weight in the combined return, and with 0.10 slightly more than half.

### D27. Corrections after the first test
**Decision:** The inputs of the Black-Litterman model were revised three times after the first results were known. All four versions are reported, and the model is not changed further.

| Version | Correction | Sharpe ratio, 2020-2026 |
|---|---|---|
| 1 | None | 0.31 |
| 2 | Views without a published forecast removed (US dollar, listed private equity) | 0.22 |
| 3 | Omega increased for short Treasuries and mortgage bonds | 0.21 |
| 4 | Omega of bonds measured on returns above cash, each forecast compared with cash from the same source, closer forecasts for property and bonds | 0.23 |

**Why:** The first portfolio held 16% in the US dollar and later versions up to 24% in mortgage bonds, which led to a review of the inputs. Each correction follows from the definition of the inputs and not from its effect on performance.

**Limitation:** The later versions are no longer a fully independent test, because the results of the first were known.

### D28. Foreign assets are not hedged
**Decision:** Foreign funds are held without currency hedging. The US dollar is available to the optimizer as a separate asset.

**Why:** Unhedged funds are what most individual investors hold, and their returns in dollars already include currency movements. Campbell, Serfaty-de Medeiros and Viceira (2010) find that the US dollar tended to move against world stock markets from 1975 to 2005, so it can reduce portfolio risk despite a low average return. This effect enters the model through correlations and not through a view.

**Limitation:** The dollar does not rise in every crisis, and the amount of currency exposure is not optimized separately.

## Crises

### D13. Crisis months are defined by a VIX percentile
**Decision:** The daily VIX is averaged by month. Months above the 90th percentile of the sample, which begins in January 1990, are classified as crisis months and all others as calm. The analysis is repeated at the 95th and 80th percentiles.

**Why:** A percentile fixes the number of crisis months in advance and can be applied to any stress measure, including the returns-based measure needed for the 1970s. A fixed level such as 30 is a market convention specific to the VIX, and the number of months above it is not known in advance. The 90th percentile gives about 44 crisis months, enough to estimate correlations while keeping the group unusual. The 80th percentile tests whether relevant months were left out, and the 95th whether milder months dilute the result. The rule was set before the VIX data was examined.

**Limitation:** Months close to the threshold are classified differently despite similar conditions. The threshold uses the full sample, so it is suitable for historical analysis but would introduce look-ahead bias in a backtest. The VIX does not cover the 1970s.

### D19. A crisis is a real loss of at least 20%
**Decision:** A period is classified as a crisis if US stocks or 10-year Treasuries lost at least 20% after inflation within about two years.

**Why:** A written rule prevents crises from being selected because they suit a portfolio. Applying it to every month since 1973 confirmed the eight periods already in use and added a ninth, 1989-90, which had been missed.

**Alternative considered:** Using a fall of 20% as a signal to reduce risk. In the six cases since 1973 in which US stocks closed a month at least 20% below their peak, they were lower a year later in three and higher in three, so the signal would not have been reliable.

**Limitation:** The start and end dates require judgement. Moving them by a few months changes the losses of 60/40 by about two percentage points at most.

### D20. Losses in three crises are limited to two-thirds of 60/40
**Decision:** The portfolio may lose at most two-thirds of what 60/40 lost in 1973-74, 1980-82 and 2008. The volatility limit is kept.

**Why:** Volatility does not distinguish between losses that are spread out and losses that follow one another, so a portfolio can meet the volatility limit and still lose heavily in a crisis. The limit is set relative to 60/40 because a fixed limit would be too strict in a severe crisis and too loose in a mild one. Managing risk relative to a benchmark follows Basak, Shapiro and Teplá (2006). The choice of 60/40 is ours: it is a realistic alternative for a client and has the same volatility limit as the portfolio. Both limits are needed because stress tests alone can be passed by portfolios with large losses elsewhere (Alexander, Baptista and Yan, 2011).

**Limitation:** Two-thirds is a judgement and does not come from the literature. Results are therefore also reported at 80% and one-half.

## Private equity

### D29. Private equity inputs are updated from the original paper
**Decision:** The structure of the model follows Takahashi and Alexander (2002), but the growth rate is replaced with a current forecast of 9.2% a year.

**Why:** The authors illustrate their model with a sample fund that grows by 13% a year. They do not present this as a universal figure: when they apply the model to Yale's own funds, they change the inputs for each group, because funds raised in different periods performed very differently. Growth should therefore reflect current expectations. The forecast comes from the same survey as the Black-Litterman views (Horizon, 2026), so public and private assets are treated consistently.

The call rates, fund life and timing of distributions are kept from the paper. They describe how a fund operates, which has changed less over time than returns have.

**Limitation:** Recent research by Amundi (2026) suggests that distributions arrive later than the paper assumes. The effect of slower distributions has not yet been tested.

### D30. Private equity is tested in three crises
**Decision:** Each crisis lasts two years. Buyout stress is the main case.

| Crisis | Distributions | Capital calls |
|---|---|---|
| 2008 replay | Fall to 80%, then to 35% | Normal, then fall to 50% |
| Buyout stress | Fall to 20% in both years | Normal |
| Severe case | Fall to 20% in both years | Rise to 160% in both years |

*Percent of the normal rate.*

**Why:** The 2008 replay reproduces a real event, but a stress test should also cover worse conditions. Buyout stress is severe and consistent, because both assumptions describe buyout funds: their distributions collapsed in the financial crisis, while their capital calls stayed close to normal (Robinson and Sensoy, 2016). The severe case adds the rise in calls observed in venture capital funds. It combines the worst outcome of two types of funds and is therefore a hypothetical extreme. The other figures come from Neuberger Berman (2022) and Robard (2024).

**Limitation:** The fall in distributions is measured from the peak in 2007 to the low in 2009 and applied to both years, which is harsher than the average over the crisis. The results depend strongly on these assumptions and are reported for all three crises.

### D31. Private equity is kept outside the optimizer
**Decision:** The optimizer allocates only assets that can be traded. Private equity is added as a separate share, and the whole portfolio is then tested together.

**Why:** An optimizer assumes that a portfolio can be bought today and rebalanced at any time. Private equity allows neither, because capital is invested over several years and is difficult to sell. Its reported values are also estimates, which makes its risk appear lower than it is. Practice differs: Wellington (2025) sizes private assets in a separate process, while Vanguard (2026) includes them in the same decision as public assets.

**Limitation:** The optimizer does not know that the investor also holds private equity, which tends to fall together with stocks. The total exposure to a fall in stocks is therefore higher than the weights suggest.

## Research process

### D10. Literature is documented before the code that depends on it
**Decision:** Each paper gets an entry in docs/literature.md (summary, key result, how we use it, limits) before we build on it.

**Why:** So every modeling assumption can be traced to a source, and readers can see where our setup differs from the original papers.
