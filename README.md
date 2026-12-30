# Portfolio Stress Lab

An open-source Python tool that builds investment portfolios and tests how they hold up in a crisis.

Most portfolio tools show how a portfolio performed in the past. This project asks what would make it fail: a crash, high inflation, or a private equity fund that keeps asking for money after distributions have stopped.

*Work in progress. The first release is planned for 3 January 2027. For research and education only. This is not investment advice.*

## What it does

| Part | What it covers | Status |
|---|---|---|
| **Data** | 22 ETFs, and returns back to 1973 for 11 assets, checked against real funds | Done |
| **Portfolios** | Mean-variance, Ledoit-Wolf, resampled, crisis-limit and Black-Litterman | Done |
| **Crises** | Losses after inflation in nine crises, from the 1973-74 oil shock to 2022 | Done |
| **Private equity** | Capital calls, distributions and value of a fund, in normal years and in a crisis | In progress |
| **Dashboard** | Choose a portfolio and see its growth, crisis losses, fees and taxes | In progress |
| **Reverse stress test** | Finds the most plausible scenario in which an investor runs out of cash | Next |
| **Backtest and simulation** | Walk-forward test with trading costs, and Monte Carlo | Next |

## Findings so far

- **Limiting crisis losses works, at a cost.** A portfolio built to withstand three crises lost less than 60/40 in five of the six others. In return, it grew more slowly after 2019 (4.0% a year against 9.0%).
- **Black-Litterman spreads risk more widely.** Without views, it holds 12 assets where mean-variance optimization holds 6, with about one-fifth less volatility and a similar Sharpe ratio.
- **A simple benchmark is hard to beat.** None of the optimized portfolios has outperformed 60/40 since 2020.
- **In private equity, a crisis costs time.** It delays the payback of a fund by about a year and halves the net gain.

Every result is in [results.md](docs/results.md), with its method, period and source.

![Cumulative net cash flow of a private equity fund](docs/images/j_curve.png)

*An investor pays in for years before a private equity fund pays back, and a crisis makes the wait longer. From notebook 05.*

## Get started

The project uses Python 3.13. These commands are for a Mac or Linux terminal.

```bash
git clone https://github.com/Vidushibansal2/portfolio-stress-lab.git
cd portfolio-stress-lab
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

The tests and notebook 05 need no data. To open the dashboard, run `streamlit run app.py`. It downloads fund prices from Yahoo Finance.

### Data for notebooks 01 to 04

The data files are not included, because several providers do not allow them to be redistributed. Download them and save them in a folder called `data` under these names:

| Save as | Content | Source |
|---|---|---|
| `H15_TCM.csv` | Treasury yields (package "Treasury Constant Maturities", all observations) | [Federal Reserve H.15](https://www.federalreserve.gov/datadownload/Choose.aspx?rel=H15) |
| `F-F_Research_Data_Factors.csv` | US stock market and risk-free rate | [Ken French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) |
| `Portfolios_Formed_on_ME.csv` | US small companies | [Ken French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) |
| `CPIAUCNS.csv` | US inflation | [FRED](https://fred.stlouisfed.org/series/CPIAUCNS) |
| `BAA.csv` | Moody's corporate bond yield | [FRED](https://fred.stlouisfed.org/series/BAA) |
| `DTWEXM.csv` | US dollar index | [FRED](https://fred.stlouisfed.org/series/DTWEXM) |
| `VIXCLS.csv` | VIX volatility index | [FRED](https://fred.stlouisfed.org/series/VIXCLS) |
| `MonthlyHistoricalReturns.xls` | US property | [Nareit](https://www.reit.com/data-research/reit-indexes/ftse-nareit-us-real-estate-index-historical-values-returns) |
| `world_bank_prices.xlsx` | Gold (monthly prices) | [World Bank](https://www.worldbank.org/en/research/commodity-markets) |
| `aqr_commodities.xlsx` | Commodities (index level data, monthly) | [AQR](https://www.aqr.com/Insights/Datasets/Commodities-for-the-Long-Run-Index-Level-Data-Monthly) |
| `ie_data.xls` | CAPE ratio | [Robert Shiller](https://shillerdata.com) |

Each provider's terms of use apply.

## Documentation

| Document | Content |
|---|---|
| [methodology.md](docs/methodology.md) | How everything is calculated |
| [decisions.md](docs/decisions.md) | Why each choice was made, and its limits |
| [results.md](docs/results.md) | What was found |
| [views.md](docs/views.md) | The published forecasts used in Black-Litterman |
| [literature.md](docs/literature.md) | The research behind the methods |

## Authors

Built by [Vidushi Bansal](https://www.linkedin.com/in/vidushi-bansal-ab41ba201). Dashboard by Vedika Bansal.

Released under the [MIT License](LICENSE).
