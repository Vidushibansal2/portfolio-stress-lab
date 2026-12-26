# Results

What we found, with the data and dates behind each number. Formulas are in methodology.md, and the reasons for each choice are in decisions.md.

## R1. Constructed Treasury returns closely track a Treasury ETF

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

## R2. The constructed risk-free rate closely tracks a Treasury bill ETF

**Question:** Does the 3-month Treasury bill yield provide a reliable monthly risk-free rate?

**Test:** Comparison with BIL, a 1-3 month Treasury bill ETF, from June 2007 to November 2026 (234 months).

| | Constructed | BIL |
|---|---|---|
| Average annual return | 1.56% | 1.41% |
| Correlation with BIL | 0.96 | - |

**Result:** The constructed series has a correlation of 0.96 with BIL and returns 0.15 percentage points a year more.

**Interpretation:** The difference is close to BIL's annual fee. BIL also holds shorter bills, which may account for the remaining difference in timing. Neither effect was tested separately.

**Source:** Federal Reserve H.15 and Yahoo Finance, December 2026. Code: `src/cash.py`; notebook 01, Check 7.

## R3. Ken French's market and risk-free series are consistent with independent sources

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

## R4. Mean-variance optimization adds little over 60/40 at the same risk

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

## R5. Mean-variance optimization does not consistently limit crisis losses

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

## R6. Shrinking correlations has little effect on the portfolio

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

## R7. Long-history gold and commodity returns are consistent with ETFs

**Question:** Can the World Bank gold prices and the AQR commodity portfolio represent these assets in crises that happened before their ETFs existed?

**Test:** Gold is compared with GLD from January 2005 to November 2026 (263 months), using monthly average prices for both. Commodities are compared with DBC from March 2006 to May 2025 (231 months).

| | World Bank gold | GLD | AQR commodities | DBC |
|---|---|---|---|---|
| Average annual return | 10.81% | 10.41% | 3.58% | 2.22% |
| Annual volatility | - | - | 15.33% | 18.49% |
| Correlation with ETF | 0.998 | - | 0.92 | - |

**Result:** Both series closely follow their ETFs. Gold returns 0.40 percentage points a year more than GLD, and commodities return 1.36 points more than DBC.

**Interpretation:** The gold difference matches GLD's annual fee of 0.40%. DBC's fee of about 0.85% explains part of the commodity difference. The rest may come from the different weights, because DBC is concentrated in energy, and from trading costs, which the AQR series excludes. The difference is small relative to the gains and losses in a crisis, but it means that the commodity series slightly overstates what an investor would have earned.

**Source:** World Bank, Levine et al. (2018) and Yahoo Finance, December 2026. Code: `src/real_assets.py`; notebook 01, Checks 12 and 13.
