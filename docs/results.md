# Results

What we found, with the data and dates behind each number. Formulas are in methodology.md, and the reasons for each choice are in decisions.md. Results are grouped by topic and keep their original numbers.

## Data

### R1. Constructed Treasury returns closely track a Treasury ETF

**Purpose:** To test whether returns constructed from yields can represent Treasuries in periods before bond ETFs existed.

**Test:** Comparison with IEF, a 7-10 year Treasury ETF, from August 2002 to November 2026 (292 months).

| | No roll-down | Linear | Fitted curve (used) | IEF |
|---|---|---|---|---|
| Average annual return | 3.16% | 3.92% | 3.62% | 3.61% |
| Annual volatility | 7.57% | 7.59% | 7.59% | 6.66% |
| Correlation with IEF | 0.99 | 0.99 | 0.99 | - |

**Result:** The constructed series has a correlation of 0.99 with IEF and a similar average return.

**Interpretation:** The close match in average return should not be read as precision. IEF charges a fee of about 0.15% a year and holds slightly shorter bonds, so the constructed series would be expected to return slightly more. Its longer maturity also explains its higher volatility.

**Source:** Federal Reserve H.15 and Yahoo Finance, December 2026. Code: `src/bonds.py`; notebook 01, Check 6.

### R2. The constructed risk-free rate closely tracks a Treasury bill ETF

**Purpose:** To test whether the 3-month Treasury bill yield provides a reliable monthly risk-free rate.

**Test:** Comparison with BIL, a 1-3 month Treasury bill ETF, from June 2007 to November 2026 (234 months).

| | Constructed | BIL |
|---|---|---|
| Average annual return | 1.56% | 1.41% |
| Correlation with BIL | 0.96 | - |

**Result:** The constructed series has a correlation of 0.96 with BIL and returns 0.15 percentage points a year more.

**Interpretation:** The difference is close to BIL's annual fee. BIL also holds shorter bills, which may account for the remaining difference in timing. Neither effect was tested separately.

**Source:** Federal Reserve H.15 and Yahoo Finance, December 2026. Code: `src/cash.py`; notebook 01, Check 7.

### R3. Ken French's market and risk-free series are consistent with independent sources

**Purpose:** To test whether Ken French's series can represent US stocks and the risk-free rate in periods before ETFs existed.

**Test:** The market series is compared with SPY from February 1993 to October 2026 (405 months). The risk-free rate is compared with the series constructed from Federal Reserve yields (R2) from October 1981 to October 2026 (541 months).

| | French market | SPY | French risk-free | Constructed |
|---|---|---|---|---|
| Average annual return | 11.54% | 11.35% | 3.63% | 3.82% |
| Annual volatility | 15.22% | 14.71% | - | - |
| Correlation | 0.99 | - | 0.99 | - |

**Result:** Both series closely track their benchmarks.

**Interpretation:** The French market series includes smaller companies and has no fees, which is consistent with its slightly higher return and volatility. The constructed risk-free rate is higher because it uses 3-month bills instead of 1-month bills.

**Source:** Ken French's data library (October 2026 release), Federal Reserve H.15 and Yahoo Finance. Code: `src/french.py`; notebook 01, Checks 8 and 9.

### R7. Long-history returns closely follow their ETFs

**Purpose:** To establish whether the long-history series can represent each asset in crises that happened before its ETF existed.

**Test:** Each series is compared with its ETF over the months when both exist. Where a source reports monthly averages, the ETF's daily prices are averaged in the same way.

| Asset | ETF | From | Months | Return, long history | Return, ETF | Correlation |
|---|---|---|---|---|---|---|
| US small companies | IWM | Jun 2000 | 317 | 12.17% | 10.03% | 0.97 |
| US property | VNQ | Oct 2004 | 266 | 9.82% | 9.53% | 0.998 |
| Short Treasuries | SHY | Aug 2002 | 292 | 2.16% | 1.96% | 0.98 |
| Long Treasuries | TLT | Aug 2002 | 292 | 4.84% | 4.30% | 0.99 |
| Corporate bonds | LQD | Sep 2002 | 291 | 6.28% | 4.45% | 0.90 |
| Gold | GLD | Jan 2005 | 263 | 10.81% | 10.41% | 0.998 |
| Commodities | DBC | Mar 2006 | 231 | 3.58% | 2.22% | 0.92 |
| US dollar | UUP | Apr 2007 | 153 | 2.01% | 1.05% | 0.97 |

*Returns are annual averages. US stocks, intermediate Treasuries and Treasury bills are covered in R1 to R3.*

**Result:** All eight series closely follow their ETFs, with correlations from 0.90 to 0.998. Each earned more than its ETF, by between 0.2 and 2.1 percentage points a year.

**Interpretation:** The high correlations support using the series to measure crisis losses. Part of the difference in return reflects fund fees, which the long-history series exclude. The largest differences are in small companies, where the two hold different groups of companies, and in corporate bonds, where the series has a longer maturity and lower credit quality than LQD and excludes defaults. For this reason, the series are not used to estimate expected returns (decision D18).

**Source:** Ken French, Nareit, Federal Reserve, Moody's, World Bank, Levine et al. (2018) and Yahoo Finance, December 2026. Code: `src/long_history.py`; notebook 01, Checks 12 to 14.

## Portfolios

### R4. Mean-variance optimization adds little over 60/40 at the same risk

**Purpose:** To compare a mean-variance portfolio with simple benchmarks at the same level of risk.

**Test:** 19 assets from January 2008 to December 2019 (144 months). The portfolio is evaluated on the same data used to build it. Later months are used in R9.

| | Equal weight | 60/40 | MVO |
|---|---|---|---|
| CAGR | 4.5% | 7.4% | 7.7% |
| CAGR after inflation | 2.7% | 5.6% | 5.9% |
| Volatility | 8.4% | 8.5% | 8.5% |
| Sharpe ratio | 0.51 | 0.84 | 0.88 |

**Result:** At the same volatility, MVO has a CAGR 0.4 percentage points higher than 60/40. It holds 6 of the 19 assets, with SPY and TLT at the 25% maximum, 22.1% in IWM and 18.3% in LQD.

**Interpretation:** The difference is not statistically significant. MVO's average return is 0.36 percentage points a year higher, with a standard error of 1.00 point (t-statistic 0.36). The test is also in-sample, which favors MVO.

**Source:** Yahoo Finance, Ken French's data library and the Consumer Price Index (FRED), December 2026. Code: `src/optimizer.py`; notebook 02.

### R6. Shrinking correlations does not remove the concentration

**Purpose:** To test whether estimation error in correlations explains the concentration of the MVO portfolio.

**Test:** MVO is repeated with Ledoit-Wolf correlations, with the same data, expected returns, volatilities and constraints. The comparison is also made without the 25% maximum weight, which could hide a change.

| Weight (%) | MVO | Ledoit-Wolf | MVO, no maximum | Ledoit-Wolf, no maximum |
|---|---|---|---|---|
| SPY | 25.0 | 25.0 | 54.0 | 46.3 |
| TLT | 25.0 | 25.0 | 43.7 | 42.3 |
| IWM | 22.1 | 21.2 | 0.0 | 5.5 |
| LQD | 18.3 | 20.0 | 0.0 | 0.9 |
| GLD | 7.3 | 7.3 | 2.4 | 4.7 |
| IEF | 2.3 | 0.0 | 0.0 | 0.0 |
| VNQ | 0.0 | 1.5 | 0.0 | 0.0 |

*UUP, with 0.2% in the last column, is not shown.*

**Result:** The estimated shrinkage is 11.1%. With the maximum weight, no weight changes by more than 2.3 percentage points, and four assets hold about 90% of both portfolios. Without it, 7.7 percentage points move from SPY to other assets, mainly IWM.

**Interpretation:** Estimation error in correlations is not the main cause of the concentration. This is consistent with Chopra and Ziemba (1993), who find that errors in expected returns matter far more than errors in covariances. Expected returns are addressed with resampling (R9) and the Black-Litterman model (R10).

**Source:** Yahoo Finance, December 2026. Code: `src/optimizer.py`; notebook 02.

### R9. Resampling lowers risk but does not improve risk-adjusted return

**Purpose:** To test whether averaging over simulated histories produces a better portfolio than a single optimization.

**Test:** MVO and resampled portfolios are built on 19 assets from January 2008 to December 2019 with the same constraints. They are then held at fixed weights, rebalanced monthly, from January 2020 to October 2026.

| | MVO | Resampled | 60/40 |
|---|---|---|---|
| **2008-2019, used to build** | | | |
| CAGR | 7.7% | 6.9% | 7.4% |
| Volatility | 8.5% | 7.4% | 8.5% |
| Sharpe ratio | 0.88 | 0.88 | 0.84 |
| **2020-2026, not used** | | | |
| CAGR | 6.2% | 5.6% | 9.0% |
| Volatility | 12.5% | 10.1% | 11.3% |
| Sharpe ratio | 0.32 | 0.31 | 0.57 |
| Maximum drawdown | -23.9% | -20.1% | -20.5% |

**Result:** Resampling increases the number of holdings above 2% from 6 to 11 and reduces both volatility and drawdown. Its Sharpe ratio is nearly identical to that of MVO in both periods. After 2019, neither portfolio outperforms 60/40 or equal weighting (Sharpe ratio of 0.34) on this measure.

**Interpretation:** Across the simulations, the weights of ten assets range from zero to the 25% maximum, so the sample does not reliably identify which assets are most attractive. Averaging removes the concentration this causes, but the estimates still reflect a period of falling interest rates.

The period after 2019 is a single, short sample in which US stocks performed strongly, which favors 60/40. It is not sufficient to rank the methods. The comparison will be repeated over many periods in the backtest. Expected returns are addressed next with the Black-Litterman model.

**Source:** Yahoo Finance and Ken French's data library, December 2026. Code: `src/optimizer.py`, `src/performance.py`; notebook 02.

### R10. Black-Litterman produces a more diversified portfolio than mean-variance optimization

**Purpose:** To compare portfolios based on market equilibrium and published forecasts with a portfolio based on historical average returns.

**Test:** The portfolios use a covariance matrix estimated from 2008 to 2019 and the same volatility limit as 60/40. Black-Litterman uses market weights from the end of 2019 and forecasts published by early 2019. The weights are held from January 2020 to October 2026, with monthly rebalancing.

| | MVO | Black-Litterman, no views | Black-Litterman, 2019 views | Global market | 60/40 |
|---|---|---|---|---|---|
| Holdings above 2% | 6 | 12 | 10 | 12 | 2 |
| CAGR | 6.2% | 5.7% | 4.9% | 6.0% | 9.0% |
| Volatility | 12.5% | 9.9% | 10.8% | 11.0% | 11.3% |
| Sharpe ratio | 0.32 | 0.33 | 0.23 | 0.33 | 0.57 |
| Maximum drawdown | -23.9% | -20.0% | -22.8% | -22.2% | -20.5% |

**Result:** Both Black-Litterman portfolios are more diversified than MVO and had lower volatility and smaller drawdowns. Without views, the model achieved a similar Sharpe ratio to MVO with about one-fifth less volatility. With the 2019 views, the Sharpe ratio was 0.23.

**Interpretation:** Starting from market equilibrium reduces the concentration caused by historical averages. The contribution of the views depends on the period. The 2019 forecasts increased the allocation to several bond categories, which lost value when interest rates rose in 2022, and were cautious on US large companies, which performed strongly. The backtest extends the comparison to more periods.

The inputs were corrected after the first results were known. All versions are listed in decision D27.

**Source:** Yahoo Finance, Ken French's data library and the forecasts listed in [views.md](views.md), December 2026. Code: `src/black_litterman.py`; notebook 04.

## Crises

### R8. Crisis limits reduce losses in most crises, but growth fell behind after 2019

**Purpose:** To test whether a portfolio built to limit losses in three crises also limits them in others.

**Test:** The portfolio is estimated on data to December 2019, with losses in 1973-74, 1980-82 and 2008 limited to two-thirds of those of 60/40. It is then applied, unchanged, to the crises that were not used. The measure of success was set before the test: a smaller loss than 60/40 in at least four of six crises.

| | 60/40 | No crisis limit | Crisis limit |
|---|---|---|---|
| **Used to build the portfolio** | | | |
| 1973-74 oil shock | -41.5% | -36.3% | -27.7% |
| 1980-82 recession | -15.3% | -16.5% | -10.2% |
| 2008 financial crisis | -29.2% | -23.0% | -19.4% |
| **Not used** | | | |
| 1979-80 rate shock | -13.6% | -12.2% | -12.9% |
| 1987 crash | -18.1% | -15.4% | -8.4% |
| 1989-90 Gulf War | -12.4% | -14.9% | -10.7% |
| 2000-02 technology bubble | -24.8% | -12.0% | +5.0% |
| 2020 pandemic | -8.5% | -7.8% | -3.6% |
| 2022 inflation | -25.3% | -28.5% | -27.7% |

*Total returns after inflation, with monthly rebalancing.*

| January 2020 to October 2026 | 60/40 | No crisis limit | Crisis limit |
|---|---|---|---|
| CAGR | 9.0% | 6.2% | 4.0% |
| Annual volatility | 11.3% | 12.5% | 11.0% |
| Maximum drawdown | -20.5% | -23.9% | -23.2% |

*Before inflation, with monthly rebalancing. This period was not used to build the portfolios.*

**Result:** The portfolio lost less than 60/40 in five of the six crises that were not used, and stayed within two-thirds of its loss in three of them. In 2022 it lost more than 60/40. On the data used to build it, the limit reduced growth from 7.7% to 7.2% a year, against 7.4% for 60/40.

From January 2020 to October 2026, which was not used to build the portfolio, the crisis-limit portfolio grew 4.0% a year, against 9.0% for 60/40. Its alpha was -4.0% a year (t-statistic -2.2), and its maximum drawdown was larger (23% against 21%). Smaller losses in most crises did not compensate for lower growth.

**Interpretation:** The portfolio performed well in crises that began in the stock market and poorly when interest rates rose. More than half of it is held in bonds, because falling rates gave long-term bonds high returns from 2008 to 2019. In 1979-80 and 2022, rising rates reduced the value of bonds and stocks together. The limit in 1973-74, which was also a period of high inflation and rising rates, did not prevent this. Gold doubled in value after inflation in 1973-74 and offset part of the losses, whereas it fell in 2022.

Both the estimates and the limit contributed to the lower growth after 2019. The optimized portfolio without a crisis limit grew 2.8 percentage points a year less than 60/40, and the limit reduced growth by a further 2.2 points.

**Source:** Yahoo Finance and the long-history sources in methodology 1.1, December 2026. Code: `src/optimizer.py`, `src/stress.py`, `src/performance.py`; notebook 03.

## Private equity

### R11. A crisis delays the payback of a private equity fund and halves its profit

**Purpose:** To measure how a crisis changes the cash flows and the profit of an investor in one private equity fund.

**Test:** An investor commits $100 to a fund with a life of 12 years. The fund grows by 9.2% in a normal year and loses 20% when the crisis begins in year 5. The three crises differ in how far distributions fall and how much capital is called (decision D30).

| Per $100 committed | Normal | 2008 replay | Buyout stress | Severe case |
|---|---|---|---|---|
| Capital paid in | $100 | $100 | $100 | $100 |
| Distributions received | $156 | $124 | $126 | $127 |
| **Net gain** | **$56** | **$24** | **$26** | **$27** |
| First year in profit | 9 | 10 | 10 | 10 |

![Cumulative net cash flow of a private equity fund](images/j_curve.png)

**Result:** Each crisis delays the payback by one year and cuts the net gain by about half.

**Interpretation:** The gain is smaller because the fund loses value in the crisis and has less to distribute afterwards. The three crises end with similar gains, because distributions are mostly delayed and not lost. The main cost of a crisis is therefore one of liquidity. The result depends on the assumed growth: with 3% a year, the investor loses money in buyout stress.

![Net asset value of a private equity fund](images/pe_nav.png)

The value of the fund rises while capital is invested and falls as it is returned. It is highest in the years when the investor has paid the most and received little, so a high value does not mean that cash is available.

**Source:** Calculated from the model, without market data, December 2026. Code: `src/private_equity.py`; notebook 05.

### R12. Private equity becomes a larger share of the portfolio in a crisis

**Purpose:** To measure how a crisis changes the portfolio of an investor who holds private equity funds, and whether enough cash is available.

**Test:** The investor holds $100 in stocks, $30 in Treasuries, $10 in cash and $61 in private equity, commits $10 to a new fund each year and spends $8. These amounts are illustrative. Stocks fall 40% and do not recover, and Treasuries and cash keep their value.

| | Before | 2008 replay, after 2 years | Buyout stress, after 2 years | Severe case, after 2 years |
|---|---|---|---|---|
| Share of private equity | 30% | 40% | 50% | 55% |
| Cash and Treasuries | $40 | $23 | $10 | $2 |

![Private equity becomes a larger share of the portfolio in a crisis](images/denominator_effect.png)

**Result:** In buyout stress, the share of private equity rises from 30% to 50%, although nothing new is bought. Cash and Treasuries fall from $40 to $10. About half of this pays for spending, and the other half goes to the private equity funds.

**Interpretation:** Private equity cannot be sold quickly, so spending and capital calls are paid from the safe assets. The investor avoids selling stocks only because the crisis ends in time. Safe assets should therefore be measured against the payments due in a crisis, and not only as a share of the portfolio.

**Source:** Calculated from the model, without market data, December 2026. Code: `src/liquidity.py`; notebook 05.

### R13. The same private equity share is safe in one portfolio but not in another

**Purpose:** To measure how much private equity each portfolio can hold before a crisis about as unusual as 2008 forces the investor to sell stocks.

**Test:** The share of private equity is increased until the breaking distance falls to that of 2008, which is 3.3 (methodology 8.1). The investor spends 4% of total assets a year and the crisis is buyout stress. Correlations are measured since 2021.

| | Cash and Treasuries | Breaking distance with 20% private equity | Private equity at the breaking point |
|---|---|---|---|
| Black-Litterman, 2026 views | 20% | 2.7 | 15% |
| MVO | 27% | 3.6 | 23% |
| Crisis limit | 28% | 3.7 | 25% |
| Black-Litterman, no views | 33% | 9.4 | 35% |
| 60/40 | 40% | 6.9 | 39% |

*Cash and Treasuries are a share of the portfolio without private equity. Private equity is a share of total assets. A portfolio with a breaking distance below 3.3 breaks in a crisis less unusual than 2008.*

**Result:** With 20% in private equity, the Black-Litterman portfolio with 2026 views breaks in a crisis less unusual than 2008, while the other four withstand it. The share at which a portfolio breaks ranges from 15% to 39%, and is higher for portfolios with more cash and Treasuries.

**Interpretation:** Spending and capital calls are paid from cash and Treasuries during a crisis, so a portfolio that holds less of them can support less private equity. The 2026 views moved money out of these assets, which reduced the amount of private equity the portfolio can hold. The shares are breaking points and not recommended allocations, and they depend on the assumed crisis.

**Source:** Yahoo Finance and the long-history sources in methodology 1.1, January 2027. Code: `src/reverse_stress.py`; notebook 06.
