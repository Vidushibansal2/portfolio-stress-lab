# Results

What we found, with the data and dates behind each number. Formulas are in methodology.md, and the reasons for each choice are in decisions.md. Results are grouped by topic and keep their original numbers.

## Data

### R1. Constructed Treasury returns closely track a Treasury ETF

**Question:** Can returns constructed from yields be used for periods before bond ETFs existed?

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

**Question:** Does the 3-month Treasury bill yield provide a reliable monthly risk-free rate?

**Test:** Comparison with BIL, a 1-3 month Treasury bill ETF, from June 2007 to November 2026 (234 months).

| | Constructed | BIL |
|---|---|---|
| Average annual return | 1.56% | 1.41% |
| Correlation with BIL | 0.96 | - |

**Result:** The constructed series has a correlation of 0.96 with BIL and returns 0.15 percentage points a year more.

**Interpretation:** The difference is close to BIL's annual fee. BIL also holds shorter bills, which may account for the remaining difference in timing. Neither effect was tested separately.

**Source:** Federal Reserve H.15 and Yahoo Finance, December 2026. Code: `src/cash.py`; notebook 01, Check 7.

### R3. Ken French's market and risk-free series are consistent with independent sources

**Question:** Can Ken French's series represent US stocks and the risk-free rate in periods before ETFs existed?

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

**Question:** Does a mean-variance portfolio outperform simple benchmarks?

**Test:** 19 assets from January 2008 to November 2026 (227 months). The portfolio is evaluated on the same data used to build it.

| | Equal weight | 60/40 | MVO |
|---|---|---|---|
| CAGR | 4.8% | 7.7% | 8.0% |
| CAGR after inflation | 2.2% | 5.0% | 5.4% |
| Volatility | 8.7% | 9.6% | 9.6% |
| Sharpe ratio | 0.43 | 0.71 | 0.74 |

**Result:** At the same volatility, MVO has a CAGR 0.3 percentage points higher than 60/40. It holds 5 of the 19 assets, with SPY, IWM and GLD at the 25% maximum and 22.4% in UUP.

**Interpretation:** The difference is not statistically significant. MVO's average return is 0.36 percentage points a year higher, with a standard error of 1.09 points (t-statistic 0.33). The test is also in-sample, which favors MVO.

**Source:** Yahoo Finance, Ken French's data library and the Consumer Price Index (FRED), December 2026. Code: `src/optimizer.py`; notebook 02.

### R6. Shrinking correlations has little effect on the portfolio

**Purpose:** To test whether estimation error in correlations explains the concentration of the MVO portfolio.

**Test:** MVO is repeated with Ledoit-Wolf correlations, with the same expected returns, volatilities and constraints. The comparison is also made without the 25% maximum weight, which could hide a change.

| Weight (%) | MVO | Ledoit-Wolf | MVO, no maximum | Ledoit-Wolf, no maximum |
|---|---|---|---|---|
| SPY | 25.0 | 25.0 | 56.8 | 56.5 |
| GLD | 25.0 | 25.0 | 25.9 | 26.1 |
| IWM | 25.0 | 25.0 | 0.0 | 0.0 |
| UUP | 22.4 | 22.0 | 17.3 | 17.4 |
| VNQ | 2.6 | 3.0 | 0.0 | 0.0 |

**Result:** The estimated shrinkage is 5.6%, and no weight changes by more than 0.4 percentage points.

**Interpretation:** Estimation error in correlations is not the main cause of the concentration. The sample is long relative to the number of assets, so the correlations are estimated fairly well. This is consistent with Chopra and Ziemba (1993), who find that errors in expected returns matter far more than errors in covariances. Expected returns are addressed next with the Black-Litterman model.

**Source:** Yahoo Finance, December 2026. Code: `src/optimizer.py`; notebook 02.

## Crises

### R5. Mean-variance optimization does not consistently limit crisis losses

**Purpose:** To measure how each portfolio performed in the crises covered by the ETF data.

**Test:** Total return after inflation from the first to the last month of each crisis, with monthly rebalancing.

| | Equal weight | 60/40 | MVO |
|---|---|---|---|
| January 2008 to February 2009 | -27.0% | -29.2% | -24.0% |
| January to March 2020 | -11.6% | -8.5% | -12.6% |
| January to September 2022 | -21.6% | -25.3% | -17.6% |

**Result:** MVO lost less than 60/40 in 2008 and 2022, and more in 2020.

**Interpretation:** 60/40 lost almost as much in 2022 as in 2008, because Treasuries fell together with stocks. MVO holds no Treasuries, so it avoided that loss in 2022 but had no protection from them in 2020. Its weights were estimated on data that includes all three crises, which favors MVO.

**Source:** Yahoo Finance and the Consumer Price Index (FRED), December 2026. Code: `src/stress.py`; notebook 02.

### R8. Crisis limits reduce losses in most crises, but not in 2022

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

**Result:** The portfolio lost less than 60/40 in five of the six crises that were not used, and stayed within two-thirds of its loss in three of them. In 2022 it lost more than 60/40. On the data used to build it, the limit reduced growth from 7.7% to 7.2% a year, against 7.4% for 60/40.

**Interpretation:** The portfolio performed well in crises that began in the stock market and poorly when interest rates rose. More than half of it is held in bonds, because falling rates gave long-term bonds high returns from 2008 to 2019. In 1979-80 and 2022, rising rates reduced the value of bonds and stocks together. The limit in 1973-74, which was also a period of high inflation and rising rates, did not prevent this. Gold doubled in value after inflation in 1973-74 and offset part of the losses, whereas it fell in 2022.

**Source:** Yahoo Finance and the long-history sources in methodology 1.1, December 2026. Code: `src/optimizer.py`, `src/stress.py`; notebook 03.
