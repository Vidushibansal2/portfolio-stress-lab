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

**Summary:** The Fed publishes Treasury yields for free, but monthly bond returns usually have to be bought. Swinkels turns the month-end 10-year yield into monthly returns using duration and convexity, and compares the result with four commercial series.

**Key result:** His series is close to all four (R-squared of 0.93 to 0.998), so returns built from public yields are good enough for research.

**How we use it:** It supports building our long-history bond returns from yields, and using month-end yields instead of monthly averages. His later spreadsheet reprices the bond exactly, as we do.

**Limits and how we differ:**
- The paper estimates price changes. We calculate them from the bond's cash flows, which matters most in large rate moves.
- He leaves out roll-down and we include it. Roll-down is real, but its size has to be estimated. We read the aged bond's yield off a curve through the 5, 7 and 10-year yields. For 1973 to 2018 our average return is 7.43% a year, against 7.25% without roll-down and 7.26% for CRSP.
- The method ignores defaults, so it only suits government bonds.
