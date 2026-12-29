# Literature notes

Each entry: what the paper shows, what we take from it, and where our setup differs.

## Chopra and Ziemba (1993)

**Citation:** Chopra, V. K., and Ziemba, W. T. (1993). The effect of errors in means, variances, and covariances on optimal portfolio choice. *Journal of Portfolio Management*, 19(2), 6-11.

**Summary:** The authors measure how much an investor loses when mean-variance optimization is run on inputs with estimation error. Using monthly returns on ten Dow stocks from 1980 to 1989, they treat the historical parameters as the truth, add random errors to one type of input at a time (means, variances or covariances), re-optimize, and compare the resulting portfolio with the true optimum using the percentage loss in cash equivalent.

**Key result:** Errors in means are far more costly than errors in risk estimates. For a risk tolerance of 50, a typical institutional level, the average loss from errors in means was about 11 times that from errors in variances and about 22 times that from errors in covariances. The gap widens for more aggressive investors (about 21 and 57 times at a risk tolerance of 75) and narrows for conservative ones (about 3 and 5 times at 25).

**How we use it:** This is the main justification for not running plain mean-variance optimization on historical means. It motivates using Black-Litterman for expected returns, and shrinkage and resampling to stabilize the optimizer.

**Limits and how we differ:**
- Ten US stocks with similar characteristics; our universe mixes equities, bonds, commodities and cash, where the authors themselves note (footnote 6) that setting all means equal is not appropriate.
- Errors are scaled to each asset's mean, which makes errors tiny for assets with means near zero, such as T-bills. A volatility-based error, roughly sigma divided by the square root of the sample length, may be more realistic.
- Only 100 iterations per setting, so the reported maximum losses are noisy.
- The largest error size tested (20% of the mean) is smaller than the estimation error implied by ten years of monthly data, so the results are likely conservative.
- Errors are independent across assets and parameters are assumed constant over time.

## Swinkels (2019)

**Citation:** Swinkels, L. (2019). Treasury Bond Return Data Starting in 1962. *Data*, 4(3), 91. https://doi.org/10.3390/data4030091

**Summary:** The paper builds monthly returns for a 10-year US Treasury bond from Federal Reserve yields, starting in 1962. Price changes are estimated with duration and convexity. The results are compared with four commercial datasets.

**Key result:** The series closely tracks all four datasets, with R-squared values between 0.93 and 0.998. Public yield data is therefore sufficient to construct reliable Treasury returns.

**How we use it:** It is the basis for our long-history Treasury returns. The author's later dataset uses full repricing, as we do.

**Limits and how we differ:**
- Duration and convexity are approximations, and are least accurate when yields move sharply. We use full repricing.
- Roll-down is excluded. We estimate it from a fitted yield curve (decision D12).
- Default risk is not modeled, so the method applies only to government bonds.

## Fama and French (1993)

**Citation:** Fama, E. F., and French, K. R. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics*, 33(1), 3-56.

**Summary:** The paper tests whether a few systematic risk factors explain returns on US stocks and bonds from 1963 to 1991. It identifies five: market, size and value for stocks, and term and default for bonds.

**Key result:** The three stock factors explain over 90% of the variation in returns for 21 of 25 stock portfolios. Average returns are much harder to estimate. The market premium was 0.43% a month with a volatility of 4.54%, and is not statistically significant at the 5% level (t-statistic 1.76).

**How we use it:**
- Excess returns are measured over the Treasury bill rate known at the start of each month (decision D11).
- Holding more stocks reduces idiosyncratic risk but not systematic risk. This supports diversifying across asset classes.
- Historical average returns carry large estimation error. This supports using Black-Litterman instead of historical means.

**Limits and how we differ:**
- The data covers US stocks and bonds only and ends in 1991.
- Factor exposures are assumed to be constant. Correlations may also change in a crisis, which this assumption does not capture.
- Private assets and liquidity risk are not covered.

## Markowitz (1952)

**Citation:** Markowitz, H. (1952). Portfolio Selection. *The Journal of Finance*, 7(1), 77-91.

**Summary:** The paper rejects the rule of maximizing expected return, because it never implies diversification. It proposes that investors weigh expected return against variance, and defines efficient portfolios as those with the lowest variance for a given expected return or higher.

**Key result:** Portfolio variance depends on the covariances between assets, not only on their individual variances. Diversification therefore comes from holding assets with low covariance, not from the number of assets. It cannot remove all risk, because returns are correlated.

**How we use it:**
- The optimizer uses the mean-variance framework, with weights that sum to one and no short selling.
- Assets are selected by risk driver, which follows the paper's argument for diversifying across dissimilar industries.

**Limits and how we differ:**
- The paper is theoretical and contains no empirical test.
- It assumes that expected returns and covariances are known. Estimation error is addressed with Ledoit-Wolf shrinkage and the Black-Litterman model.
- Beliefs are static, while correlations can rise in a crisis. Calm and crisis months are therefore classified separately (decision D13).

## Levy (2026)

**Citation:** Levy, M. (2026). Mutual Fund Selection When Borrowing Is Restricted: On the Virtues of the Generalized Geometric Mean. *Financial Analysts Journal*, 82(1), 75-88.

**Summary:** The paper tests whether the Sharpe ratio remains a suitable criterion for investors who cannot borrow, and proposes the geometric mean return as an alternative.

**Key result:** With unlimited borrowing, ranking funds by Sharpe ratio is almost perfectly aligned with investor welfare (rank correlation of 0.999). Without borrowing, the correlation falls to 0.778, while that of the geometric mean is 0.999. The Sharpe ratio treats a low-risk and a high-risk fund as equivalent when their ratios are equal, although an investor who cannot borrow cannot scale up the low-risk fund.

**How we use it:**
- It supports maximizing CAGR instead of the Sharpe ratio, because our portfolios do not use borrowing (decision D14).
- It provides the approximation used in the objective: expected return minus half the variance.

**Limits and how we differ:**
- The study ranks US equity mutual funds. We apply the criterion to a multi-asset portfolio, which the paper suggests but does not test.
- Welfare is measured mainly for investors with moderate risk aversion. The most risk-averse investors were better off with broad diversification, which supports our risk limit.
- The geometric mean estimated from past returns is a poor forecast unless it is shrunk toward the average. Our plain mean-variance portfolio does not correct for this.

## Estrada (2010)

**Citation:** Estrada, J. (2010). Geometric Mean Maximization: An Overlooked Portfolio Approach? Working paper, IESE Business School.

**Summary:** The paper compares two ways of choosing a portfolio: maximizing the Sharpe ratio, which is the standard approach, and maximizing the geometric mean return, which targets the growth of invested capital. The comparison covers developed markets, emerging markets and asset classes.

**Key result:** Portfolios that maximize the geometric mean have higher expected growth, but are more volatile and less diversified. In the out-of-sample test from 1998 to 2008, they grew faster for developed and emerging markets, but more slowly across asset classes (2.8% against 4.6% a year).

**How we use it:**
- It supports CAGR as the objective for an investor focused on long-term growth.
- Its findings on volatility and concentration are the reason for the risk limit and the 25% maximum weight.

**Limits and how we differ:**
- The out-of-sample test covers a single ten-year period without rebalancing.
- The asset-class result does not favor the method, which is why we compare several approaches out of sample.
- The paper does not limit volatility or individual weights. We do.

## Ledoit and Wolf (2004a)

**Citation:** Ledoit, O., and Wolf, M. (2004). Honey, I Shrunk the Sample Covariance Matrix. *Journal of Portfolio Management*, 30(4), 110-119.

**Summary:** The paper argues that the sample covariance matrix should not be used for portfolio optimization, because the optimizer concentrates on its largest errors. It proposes combining it with a simple, structured estimate.

**Key result:** On US stocks from 1983 to 2002, shrinkage typically raised the realized information ratio by about 50%.

**How we use it:** It motivates shrinking correlations before optimization (decision D16).

**Limits and how we differ:**
- The test covers US stocks only. We combine several asset classes and use a different target.
- Return forecasts were simulated by adding noise to realized returns.
- The benefit grows with the number of assets relative to months. We have 19 assets and 144 months, so a smaller effect is expected.

## Michaud and Michaud (2008)

**Citation:** Michaud, R. O., and Michaud, R. (2008). Estimation Error and Portfolio Optimization: A Resampling Solution. *Journal of Investment Management*, 6(1).

**Summary:** The authors argue that the weakness of mean-variance optimization lies in its inputs, which are estimates but are treated as exact. They propose optimizing many simulated versions of the inputs and averaging the resulting weights.

**Key result:** In an example with 20 US stocks, the maximum-return portfolio under standard optimization holds a single stock, while the resampled portfolio is well diversified. In their simulations, resampling achieves similar returns with less risk.

**How we use it:** The resampled portfolio is compared with standard mean-variance optimization and Black-Litterman. The length of the simulated histories controls how much the inputs are trusted.

**Limits and how we differ:**
- The performance evidence comes from simulations in which the true returns are known, which is not the case in real markets.
- The authors developed the method commercially.
- Portfolios are averaged at the same volatility limit instead of across the full efficient frontier.

## He and Litterman (1999)

**Citation:** He, G., and Litterman, R. (1999). The Intuition Behind Black-Litterman Model Portfolios. Goldman Sachs Investment Management Research. SSRN 334304.

**Summary:** The paper provides an economic interpretation of the Black-Litterman model and compares it with standard mean-variance optimization, using seven national stock markets as an example.

**Key result:** Without constraints, the optimal portfolio is the scaled market portfolio plus a weighted sum of portfolios representing the views. The weight of a view increases with its difference from the equilibrium and with the confidence in it. The view that German stocks will outperform the rest of Europe by 5% changes only the three countries it concerns. When the same view is entered directly as expected returns, the optimizer also changes the weights of countries about which the investor has no opinion.

**How we use it:** The formulas and the value of tau come from this paper, and its tables are used to verify the code.

**Limits and how we differ:**
- The example contains only stocks. We include bonds, property and gold, and estimate risk aversion for that broader market (decision D23).
- The confidence in each view is given. We measure it from past forecast errors where data is available (decision D24).
- The main result assumes no limits on the weights. Our portfolio has a maximum weight, a volatility limit and no short selling, so it holds only approximately.

## Doeswijk, Lam and Swinkels (2014) and Doeswijk and Swinkels (2024)

**Citation:** Doeswijk, R., Lam, T., and Swinkels, L. (2014). The Global Multi-Asset Market Portfolio, 1959-2012. *Financial Analysts Journal*, 70(2), 26-41. Doeswijk, R., and Swinkels, L. (2024). The Risk and Reward of Investing. Working paper.

**Summary:** The first paper estimates the value of all assets held by investors worldwide, and the share of each asset class. The second measures the monthly return and risk of that portfolio from 1970 to 2022.

**Key result:** The global market portfolio earned about 4.1% a year above cash, with a volatility of about 10%.

**How we use it:** The weights are the starting point of the Black-Litterman model, and the return and risk determine risk aversion (decision D23).

**Limits and how we differ:** Their portfolio includes assets that cannot be bought through a fund, such as private real estate. Each asset class is represented here by US-listed ETFs, and the government bonds of all countries by US Treasuries.

## Levine, Ooi, Richardson and Sasseville (2018)

**Citation:** Levine, A., Ooi, Y. H., Richardson, M., and Sasseville, C. (2018). Commodities for the Long Run. *Financial Analysts Journal*, 74(2), 55-68.

**Summary:** Most studies of commodity futures cover only recent decades. This paper builds a dataset that begins in 1877, which allows the authors to examine how commodities performed across many periods of inflation and recession.

**Key result:** Commodity futures earned a positive return on average and had a low correlation with stocks and bonds. They performed well when inflation was rising, but poorly in severe recessions.

**How we use it:** The authors' equal-weight portfolio provides commodity returns for the crises that happened before DBC existed (decision D18).

**Limits and how we differ:** The paper asks whether commodities improve a portfolio over the long run, while this project uses the data to measure losses in specific crises. The portfolio also gives every commodity the same weight, whereas DBC is concentrated in energy, so the two can behave differently when oil prices move sharply.

## Alexander, Baptista and Yan (2011)

**Citation:** Alexander, G. J., Baptista, A. M., and Yan, S. (2011). Bank Regulation and Risk Management: An Assessment of the Basel Market Risk Framework. Conference paper, Deutsche Bundesbank and ZEW, Eltville, October 2011.

**Summary:** Before 2008, banks were required to limit risk with Value-at-Risk (VaR) and stress tests, and still suffered large trading losses. The paper asks whether portfolios can meet both requirements and remain exposed to extreme losses, measured by the average loss in the worst 1% of months (CVaR).

**Key result:** For a given expected return, the authors compare the riskiest portfolio that meets each set of limits with the safest one available. Stress tests alone allow an average of 15.5 percentage points of additional CVaR a month, VaR alone allows 3.9, and the two together 2.0. The stress tests are passed mainly by portfolios that profit when stocks fall and lose when they rise.

**How we use it:** The crisis limit is added to the volatility limit and does not replace it, and short selling is not allowed (decision D20). The portfolio is also tested on crises that were not used to build it.

**Limits and how we differ:**
- The main analysis uses two events, the crash of 1987 and September 2001, both of which were sudden falls in stocks. We use three crises with different causes, lasting from 14 to 21 months.
- The authors search for the riskiest portfolio that meets the limits. We select the one with the highest growth, so their figures describe an extreme case.
- Most of their results allow short selling. They report that the problem is smaller without it, but do not give figures.

## Basak, Shapiro and Teplá (2006)

**Citation:** Basak, S., Shapiro, A., and Teplá, L. (2006). Risk Management with Benchmarking. *Management Science*, 52(4), 542-557.

**Summary:** The paper studies a manager whose return must, with a set probability, not fall below that of a benchmark by more than a given amount.

**Key result:** The benchmark and the size of the permitted shortfall determine when the manager performs better or worse than the benchmark. The choice of benchmark is therefore part of the risk decision.

**How we use it:** It supports a crisis limit set relative to a benchmark instead of at a fixed level (decision D20).

**Limits and how we differ:** The model contains one stock index and cash, and is theoretical. It does not consider 60/40 or specify a level for the limit, which are our choices.

## Takahashi and Alexander (2002)

**Citation:** Takahashi, D., and Alexander, S. (2002). Illiquid Alternative Asset Fund Modeling. *The Journal of Portfolio Management*, 28(2), 90-100.

**Summary:** The paper presents a model for projecting the cash flows and value of illiquid funds, developed at the Yale Investments Office. Investors choose how much to commit, but not when the money is called or returned.

**Key result:** A small number of inputs reproduces the general pattern of Yale's own funds, once the inputs are adjusted to each group of funds.

**How we use it:** It provides the capital calls, distributions and value of each private equity fund (methodology 7.1).

**Limits and how we differ:**
- The inputs were chosen after the results were known, so the fit is not a test of forecasting ability.
- The growth rate is replaced with a current forecast (decision D29).
- The authors suggest changing the inputs for weak markets but do not model a crisis. The crisis years are our addition (decision D30).

## Working (1960)

**Citation:** Working, H. (1960). Note on the Correlation of First Differences of Averages in a Random Chain. *Econometrica*, 28(4), 916-918.

**Summary:** The paper examines what happens when a price series is averaged within each period before its changes are calculated.

**Key result:** Even if prices move at random, the changes between averages are correlated with each other, at about 0.25. The pattern is created by the averaging and is not a property of the market.

**How we use it:** Returns are calculated from month-end prices (decision D3). Where a source reports only monthly averages, as for gold and corporate bond yields, the series is not used to measure volatility or correlation.

**Limits and how we differ:** The result assumes that prices follow a random walk, which is an approximation for real markets.
