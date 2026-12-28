import altair as alt
import pandas as pd
import streamlit as st

from src.data_loader import drop_partial_month, load_monthly_returns
from src.optimizer import max_cagr_portfolio, portfolio_stats, sample_estimates
from src.stress import CRISES, crisis_returns
from src.universe import UNIVERSE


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

# The three portfolios to choose from
mu, sigma = sample_estimates(returns)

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
st.bar_chart(chart, x="Fund", y="Share of your money (%)", horizontal=True)
st.write("Each bar is the share of your money in that fund. The bars add up to 100%.")

# Gain or loss over the whole period. It is passed to crisis_returns as one
# long "crisis", so the compounding is done by the project's own code.
first, last = returns.index[0], returns.index[-1]
whole_period = {"Whole period": (f"{first:%Y-%m}", f"{last:%Y-%m}")}
growth = crisis_returns(returns, portfolios[choice], whole_period)["Whole period"]

st.subheader("What your money became")
st.metric(
    f"\\${amount:,} invested from {first:%B %Y} to {last:%B %Y}",
    f"${amount * (1 + growth):,.0f}",
    f"{growth:+.0%}",
)
if choice == "Optimized":
    st.warning(
        "This portfolio was chosen using data from these same years, "
        "so its results look better than they would have in real life."
    )

# Money left after each crisis. The ETF data starts in 2008, so the six older
# crises need the long-history files.
recent = {name: dates for name, dates in CRISES.items() if dates[0] >= whole_period["Whole period"][0]}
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
    y=alt.Y("Crisis", sort=None, title=None, axis=alt.Axis(labelLimit=200)),
    tooltip=["Crisis", alt.Tooltip("Label", title="Money left")],
)
st.altair_chart(
    bars.mark_bar(size=24) + bars.mark_text(align="right", dx=-8, color="black").encode(text="Label"),
    height=200,
)
st.write(
    f"Each bar is what was left if you invested \\${amount:,} just before that crisis. "
    "The empty space on the right is what you lost."
)
st.caption(
    "Past results, not a prediction. Inflation, fees and taxes are not included. "
    "The split between funds is reset every month."
)
