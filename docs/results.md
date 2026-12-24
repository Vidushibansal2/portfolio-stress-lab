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
| Volatility | 8.7% | 9.6% | 9.6% |
| Sharpe ratio | 0.43 | 0.71 | 0.74 |

**Result:** At the same volatility, MVO has a CAGR 0.3 percentage points higher than 60/40. It holds 5 of the 19 assets, with SPY, IWM and GLD at the 25% maximum and 22.4% in UUP.

**Interpretation:** The difference is not statistically significant. MVO's average return is 0.36 percentage points a year higher, with a standard error of 1.09 points (t-statistic 0.33). The test is also in-sample, which favors MVO.

**Source:** Yahoo Finance and Ken French's data library, December 2026. Code: `src/optimizer.py`; notebook 02.