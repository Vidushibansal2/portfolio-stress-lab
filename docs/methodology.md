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
