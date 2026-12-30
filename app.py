from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from src.correlation import rolling_correlation
from src.costs import after_fee, after_tax_value
from src.data_loader import drop_partial_month, load_monthly_returns
from src.inflation import inflation_from_cpi, load_cpi, real_return
from src.long_history import join_histories, load_long_history
from src.optimizer import (
    max_cagr_portfolio,
    portfolio_stats,
    resampled_weights,
    sample_estimates,
    shrunk_estimates,
)
from src.performance import max_drawdown
from src.stress import CRISES, crisis_limits, crisis_returns
from src.universe import FULL_NAMES, UNIVERSE

# Dark enough for white labels to be readable in light and dark mode
BAR_COLOR = "#256abf"

DATA_FOLDER = Path(__file__).parent / "data"

# These three started after 2008
LEFT_OUT = ["BIZD", "BTC-USD", "DBMF"]

# Every result stops here, so the numbers do not change from month to month
LAST_MONTH = "2026-10"

# The crises the crisis-limit portfolio is built on (as in notebook 03)
BUILD_CRISES = ["1973-74 oil shock", "1980-82 recession", "2008 financial crisis"]

# How each portfolio is picked, and why it can do worse later
SAME_LIMITS = "no more volatility than 60/40 and at most 25% in one fund"
EXPLANATIONS = {
    "Optimized": (
        f"the highest growth, with {SAME_LIMITS}.",
        "it learns from past returns, and those are a bad guide to the future.",
    ),
    "Ledoit-Wolf": (
        "the same as Optimized, but it trusts past correlations less and moves them toward zero. "
        "The data decides how far.",
        "it only corrects the correlations. It still trusts past returns as much as Optimized does.",
    ),
    "Resampled": (
        "it makes 500 made-up histories that could have happened, optimizes each one and takes the "
        "average. This spreads your money over more funds.",
        "every made-up history is based on the same real years, so if those years were unusual, "
        "this portfolio is wrong too.",
    ),
    "Crisis limit": (
        f"the highest growth, with {SAME_LIMITS}. It also may not lose more than two-thirds of what "
        "60/40 lost, after inflation, in 1973-74, 1980-82 and 2008. It chooses from the 11 funds "
        "with data back to the 1970s.",
        "the limit only covers those three crises, and the next one can be different.",
    ),
}


def as_percent(value, digits=0):
    """0.123 becomes "+12%". Anything that rounds to zero is "0%", never "-0%"."""
    rounded = round(value * 100, digits)
    return f"{rounded:+.{digits}f}%" if rounded else "0%"


def month_range(start, end):
    """Two dates or "YYYY-MM" texts as "Jan 1973 to Sep 1974"."""
    return f"{pd.Timestamp(start):%b %Y} to {pd.Timestamp(end):%b %Y}"


@st.cache_data(show_spinner="Downloading fund prices. This can take a minute.")
def load_returns():
    """Monthly returns of the 19 funds that have every month from 2008."""
    tickers = [t for t in UNIVERSE if t not in LEFT_OUT]

    # Downloads sometimes fail and leave blanks, so try up to three times.
    for _ in range(3):
        returns = drop_partial_month(load_monthly_returns(tickers))
        since_2008 = returns.loc["2008-01":]
        if returns.shape[1] == len(tickers) and not since_2008.isna().any().any():
            return returns

    # Streamlit does not remember a result that raised an error, so
    # refreshing the page tries again.
    raise ValueError("Some fund prices did not download.")


@st.cache_data
def load_history(etf_returns):
    """
    Monthly returns since 1970, before and after inflation.

    Fund returns are used where they exist and long-history returns before
    that (as in notebook 03). Eight funds have no long history, so their
    earlier months stay blank.
    """
    joined = join_histories(etf_returns, load_long_history(DATA_FOLDER))
    others = etf_returns.drop(columns=joined.columns)
    history = pd.concat([joined, others], axis=1).sort_index().loc["1970":LAST_MONTH]

    inflation = inflation_from_cpi(load_cpi(DATA_FOLDER / "CPIAUCNS.csv"))
    # The inflation file can run past the last return, so keep the same months.
    real_history = history.apply(lambda asset: real_return(asset, inflation)).loc[history.index]
    return history, real_history


@st.cache_data
def load_resampled(mu, sigma, max_vol, months):
    """Average weights of 500 simulated histories (as in notebook 02)."""
    return resampled_weights(mu, sigma, max_vol, months).mean()


def without_tiny_weights(weights):
    """The solver leaves tiny amounts, such as 0.000001%, in funds it does not want."""
    weights = weights.where(weights > 0.0001, 0)
    return weights / weights.sum()


st.title("Portfolio Stress Lab")
try:
    all_returns = load_returns().loc[:LAST_MONTH]
except ValueError:
    st.error("Some fund prices did not download. Wait a minute, then refresh the page.")
    st.stop()
returns = all_returns.loc["2008-01":]

# The long-history files are not on GitHub, so the page also works without them.
try:
    history, real_history = load_history(all_returns)
except FileNotFoundError:
    history = real_history = None

st.write(
    f"Uses {returns.shape[1]} funds, with monthly returns from "
    f"{month_range(returns.index[0], returns.index[-1])}. The project follows {len(UNIVERSE)} funds, "
    f"but three started after 2008 and are left out: {', '.join(FULL_NAMES[t] for t in LEFT_OUT)}. "
    "Including them would mean dropping the 2008 crisis."
)

# The portfolios to choose from. Returns and risk are learned from data up
# to December 2019 only, so 2020 and later are a fair test (as in notebook 02).
unseen = returns.loc["2020-01":]
learned = returns.loc[:"2019-12"]
mu, sigma = sample_estimates(learned)

equal = pd.Series(1 / len(mu), index=mu.index)

sixty_forty = pd.Series(0.0, index=mu.index)
sixty_forty[["SPY", "IEF"]] = [0.60, 0.40]

# The other portfolios may take as much risk as 60/40.
# rf only affects the Sharpe ratio, which is not used here.
max_vol = portfolio_stats(sixty_forty, mu, sigma, rf=0)["Volatility"]
mu_shrunk, sigma_shrunk, _ = shrunk_estimates(learned)

portfolios = {
    "Equal weight": equal,
    "60/40": sixty_forty,
    "Optimized": without_tiny_weights(max_cagr_portfolio(mu, sigma, max_vol)),
    "Ledoit-Wolf": without_tiny_weights(max_cagr_portfolio(mu_shrunk, sigma_shrunk, max_vol)),
    "Resampled": without_tiny_weights(load_resampled(mu, sigma, max_vol, len(learned))),
}

# The crisis limit needs losses from the 1970s, so it only uses funds that have them.
if real_history is not None:
    build = {name: CRISES[name] for name in BUILD_CRISES}
    old_funds = real_history.columns[real_history.loc["1973":].notna().all()]
    limits = crisis_limits(real_history[old_funds], sixty_forty[old_funds], build)
    crisis_limit = max_cagr_portfolio(
        mu[old_funds], sigma.loc[old_funds, old_funds], max_vol, crisis_limits=limits
    )
    portfolios["Crisis limit"] = without_tiny_weights(crisis_limit).reindex(mu.index, fill_value=0.0)

OWN = "Your own"
choice = st.selectbox("Choose a portfolio", [*portfolios, OWN])
if real_history is None:
    st.info("The Crisis limit portfolio needs the older data files, which are missing.")

if choice == OWN:
    # Starts as 60/40, so there is always a working example to change.
    funds = st.multiselect(
        "Choose your funds",
        list(returns.columns),
        default=["SPY", "IEF"],
        format_func=FULL_NAMES.get,
    )
    percent = {
        fund: st.number_input(
            f"{FULL_NAMES[fund]}, %",
            min_value=0.0,
            max_value=100.0,
            value=float(sixty_forty[fund] * 100),
            step=5.0,
            format="%.1f",
            key=f"percent_{fund}",
        )
        for fund in funds
    }

    # Three funds at 33.3% make 99.9%, so a gap of 0.1 is allowed.
    total = sum(percent.values())
    gap = round(100 - total, 1)
    if abs(gap) > 0.1:
        advice = f"Add {gap:.1f}% more." if gap > 0 else f"Take away {-gap:.1f}%."
        st.warning(f"Your percentages add up to {total:.1f}%, not 100%. {advice}")
        st.stop()

    own = pd.Series(0.0, index=mu.index)
    for fund, share in percent.items():
        own[fund] = share / total
    portfolios[OWN] = own

amount = st.number_input("Amount invested ($)", min_value=1, value=100, step=100)

# Chart of the chosen portfolio
weights = portfolios[choice]
weights = weights[weights > 0.001]
chart = pd.DataFrame({
    "Fund": [FULL_NAMES[ticker] for ticker in weights.index],
    "Share of your money (%)": (weights.values * 100).round(1),
})

st.subheader("What your portfolio holds" if choice == OWN else f"What the {choice} portfolio holds")
st.altair_chart(
    alt.Chart(chart).mark_bar(color=BAR_COLOR).encode(
        x="Share of your money (%)",
        # Largest share first. labelLimit=0 means names are never cut off.
        y=alt.Y("Fund", sort="-x", title=None, axis=alt.Axis(labelLimit=0)),
        tooltip=["Fund", "Share of your money (%)"],
    )
)
st.write("Each bar is the share of your money in that fund. The bars add up to 100%.")

if choice in EXPLANATIONS:
    how, why_worse = EXPLANATIONS[choice]
    st.write(f"**How it is picked:** {how}")
    st.write(f"**Why it can do worse later:** {why_worse}")


def results(name, period_returns):
    """Growth, volatility and maximum drawdown of a portfolio over a period."""
    # The period is passed to crisis_returns as one long "crisis", so the
    # compounding is done by the project's own code.
    period = {"Period": (f"{period_returns.index[0]:%Y-%m}", f"{period_returns.index[-1]:%Y-%m}")}
    held = portfolios[name]
    return {
        "Growth": crisis_returns(period_returns, held, period)["Period"],
        # rf only affects the Sharpe ratio, which is not used here.
        "Volatility": portfolio_stats(held, *sample_estimates(period_returns), rf=0)["Volatility"],
        "Drawdown": max_drawdown(period_returns @ held),
    }


def comparison(period_returns):
    """Table of every portfolio over the same dates."""
    rows = {}
    for name in portfolios:
        result = results(name, period_returns)
        rows[name] = {
            f"\\${amount:,} became": f"\\${amount * (1 + result['Growth']):,.0f}",
            "Growth": as_percent(result["Growth"]),
            "Volatility": f"{result['Volatility']:.1%}",
            "Maximum drawdown": as_percent(result["Drawdown"], 1),
        }
    return pd.DataFrame(rows).T.rename_axis("Portfolio")


# Every portfolio is shown over the same dates, so the numbers can be compared.
st.subheader("What your money became")
result = results(choice, unseen)
dates = month_range(unseen.index[0], unseen.index[-1])
st.write(f"**{choice}, {dates}**")
growth_box, volatility_box, drawdown_box = st.columns(3)
growth_box.metric(
    f"\\${amount:,} became",
    f"${amount * (1 + result['Growth']):,.0f}",
    as_percent(result["Growth"]),
    # Streamlit shows a green arrow for any text without a minus sign.
    delta_color="normal" if round(result["Growth"] * 100) else "off",
)
volatility_box.metric("Volatility (a year)", f"{result['Volatility']:.1%}")
drawdown_box.metric("Maximum drawdown", as_percent(result["Drawdown"], 1))
st.write(
    "Volatility is how much returns usually swing in a year. Maximum drawdown is the biggest "
    "fall from a high point, using month-end values. Smaller is calmer for both."
)

st.write(f"**All portfolios, {dates}.** This is the fair test: none of the ready-made portfolios was built using these years.")
st.table(comparison(unseen))

st.write(
    f"**All portfolios, {month_range(learned.index[0], learned.index[-1])}.** "
    f"{', '.join(name for name in EXPLANATIONS if name in portfolios)} were picked using these "
    "years, so their results here look better than they would have in real life."
)
st.table(comparison(learned))

# Money left after each crisis, after inflation if the data files are there
weights = portfolios[choice]
if real_history is None:
    crisis_data = returns
    crises = {name: dates for name, dates in CRISES.items() if dates[0] >= "2008"}
else:
    crisis_data = real_history
    crises = CRISES

# Leave a crisis out if any fund in the portfolio has no data for it.
no_data = {}
for name, (start, end) in crises.items():
    window = crisis_data.loc[start:end, weights[weights != 0].index]
    blank = window.columns[window.isna().any()]
    if len(blank) > 0:
        no_data[name] = [FULL_NAMES[ticker] for ticker in blank]
covered = {name: dates for name, dates in crises.items() if name not in no_data}

labels = {name: f"{name} ({month_range(*dates)})" for name, dates in covered.items()}
losses = crisis_returns(crisis_data, weights, covered)
left = pd.DataFrame({
    "Crisis": [labels[name] for name in losses.index],
    "Money left ($)": amount * (1 + losses.values),
    "Label": [f"${amount * (1 + loss):,.0f} ({as_percent(loss)})" for loss in losses],
})

st.subheader("What was left after each crisis")
st.write(
    "A crisis here is a time when US stocks or 10-year US Treasury bonds lost at least 20% "
    "after inflation, within about two years."
)
bars = alt.Chart(left).encode(
    x=alt.X("Money left ($)", scale=alt.Scale(domain=[0, 1.02 * max(amount, left["Money left ($)"].max())])),
    y=alt.Y(
        "Crisis",
        sort=list(labels.values()),
        title=None,
        # Puts the dates on a second line, so the bars have room on a phone.
        axis=alt.Axis(labelLimit=0, labelExpr="[split(datum.label, ' (')[0], '(' + split(datum.label, ' (')[1]]"),
    ),
    tooltip=["Crisis", alt.Tooltip("Label", title="Money left")],
)
invested_line = alt.Chart(pd.DataFrame({"Money left ($)": [amount]})).mark_rule(
    color="gray", strokeDash=[4, 4], strokeWidth=2
).encode(x="Money left ($)")
st.altair_chart(
    bars.mark_bar(size=24, color=BAR_COLOR)
    + invested_line
    + bars.mark_text(align="right", dx=-8, color="white").encode(text="Label"),
    height=80 + 40 * len(left),
)
st.write(
    f"Each bar is what was left if you invested \\${amount:,} just before that crisis. The dashed "
    "line is the amount you put in: a bar that stops before it lost money, and a bar that "
    "passes it made money."
)
if real_history is None:
    st.info(
        "The older data files are missing, so this shows only the three latest crises, "
        "before inflation."
    )
else:
    st.write(
        "The bars are after inflation. If prices rise while your investments fall, your money "
        "buys even less, so the loss is bigger."
    )
    before_inflation = crisis_returns(history, weights, covered)
    st.table(pd.DataFrame({
        "Crisis": list(labels.values()),
        "Before inflation": [as_percent(loss, 1) for loss in before_inflation],
        "After inflation": [as_percent(loss, 1) for loss in losses],
    }).set_index("Crisis"))
if no_data:
    funds_without_data = sorted({fund for funds in no_data.values() for fund in funds})
    st.warning(
        f"Not shown: {', '.join(no_data)}. We have no reliable data that far back for "
        f"{', '.join(funds_without_data)}, so we leave these crises out instead of guessing."
    )
if choice == "Crisis limit":
    st.write(
        "This portfolio was built to limit its losses in 1973-74, 1980-82 and 2008, so those three "
        "are not a fair test of it."
    )
elif choice in EXPLANATIONS:
    st.write("This portfolio learned from the 2008 crisis, so 2008 is not a fair test of it.")

st.caption(
    "Past results, not a prediction. Fees and taxes are not included, and the split between "
    "funds is reset every month."
    + (
        " Growth in the section above is before inflation."
        if real_history is None
        else " Growth in the section above is before inflation, and the bars here are after it. "
        "For years before a fund existed, we use older data for the same kind of investment."
    )
)

# Fees and taxes are separate from the main results and start at zero.
st.subheader("What fees and taxes would cost you")
fee = st.number_input("Advisor fee (% a year)", 0.0, 10.0, 0.0, step=0.25)
gain_tax = st.number_input("Tax on gains when you sell (%)", 0.0, 100.0, 0.0, step=5.0)
payout_tax = st.number_input("Tax on interest and dividends (%)", 0.0, 100.0, 0.0, step=5.0)
payout_yield = st.number_input(
    "Interest and dividends your funds pay (% a year)", 0.0, 20.0, 0.0, step=0.5
)

if payout_tax > 0 and payout_yield == 0:
    st.info("Enter how much interest and dividends your funds pay, or that tax will be zero.")

if fee > 0 or gain_tax > 0 or payout_tax > 0:
    invested = amount * portfolios[choice]
    # The same dates as the main result, for every portfolio
    held = unseen

    def value_after(fee, gain_tax, payout_tax):
        """Final value, using the same rates (in percent) for every fund."""
        def every_fund(percent):
            return pd.Series(percent / 100, index=invested.index)

        return after_tax_value(
            after_fee(held, fee / 100),
            invested,
            every_fund(payout_yield),
            every_fund(payout_tax),
            every_fund(gain_tax),
        )

    # All three use the same method, so the differences are only fees and taxes.
    before = value_after(0, 0, 0)
    with_fee = value_after(fee, 0, 0)
    with_both = value_after(fee, gain_tax, payout_tax)

    st.table(pd.DataFrame({
        "Step": ["Before fees and taxes", "Lost to fees", "Lost to taxes", "What you keep"],
        "Amount": [
            f"${before:,.0f}",
            f"${before - with_fee:,.0f}",
            f"${with_fee - with_both:,.0f}",
            f"${with_both:,.0f}",
        ],
    }).set_index("Step"))
    st.write(f"Bought in {held.index[0]:%B %Y} and sold in {held.index[-1]:%B %Y}.")
    st.caption(
        "The starting figure differs from the one near the top of the page. Here you buy "
        "once and hold until the end, because resetting the split every month would trigger "
        "tax each time. Every fund uses the same tax rates, but real rates vary by fund, "
        "income and country. This is an estimate, not tax advice."
    )

# The same for every portfolio, so it comes last
st.subheader("Do Treasuries still cushion a fall in stocks?")
if history is None:
    st.info("This chart needs the older data files, which are missing.")
else:
    together = rolling_correlation(history["SPY"], history["IEF"]).rename_axis("Month").reset_index()
    together["Label"] = together["correlation"].map("{:+.2f}".format)
    line = alt.Chart(together).encode(
        x=alt.X("Month:T", title=None),
        y=alt.Y("correlation", title="Correlation", scale=alt.Scale(domain=[-1, 1])),
        tooltip=[alt.Tooltip("Month:T", format="%B %Y"), alt.Tooltip("Label", title="Correlation")],
    )
    zero = alt.Chart(pd.DataFrame({"correlation": [0]})).mark_rule(color="gray").encode(y="correlation")
    nearest = alt.selection_point(on="pointerover", nearest=True, fields=["Month"], empty=False)
    point = line.mark_point(size=70, filled=True, color=BAR_COLOR).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0))
    ).add_params(nearest)
    st.altair_chart(zero + line.mark_line(strokeWidth=2, color=BAR_COLOR) + point, height=300)
    st.write(
        "Each point looks at the 3 years before it. Below zero, US stocks and Treasuries "
        "usually moved in opposite directions, so Treasuries helped when stocks fell. "
        "Above zero, they usually moved together, so Treasuries helped less."
    )
    st.caption(
        "Source: Yahoo Finance for SPY (US stocks) and IEF (Treasuries). For the years before "
        "those funds existed, stocks are the US market from Ken French's data library, and "
        "Treasuries are 10-year bonds priced from the Federal Reserve's H.15 yields. "
        f"Data to {history.index[-1]:%B %Y}, before inflation."
    )

st.divider()
st.caption(
    "Data: fund prices from Yahoo Finance."
    + (
        ""
        if history is None
        else " Older returns from Ken French's data library (US stocks, small companies, Treasury "
        "bills), the Federal Reserve (Treasury yields, US dollar), Moody's through FRED (corporate "
        "bonds), Nareit (property), the World Bank (gold) and AQR Capital Management, LLC "
        "(commodities). Inflation from the US Bureau of Labor Statistics."
    )
    + f" Data to {returns.index[-1]:%B %Y}."
)
st.caption("For research and education only. This is not investment advice.")
