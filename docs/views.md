# Views

The Black-Litterman portfolios combine the returns implied by the global market portfolio with published forecasts. In the model, these forecasts are called views. This document lists every view, its source and how much it is trusted. The model itself is described in [methodology.md](methodology.md), section 2.5.

## 1. Principles

- **Published sources only.** Views come from surveys, asset managers and market yields. No view reflects the opinion of the authors of this project.
- **Every asset with a published forecast has a view.** Assets are not selected because the forecast is favorable. Without a published forecast, an asset has no view and keeps its equilibrium return, adjusted only by the views on related assets. A forecast with little evidence behind it has a large uncertainty and little influence.
- **No hindsight.** The 2019 views were published by early 2019 and are used for the test that begins in January 2020. The 2020 edition of the survey was not used, because most firms had already revised their assumptions for the pandemic.
- **Each forecast is compared with cash from the same source.** A view is a return above cash, so both numbers come from the same firm where possible.
- **Uncertainty is measured where possible.** It is based on how far similar forecasts were from the outcome in the past.

## 2. Sources

| Source | Content | Used for |
|---|---|---|
| Horizon Actuarial Services, *Survey of Capital Market Assumptions*, 2019 and 2026 editions | Average ten-year forecast of investment firms (34 in 2019 and 43 in 2026) | Most assets |
| J.P. Morgan Asset Management, *Long-Term Capital Market Assumptions*, 2019 and 2026 editions | Forecasts of one manager for 10 to 15 years | Assets missing from the figures available from the survey, or for which its category matches the fund more closely |
| Federal Reserve, H.15 Treasury yields | Yield at the end of the year before | Treasuries |

The 2019 survey figures are taken from a filing that reprints the averages for 11 asset classes (US Department of the Treasury, Carpenters Pension Fund, Detroit and Vicinity, Exhibit 11). The Treasury bill forecast comes from the five-year comparison in the 2020 edition.

## 3. Forecasts

Compound annual return over about ten years, in percent, before inflation.

| Asset | Forecast 2019 | Source | Forecast 2026 | Source |
|---|---|---|---|---|
| US large companies (SPY) | 6.03 | Horizon | 6.39 | Horizon |
| US small companies (IWM) | 6.55 | Horizon | 6.78 | Horizon |
| Other developed markets (VEA) | 6.83 | Horizon | 6.84 | Horizon |
| Emerging markets (VWO) | 7.77 | Horizon | 7.01 | Horizon |
| US property (VNQ) | 6.25 | J.P. Morgan, US REITs | 8.80 | J.P. Morgan, US REITs |
| Infrastructure (IGF) | 6.00 | J.P. Morgan | 6.90 | Horizon |
| Listed private equity (PSP) | No view | | No view | |
| Treasury bills (BIL) | 2.70 | Horizon | 3.46 | Horizon |
| Short Treasuries (SHY) | 2.55 | Yield | 3.52 | Yield |
| Intermediate Treasuries (IEF) | 2.69 | Yield | 4.18 | Yield |
| Long Treasuries (TLT) | 2.87 | Yield | 4.79 | Yield |
| Inflation-linked Treasuries (TIP) | 3.25 | J.P. Morgan | 4.47 | Horizon |
| Mortgage bonds (MBB) | 3.58 | Horizon, core bonds | 5.20 | J.P. Morgan, securitized bonds |
| Corporate bonds (LQD) | 4.50 | J.P. Morgan | 5.20 | J.P. Morgan, investment-grade corporate bonds |
| High-yield bonds (HYG) | 5.10 | Horizon | 5.75 | Horizon |
| Emerging-market bonds (EMB) | 5.57 | Horizon | 5.72 | Horizon |
| Gold (GLD) | 2.50 | J.P. Morgan | 5.50 | J.P. Morgan |
| Commodities (DBC) | 2.25 | J.P. Morgan | 4.66 | Horizon |
| US dollar (UUP) | No view | | No view | |

The cash forecasts are 2.70 in 2019 and 3.46 in 2026 for Horizon, and 2.00 and 3.10 for J.P. Morgan. Treasury yields are compared with the Horizon cash forecast.

The same figures are stored in `inputs/forecasts.csv`, which the notebook reads.

### Choices that required judgment

- **Listed private equity.** The survey forecasts 9.2% for private funds. PSP holds listed companies and behaves like public equity. No forecast for listed private equity was found, so it has no view.
- **US dollar.** No forecast matching UUP, which holds dollar futures against six currencies, was used. It has no view.
- **Gold.** The World Gold Council also publishes a forecast. It was not used, because the council represents gold producers.
- **Treasuries.** The survey does not forecast Treasuries by maturity. The starting yield is used, because it has been a reliable guide to the return over the following ten years (section 4).
- **Property and infrastructure.** VNQ holds listed companies, so the forecast for US REITs is used instead of the survey category for real estate. For infrastructure, listed and private investments are not separated, and the forecast may not match the fund exactly.
- **Mortgage bonds.** No separate forecast was available for 2019, so the forecast for core bonds is used. For 2026, the category is securitized bonds, which also includes other asset-backed securities.

### Rationale by asset

The survey and J.P. Morgan publish figures for each asset class. The table summarizes the source of return and the main risk of each asset, based on standard asset pricing arguments and not on the text of those publications.

| Asset | Forecast 2026 | Source of return | Main risk |
|---|---|---|---|
| US large companies | 6.4% | Dividends and earnings growth, limited by high valuations | A return of valuations to historical levels |
| US small companies | 6.8% | Premium over large companies for higher risk and lower liquidity | Higher debt, sensitivity to recessions |
| Other developed markets | 6.8% | Higher dividend yields and lower valuations than the US | Lower growth, exchange rates |
| Emerging markets | 7.0% | Highest premium among listed stocks | Political and currency risk |
| Treasuries (short, intermediate, long) | 3.5%, 4.2%, 4.8% | Yield at purchase | Rising interest rates, increasing with maturity |
| Inflation-linked Treasuries | 4.5% | Real yield plus inflation | Rising real interest rates |
| Mortgage bonds | 5.2% | Yield, including compensation for early repayment | Early repayment when interest rates fall |
| Corporate bonds | 5.2% | Treasury yield plus a credit spread | Wider spreads in a recession |
| High-yield bonds | 5.8% | Higher credit spread, less expected default losses | Defaults, high correlation with stocks |
| Emerging-market bonds | 5.7% | Spread for sovereign credit risk | Sovereign default, a stronger US dollar |
| Gold | 5.5% | Price change only, driven by investment and central bank demand and by inflation | The forecast is about 3% above expected inflation, whereas most research expects 0% to 1% (World Gold Council, 2024) |
| Commodities | 4.7% | Interest on collateral and changes in futures prices | High volatility, dependence on the economic cycle |
| Property | 8.8% | Rental income and its growth | Rising interest rates |
| Infrastructure | 6.9% | Income from long-lived assets | Interest rates, regulation |

## 4. Uncertainty of the views

Omega ($\omega$) is the typical error of a forecast, in percentage points a year. The model uses its square, the variance of the error. The larger the omega, the less influence the view has on the portfolio.

**Measurement.** For US stocks and three Treasury maturities, a simple forecast made in each month from 1969 to 2016 is compared with the return over the following ten years. Omega is the root mean square of the errors. For Treasuries, both the forecast and the return are measured above cash, because the views are defined in the same way.

| Asset | Forecast | Omega |
|---|---|---|
| US stocks (SPY) | Earnings yield, 1 / CAPE, for returns after inflation | 4.8 |
| Short Treasuries (SHY) | 2-year yield minus the Treasury bill yield | 1.5 |
| Intermediate Treasuries (IEF) | 10-year yield minus the Treasury bill yield | 3.1 |
| Long Treasuries (TLT) | 20-year yield minus the Treasury bill yield | 4.3 |

CAPE is the price of the S&P 500 divided by its average real earnings over the previous ten years. Over the same period, the earnings yield had a smaller typical error (4.8 percentage points) than the long-run average return (5.3) or the return of the previous ten years (8.8).

**Other assets.** No long record of forecasts is available. Mortgage, corporate and inflation-linked bonds use the omega of intermediate Treasuries, which have a similar sensitivity to interest rates. For the remaining assets, omega is set at 0.3 times annual volatility, the ratio measured for US stocks.

**Confidence.** The publishers do not state how confident they are in their forecasts, so the confidence in each view is derived from omega. It is the share of the gap between the view and the equilibrium return that the model applies. For a single asset it is

$$\text{confidence} = \frac{\tau\sigma^2}{\tau\sigma^2 + \omega^2}$$

where $\sigma$ (sigma) is the volatility of the asset and $\tau$ (tau) is 0.05. The table uses volatilities from 2008 to 2019. In the full model, views on related assets also influence each other, so the final change can differ.

| Asset | Source of omega | Confidence |
|---|---|---|
| US large companies | Past errors of the earnings yield (1 / CAPE) | 33% |
| Short, intermediate and long Treasuries | Past errors of the yield above cash | 3%, 18%, 35% |
| Mortgage, inflation-linked and corporate bonds | Omega of intermediate Treasuries | 4%, 15%, 23% |
| All other assets with a view | 0.3 times volatility | 36% |

The confidence is low for assets with stable prices, because their equilibrium return is already estimated precisely. It is the same for all assets that use the volatility rule, so for these assets it does not reflect the quality of the individual forecast.

**Reliability check.** Omega is useful only if it describes future errors as well as past ones. It is recalculated using only the forecasts whose outcomes were known at the end of 1996, and compared with the forecasts made from 1997 to 2016. If it is reliable, about 68% of the later errors should be smaller than omega.

| Asset | Omega known in 1996 | Later errors smaller than omega | Conclusion |
|---|---|---|---|
| US stocks | 4.3 | 47% | Uncertainty was underestimated |
| Short Treasuries | 1.7 | 85% | Uncertainty was overestimated |
| Intermediate Treasuries | 3.7 | 82% | Uncertainty was overestimated |
| Long Treasuries | 4.4 | 72% | Close to the expected share |

**Alternative considered.** The disagreement among the firms in the survey could be used instead. It was rejected because firms can be wrong together. In 2016 the average forecast for US large companies was 6.6% a year. The US stock market returned 14.8% a year from 2016 to 2025.

## 5. Limitations

- **Little independent evidence.** The starting dates cover almost 50 years, but they overlap. They contain only about five or six separate ten-year periods.
- **Different forecasts.** The uncertainty for US stocks was measured for the earnings yield and is applied to the survey forecast, which has a shorter record.
- **Errors are treated as independent.** A rise in inflation could make the forecasts for stocks and bonds wrong at the same time. The model does not yet include this.
- **One provider for gold.** The forecast for gold comes from a single manager.
- **Dates.** The 2019 views were a year old when the test began in January 2020.

## 6. Using other views

The forecasts can be replaced by editing `inputs/forecasts.csv`. Returns are entered as compound annual percentages, before inflation, together with the cash forecast of the same source. An asset with an empty forecast has no view. A source should be recorded for every change.

## References

- Horizon Actuarial Services (2019, 2020, 2026). *Survey of Capital Market Assumptions*. https://www.horizonactuarial.com/survey-of-capital-market-assumptions
- J.P. Morgan Asset Management (2018). *2019 Long-Term Capital Market Assumptions*, US dollar matrix, 23rd edition.
- J.P. Morgan Asset Management (2025). *2026 Long-Term Capital Market Assumptions*, US dollar matrix, 30th edition.
- Board of Governors of the Federal Reserve System. *H.15 Selected Interest Rates*.
- Shiller, R. J. *US Stock Markets 1871-Present and CAPE Ratio*. https://shillerdata.com
- World Gold Council (2024). *Gold's Long-Term Expected Return*.
