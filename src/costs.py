"""
Costs paid by the investor on top of the fund fees already in ETF returns.
"""


def after_fee(returns, annual_fee):
    """
    Monthly returns after an annual fee charged on the whole portfolio.

    annual_fee: fee as a decimal (0.01 = 1%)
    """
    return (1 + returns) * (1 - annual_fee) ** (1 / 12) - 1


def after_tax_value(returns, invested, payout_yield, payout_tax, gain_tax):
    """
    Value of a portfolio after tax, if every fund is sold in the last month.

    returns:      monthly total returns, one column per fund
    invested:     amount put into each fund at the start
    payout_yield: annual interest and dividends of each fund (0.04 = 4%)
    payout_tax:   tax rate on payouts, for each fund
    gain_tax:     tax rate on gains when sold, for each fund

    Funds are held without rebalancing. Payouts are reinvested after tax.
    """
    value = invested.copy()
    cost = invested.copy()     # money already taxed, so not taxed again

    for _, month in returns.iterrows():
        payout = value * payout_yield / 12
        tax = payout * payout_tax
        value = value * (1 + month) - tax
        cost = cost + payout - tax

    # Losses in one fund reduce the tax on gains in another.
    tax_on_sale = ((value - cost) * gain_tax).sum()
    return value.sum() - max(tax_on_sale, 0)
