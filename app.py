import altair as alt
import pandas as pd
import streamlit as st

from src.costs import after_fee, after_tax_value
from src.data_loader import drop_partial_month, load_monthly_returns
from src.optimizer import max_cagr_portfolio, portfolio_stats, sample_estimates
from src.stress import CRISES, crisis_returns
from src.universe import UNIVERSE

# Dark enough for white labels to be readable in light and dark mode
BAR_COLOR = "#256abf"


@st.cache_data(show_spinner="Downloading fund prices. This can take a minute.")
def load_returns():
    """Monthly returns of the 19 funds with a full history from 2008."""
    # These three started after 2008, so they are left out.
    tickers = [t for t in UNIVERSE if t not in ("BIZD", "BTC-USD", "DBMF")]

    # Downloads sometimes fail and leave blanks, so try up to three times.
    for _ in range(3):
        returns = drop_partial_month(load_monthly_returns(tickers)).loc["2008-01":]
        if returns.shape[1] == len(tickers) and not returns.isna().any().any():
            return returns

    # Streamlit does not remember a result that raised an error, so
    # refreshing the page tries again.
    raise ValueError("Some fund prices did not download.")


st.title("Portfolio Stress Lab")
try:
    returns = load_returns()
except ValueError:
    st.error("Some fund prices did not download. Wait a minute, then refresh the page.")
    st.stop()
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

# Money left after each crisis. The ETF data starts in 2008, so the six older
# crises need the long-history files.
recent = {name: dates for name, dates in CRISES.items() if dates[0] >= "2008"}
losses = crisis_returns(returns, portfolios[choice], recent)
left = pd.DataFrame({
    "Crisis": losses.index,
    "Money left ($)": amount * (1 + losses.values),
    "Label": [f"${amount * (1 + loss):,.0f} ({loss:+.0%})" for loss in losses],
})

st.subheader("What was left after each crisis")
bars = alt.Chart(left).encode(
    # The axis ends at the amount invested, so the empty space is the loss.
    x=alt.X("Money left ($)", scale=alt.Scale(domain=[0, max(amount, left["Money left ($)"].max())])),
    y=alt.Y("Crisis", sort=None, title=None, axis=alt.Axis(labelLimit=0)),
    tooltip=["Crisis", alt.Tooltip("Label", title="Money left")],
)
st.altair_chart(
    bars.mark_bar(size=24, color=BAR_COLOR) + bars.mark_text(align="right", dx=-8, color="white").encode(text="Label"),
    height=200,
)
st.write(
    f"Each bar is what was left if you invested \\${amount:,} just before that crisis. "
    "The empty space on the right is what you lost."
)
if choice == "Optimized":
    st.write(
        "This portfolio learned from the 2008 crisis, so only 2020 and 2022 are fair tests of it."
    )
st.caption(
    "Past results, not a prediction. The results above do not include inflation, fees or taxes. "
    "The split between funds is reset every month."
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
