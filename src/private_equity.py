"""
Cash flows and value of a private equity fund, after Takahashi and Alexander (2002).
"""

import pandas as pd


def fund_cash_flows(commitment, call_rates, life, bow, growth, crisis=None):
    """
    Capital calls, distributions and net asset value for each year of one fund.

    commitment: money promised to the fund
    call_rates: share of the unfunded commitment called in years 1, 2, 3 and so
        on. The last rate is used for all later years.
    life: years until the fund closes, or longer if it would close in a crisis
    bow: how late distributions come. Higher means later.
    growth: yearly growth of the fund as a decimal (0.13 = 13%)
    crisis: what is different in crisis years. For each year, "growth" replaces
        the normal growth, and "payouts" and "calls" multiply the normal rates.
        {5: {"growth": -0.20, "payouts": 0.80, "calls": 1.0}} is a crisis in
        year 5 with a 20% loss, payouts cut by 20% and unchanged calls.

    Calls are paid at the end of the year, so they start to grow the year after.
    The minimum yield in the paper is left out, because it is zero for private equity.
    """
    normal = {"growth": growth, "payouts": 1.0, "calls": 1.0}
    crisis = crisis or {}

    # A fund that should close in a crisis stays open until the crisis is over
    last_year = life
    while last_year in crisis:
        last_year += 1

    unfunded, nav = commitment, 0.0
    rows = {}
    for year in range(1, last_year + 1):
        now = crisis.get(year, normal)

        # 1. The fund grows
        nav = nav * (1 + now["growth"])

        # 2. It pays out a share
        distribution = nav * min(year / life, 1) ** bow * now["payouts"]

        # 3. It calls money, but never more than the investor still owes
        rate = call_rates[min(year, len(call_rates)) - 1]
        call = unfunded * min(rate * now["calls"], 1)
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


def program_cash_flows(commitments, fund, crisis=None):
    """
    Capital calls, distributions and value of all funds together, by calendar year.

    commitments: money promised to a new fund in years 1, 2, 3 and so on
    fund: the inputs of fund_cash_flows, the same for every fund
    crisis: as in fund_cash_flows, but by calendar year
    """
    total = pd.DataFrame()
    for start, amount in enumerate(commitments, start=1):
        # The same calendar year is a different year of life for each fund
        own_crisis = {
            year - start + 1: change for year, change in (crisis or {}).items()
        }
        flows = fund_cash_flows(amount, **fund, crisis=own_crisis)

        # Back to calendar years, then add this fund to the others
        flows.index = flows.index + start - 1
        total = total.add(flows, fill_value=0)

    table = total.loc[: len(commitments), ["Call", "Distribution", "Unfunded", "NAV"]]
    return table.assign(**{"Net cash": table["Distribution"] - table["Call"]})
