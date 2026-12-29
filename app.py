from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from src.correlation import rolling_correlation
from src.costs import after_fee, after_tax_value
from src.data_loader import drop_partial_month, load_monthly_returns
from src.inflation import inflation_from_cpi, load_cpi, real_return
from src.long_history import join_histories, load_long_history
from src.optimizer import max_cagr_portfolio, portfolio_stats, sample_estimates
from src.stress import CRISES, crisis_returns
from src.universe import UNIVERSE

# Dark enough for white labels to be readable in light and dark mode
BAR_COLOR = "#256abf"

DATA_FOLDER = Path(__file__).parent / "data"

# Every result stops here, so the numbers do not change from month to month
LAST_MONTH = "2026-10"


@st.cache_data(show_spinner="Downloading fund prices. This can take a minute.")
def load_returns():
    """Monthly returns of the 19 funds that have every month from 2008."""
    # These three started after 2008, so they are left out.
    tickers = [t for t in UNIVERSE if t not in ("BIZD", "BTC-USD", "DBMF")]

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
    return history, history.apply(lambda asset: real_return(asset, inflation))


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

st.write(f"Loaded {len(returns)} months of returns for {returns.shape[1]} funds.")

# The three portfolios to choose from. Returns and risk are learned from data up
# to December 2019 only, so 2020 and later are a fair test (as in notebook 02).
unseen = returns.loc["2020-01":]
mu, sigma = sample_estimates(returns.loc[:"2019-12"])

equal = pd.Series(1 / len(mu), index=mu.index)

sixty_forty = pd.Series(0.0, index=mu.index)
sixty_forty[["SPY", "IEF"]] = [0.60, 0.40]

# The optimized portfolio may take as much risk as 60/40.
# rf only affects the Sharpe ratio, which is not used here.
max_vol = portfolio_stats(sixty_forty, mu, sigma, rf=0)["Volatility"]
optimized = max_cagr_portfolio(mu, sigma, max_vol)

# The solver leaves tiny amounts, such as 0.000001%, in funds it does not want.
optimized = optimized.where(optimized > 0.0001, 0)
optimized = optimized / optimized.sum()

portfolios = {"Equal weight": equal, "60/40": sixty_forty, "Optimized": optimized}
OWN = "Your own"
choice = st.selectbox("Choose a portfolio", [*portfolios, OWN])

if choice == OWN:
    # Starts as 60/40, so there is always a working example to change.
    funds = st.multiselect(
        "Choose your funds",
        list(returns.columns),
        default=["SPY", "IEF"],
        format_func=UNIVERSE.get,
    )
    percent = {
        fund: st.number_input(
            f"{UNIVERSE[fund]} (%)",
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
    "Fund": [UNIVERSE[ticker] for ticker in weights.index],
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

def show_growth(name, period_returns):
    """Show what the amount became if this portfolio was held for a period."""
    # The period is passed to crisis_returns as one long "crisis", so the
    # compounding is done by the project's own code.
    first, last = period_returns.index[0], period_returns.index[-1]
    period = {"Period": (f"{first:%Y-%m}", f"{last:%Y-%m}")}
    growth = crisis_returns(period_returns, portfolios[name], period)["Period"]
    st.metric(
        f"{name}: \\${amount:,} invested from {first:%B %Y} to {last:%B %Y}",
        f"${amount * (1 + growth):,.0f}",
        f"{growth:+.0%}",
    )


st.subheader("What your money became")
if choice == "Optimized":
    st.write(
        "**The fair test: years it had never seen.** This portfolio was chosen using data "
        "up to December 2019, so only the results from January 2020 show how well it works."
    )
    show_growth("Optimized", unseen)
    show_growth("60/40", unseen)
    st.write(
        "**The years it learned from.** It was picked because it did well in these years, "
        "so this result looks better than it would have in real life."
    )
    show_growth("Optimized", returns.loc[:"2019-12"])
else:
    show_growth(choice, returns)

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
        no_data[name] = [UNIVERSE[ticker] for ticker in blank]
covered = {name: dates for name, dates in crises.items() if name not in no_data}

losses = crisis_returns(crisis_data, weights, covered)
left = pd.DataFrame({
    "Crisis": losses.index,
    "Money left ($)": amount * (1 + losses.values),
    "Label": [f"${amount * (1 + loss):,.0f} ({loss:+.0%})" for loss in losses],
})

st.subheader("What was left after each crisis")
bars = alt.Chart(left).encode(
    # The axis ends at the amount invested, so the empty space is the loss.
    x=alt.X("Money left ($)", scale=alt.Scale(domain=[0, max(amount, left["Money left ($)"].max())])),
    y=alt.Y("Crisis", sort=list(covered), title=None, axis=alt.Axis(labelLimit=0)),
    tooltip=["Crisis", alt.Tooltip("Label", title="Money left")],
)
st.altair_chart(
    bars.mark_bar(size=24, color=BAR_COLOR) + bars.mark_text(align="right", dx=-8, color="white").encode(text="Label"),
    height=80 + 40 * len(left),
)
st.write(
    f"Each bar is what was left if you invested \\${amount:,} just before that crisis. "
    "The empty space on the right is what you lost."
)
if real_history is None:
    st.info(
        "The older data files are missing, so this shows only the three latest crises, "
        "before inflation."
    )
else:
    st.write(
        "These losses are after inflation. If prices rise while your investments fall, "
        "your money buys even less, so the loss is bigger."
    )
if no_data:
    funds_without_data = sorted({fund for funds in no_data.values() for fund in funds})
    st.warning(
        f"Not shown: {', '.join(no_data)}. We have no reliable data that far back for "
        f"{', '.join(funds_without_data)}, so we leave these crises out instead of guessing."
    )
if choice == "Optimized":
    st.write("This portfolio learned from the 2008 crisis, so 2008 is not a fair test of it.")

st.caption(
    "Past results, not a prediction. Fees and taxes are not included, and the split between "
    "funds is reset every month."
    + (
        " Growth in the section above is before inflation."
        if real_history is None
        else " Growth in the section above is before inflation, and losses here are after it. "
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
    # The optimized portfolio is judged only on the years it had never seen.
    held = unseen if choice == "Optimized" else returns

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
