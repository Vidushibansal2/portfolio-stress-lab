"""
Cash flows and value of a private equity fund, after Takahashi and Alexander (2002).
"""

import pandas as pd


def fund_cash_flows(commitment, call_rates, life, bow, growth):
    """
    Capital calls, distributions and net asset value for each year of one fund.

    commitment: money promised to the fund
    call_rates: share of the unfunded commitment called in years 1, 2, 3 and so
        on. The last rate is used for all later years.
    life: years until the fund closes
    bow: how late distributions come. Higher means later.
    growth: yearly growth of the fund as a decimal (0.13 = 13%)

    Calls are paid at the end of the year, so they start to grow the year after.
    The minimum yield in the paper is left out, because it is zero for private equity.
    """
    unfunded, nav = commitment, 0.0
    rows = {}
    for year in range(1, life + 1):
        # 1. The fund grows
        nav = nav * (1 + growth)

        # 2. It pays out a share
        distribution = nav * (year / life) ** bow

        # 3. It calls money
        rate = call_rates[min(year, len(call_rates)) - 1]
        call = unfunded * rate
        unfunded = unfunded - call

        # 4. Value at the end of the year
        nav = nav - distribution + call

        rows[year] = {
            "Call": call,
            "Distribution": distribution,
            "Unfunded": unfunded,
            "NAV": nav,
        }

    table = pd.DataFrame(rows).T
    table["Net cash, cumulative"] = (table["Distribution"] - table["Call"]).cumsum()
    return table
