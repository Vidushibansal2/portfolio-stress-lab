# Literature notes

Each entry: what the paper shows, what we take from it, and where our setup differs.

## Chopra and Ziemba (1993)

**Citation:** Chopra, V. K., and Ziemba, W. T. (1993). The effect of errors in means, variances, and covariances on optimal portfolio choice. *Journal of Portfolio Management*, 19(2), 6-11.

**Summary:** The authors measure how much an investor loses when mean-variance optimization is run on inputs with estimation error. Using monthly returns on ten Dow stocks from 1980 to 1989, they treat the historical parameters as the truth, add random errors to one type of input at a time (means, variances or covariances), re-optimize, and compare the resulting portfolio with the true optimum using the percentage loss in cash equivalent.

**Key result:** Errors in means are far more costly than errors in risk estimates. For a risk tolerance of 50, a typical institutional level, the average loss from errors in means was about 11 times that from errors in variances and about 22 times that from errors in covariances. The gap widens for more aggressive investors (about 21 and 57 times at a risk tolerance of 75) and narrows for conservative ones (about 3 and 5 times at 25).

**How we use it:** This is the main justification for not running plain mean-variance optimization on historical means. It motivates using Black-Litterman for expected returns, and shrinkage and resampling to stabilize the optimizer. [Update this line as each method is built.]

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
- Factor exposures are assumed to be constant. We test whether correlations change in a crisis.
- Private assets and liquidity risk are not covered.
