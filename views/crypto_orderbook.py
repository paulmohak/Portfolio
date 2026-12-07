import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import ui
from lib.style import SERIES, TEXT_2, style

REPO = "https://github.com/paulmohak/Cryptocurrency-Arbitrage"

ui.page_header(
    "Project · Machine learning on time series",
    "Can an order book predict a profitable crypto trade?",
    "Given a snapshot of the BTC limit order book, can we tell whether a quick buy-then-sell round trip "
    "will make money <b>after trading fees</b>? I built the full workflow: realistic labels from simulated "
    "fills, leakage-free features, time-based validation and an honest backtest. <b>The model ranks trades "
    "well (ROC AUC 0.877), but at a 0.1% fee almost no round trip is profitable, so it loses less money "
    "than trading blindly rather than making money.</b>",
    actions=[("View code on GitHub", REPO),
             ("Kaggle dataset", "https://www.kaggle.com/datasets/martinsn/high-frequency-crypto-limit-order-book-data")],
)

k = st.columns(4)
k[0].metric("Order-book snapshots", "1.03M", "BTC, 1-second, Apr 2021", delta_color="off", delta_arrow="off")
k[1].metric("Profitable after fees", "0.035%", "of all round trips", delta_color="off", delta_arrow="off")
k[2].metric("Mean net return", "−0.203%", "≈ the 0.2% fee cost", delta_color="off", delta_arrow="off")
k[3].metric("Test ROC AUC", "0.877", "gradient boosting", delta_color="off", delta_arrow="off")

tab_results, tab_sim, tab_method = st.tabs(["Backtest results", "Why fees win (interactive)", "How it works"])

# ---------------------------------------------------------------- results
with tab_results:
    bt = pd.DataFrame({
        "strategy": ["Model strategy", "Always trade"],
        "trades": [8413, 41224],
        "mean_net": [-0.214, -0.206],
        "hit_rate": [0.6, 0.1],
        "total_net": [-1801.48, -8499.36],
    })
    c1, c2, c3 = st.columns(3, gap="medium")
    for col, field, title, fmt in (
            (c1, "hit_rate", "Hit rate (profitable trades), %", "%{y:.1f}%"),
            (c2, "trades", "Trades taken", "%{y:,}"),
            (c3, "total_net", "Total net return, %", "%{y:,.0f}%")):
        fig = go.Figure(go.Bar(x=bt.strategy, y=bt[field], marker=dict(color=SERIES[:2]),
                               text=bt[field], texttemplate=fmt.replace("y", "text"), textposition="outside",
                               hovertemplate="%{x}: " + fmt + "<extra></extra>"))
        fig.update_layout(title=title, barcornerradius=4, bargap=0.45)
        fig.update_yaxes(rangemode="tozero")
        col.plotly_chart(style(fig, 340, legend=False), width="stretch")
    st.markdown(
        "- **Test set:** 206,117 rows (the final 20% of time), of which only **0.14%** are profitable.\n"
        "- The model has a **6× higher hit rate** and takes 80% fewer trades, so it loses far less "
        "in total. But its average trade still loses about the fee, so it doesn't make money.\n"
        "- **Takeaway:** at 1-second horizons fees dominate. A real edge needs lower (maker) fees or "
        "longer holds, which is the next experiment."
    )
    st.dataframe(
        bt.rename(columns={"strategy": "Strategy", "trades": "Trades", "mean_net": "Mean net return %",
                           "hit_rate": "Hit rate %", "total_net": "Total net return %"}).set_index("Strategy"),
        width="stretch")

# ---------------------------------------------------------------- simulator
with tab_sim:
    st.markdown(
        "A market order **walks the book**: a big buy eats through several ask levels at worse prices, "
        "and a fee is charged on both legs. Move the sliders to see how much the price must rise "
        "just to break even.")
    s1, s2, s3 = st.columns(3)
    notional = s1.select_slider("Order size", [1_000, 10_000, 50_000, 100_000, 250_000, 500_000], 100_000,
                                format_func=lambda v: f"${v:,}")
    fee = s2.slider("Fee per side, %", 0.0, 0.20, 0.10, 0.01, format="%.2f%%") / 100
    move_bps = s3.slider("Price move while holding, %", -0.30, 0.50, 0.10, 0.01, format="%.2f%%") / 100

    # Illustrative book shaped like the project's data: relative distance from mid, $ notional per level
    mid0, levels = 60_000.0, np.arange(15)
    dist = 1e-6 + 2e-5 * levels ** 1.5
    depth = 30_000 * (1 + 0.6 * levels)

    def walk(mid, side):
        prices = mid * (1 + dist) if side == "buy" else mid * (1 - dist)
        consumed = np.cumsum(depth) - depth
        take = np.clip(np.minimum(depth, notional - consumed), 0, None)
        return take.sum() / (take / prices).sum(), take

    buy, take_buy = walk(mid0, "buy")
    mid1 = mid0 * (1 + move_bps)
    sell, _ = walk(mid1, "sell")
    gross = (sell - buy) / buy
    net = gross - 2 * fee
    impact = gross - move_bps            # spread + slippage on both legs (negative)
    breakeven = move_bps - net           # price move needed for net = 0

    r = st.columns(4)
    r[0].metric("Average buy price", f"${buy:,.2f}", f"{(buy / mid0 - 1) * 100:+.3f}% vs mid", delta_color="off", delta_arrow="off")
    r[1].metric("Levels used", f"{int((take_buy > 0).sum())} of 15")
    r[2].metric("Net return", f"{net * 100:+.3f}%", "profit" if net > 0 else "loss",
                delta_color="green" if net > 0 else "red", delta_arrow="off")
    r[3].metric("Break-even price move", f"{breakeven * 100:.3f}%")

    c1, c2 = st.columns(2, gap="large")
    with c1:
        parts = pd.DataFrame({"part": ["Price move", "Slippage", "Fees", "Net return"],
                              "value": [move_bps, impact, -2 * fee, net]})
        fig = go.Figure(go.Waterfall(
            x=parts.part, y=parts.value * 100, measure=["relative", "relative", "relative", "total"],
            text=[f"{v * 100:+.3f}%" for v in parts.value], textposition="outside",
            increasing=dict(marker=dict(color=SERIES[0])), decreasing=dict(marker=dict(color=SERIES[1])),
            totals=dict(marker=dict(color="#c9ccd1")), connector=dict(line=dict(color="#3a3d44", width=1)),
            hovertemplate="%{x}: %{y:+.3f}%<extra></extra>"))
        fig.update_layout(title="Where the return goes, %")
        st.plotly_chart(style(fig, 400, legend=False), width="stretch")
    with c2:
        bid_p, ask_p = mid0 * (1 - dist), mid0 * (1 + dist)
        fig = go.Figure()
        fig.add_scatter(x=bid_p, y=np.cumsum(depth) / 1000, name="Bids (cumulative)", mode="lines",
                        line=dict(shape="hv", width=2, color=SERIES[0]),
                        hovertemplate="$%{x:,.0f}: $%{y:,.0f}k<extra>Bids</extra>")
        fig.add_scatter(x=ask_p, y=np.cumsum(depth) / 1000, name="Asks (cumulative)", mode="lines",
                        line=dict(shape="hv", width=2, color=SERIES[1]),
                        hovertemplate="$%{x:,.0f}: $%{y:,.0f}k<extra>Asks</extra>")
        fig.add_hline(y=notional / 1000, line=dict(color="#6b7079", dash="dash", width=1.5))
        fig.add_annotation(x=ask_p[-1], y=notional / 1000, text="your order", showarrow=False,
                           xanchor="right", yshift=10, font=dict(color=TEXT_2, size=12))
        fig.update_layout(title="Order-book depth, $ thousands")
        fig.update_xaxes(title="Price, $")
        st.plotly_chart(style(fig, 400), width="stretch")
    st.caption("Illustrative order book (15 levels, shaped like the project's BTC data), not live market data.")

# ---------------------------------------------------------------- method
with tab_method:
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("""
#### Pipeline
1. **Clean:** parse timestamps, sort, drop duplicates and the frozen start of the feed.
2. **Label:** simulate a market buy (walk the asks), then a market sell `horizon` rows later
   (walk the bids), charging a fee on both legs:
   `net_return = (sell − buy) / buy − 2 × fee`. Rows that can't fully fill or that span a data gap are dropped.
3. **Features:** spread, past returns, rolling volatility, order-book imbalance and depth
   (top 1 / 5 / 15 levels), and order flow. Every feature uses only current and past rows.
4. **Model:** `HistGradientBoostingClassifier` with class weights, trained on the first 60% of time,
   threshold tuned on the next 20%, reported once on the final 20%.
""")
    with c2:
        st.markdown("""
#### Design choices
- **Time-based split, not random**, with a gap between segments so overlapping labels can't leak.
- **Causal features**, enforced by a test that changes future rows and checks past features don't move.
- **Realistic fills:** bigger orders get worse average prices.
- **Synthetic sanity check:** on generated data with a planted signal, the model beats the baseline,
  which shows the pipeline works end to end.

#### Limitations & next steps
- Ignores latency, partial fills and queue position; one pair, one window, one fee level.
- Next: maker fees, longer horizons, ETH/ADA, regression on `net_return`, walk-forward validation.

*Data:* Kaggle, High-Frequency Crypto Limit Order Book Data. *Tools:* Python, pandas, scikit-learn, pytest.
""")
