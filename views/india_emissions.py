import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import india_model as m
from lib import ui
from lib.style import (GRID, REFERENCE, SERIES, SOURCE_COLORS, SOURCE_GROUP, SOURCE_ORDER,
                       TEXT_2, style)


@st.cache_data
def load():
    df = m.load_india()
    fleet, demand, imports = m.load_fleet(df)
    scen = pd.read_csv(m.DATA_DIR / "demand_2030_scenarios.csv")
    return df, fleet, demand, imports, scen


@st.cache_data
def solve(scenario, demand, peak, margin, overrides: tuple):
    _, fleet, _, imports, _ = load()
    s = m.Settings(scenario=scenario, demand_twh=demand, peak_gw=peak, reserve_margin=margin,
                   limit_overrides=dict(overrides))
    return m.run(fleet, imports, s)


df, fleet, demand_2025, imports_2025, scen = load()
emis_2025 = float((fleet.gen_twh * fleet.ef / 1000).sum())
gen_2025 = float(fleet.gen_twh.sum())
int_2025 = emis_2025 / gen_2025 * 1000
coal_share_2025 = float(fleet.gen_twh["Coal"] / gen_2025 * 100)

# ---------------------------------------------------------------- header
ui.page_header(
    "Project · Energy optimisation",
    "India's 2030 power mix: how low can emissions go?",
    "India needs about <b>2,820 TWh</b> of electricity in 2030, 35% more than in 2025. I built a "
    "linear-programming model that chooses what to build to meet that demand with the lowest emissions, "
    "using what India can realistically build in five years. <b>The answer: even if everything in the "
    "pipeline is delivered, power-sector emissions still rise about 10%</b>. Each kWh gets ~19% cleaner, "
    "but demand grows faster than clean capacity can be added.",
    actions=[("View model code", "https://github.com/paulmohak/portfolio/blob/main/lib/india_model.py"),
             ("Ember data", "https://ember-energy.org/data/yearly-electricity-data/")],
)

k = st.columns(4)
k[0].metric("2025 demand", f"{demand_2025:,.0f} TWh")
k[1].metric("2025 power emissions", f"{emis_2025:,.0f} Mt CO₂e")
k[2].metric("Emissions per kWh", f"{int_2025:,.0f} g")
k[3].metric("Coal share of generation", f"{coal_share_2025:.0f}%")
st.caption("Source: Ember yearly electricity data (India, 2025). Emissions are lifecycle CO₂e.")

tab_today, tab_demand, tab_mix, tab_curve, tab_method = st.tabs(
    ["India today", "2030 demand", "Least-emission mix (interactive)", "Cost vs emissions", "Method & sources"])

# ---------------------------------------------------------------- 1. today
with tab_today:
    src = df[(df["Is aggregated source"] == False) & (df.Year >= 2000)].copy()
    src = src[src["Electricity source"].map(SOURCE_GROUP).notna()]
    src["group"] = src["Electricity source"].map(SOURCE_GROUP)
    gen = src.pivot_table(index="Year", columns="group", values="Generation (TWh)", aggfunc="sum")

    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        fig = go.Figure()
        for g in [g for g in SOURCE_ORDER if g in gen.columns]:
            fig.add_scatter(x=gen.index, y=gen[g], name=g, stackgroup="gen", mode="lines",
                            line=dict(width=0.8, color="#1c1d21"), fillcolor=SOURCE_COLORS[g],
                            hovertemplate=f"{g}: %{{y:,.0f}} TWh<extra></extra>")
        fig.update_layout(title="Generation by source, TWh", hovermode="x unified")
        st.plotly_chart(style(fig, 400, legend="right"), width="stretch")
    with c2:
        tot = df[df["Electricity source"] == "Total generation"].set_index("Year")
        tot = tot[tot.index >= 2000]
        fig = go.Figure(go.Scatter(x=tot.index, y=tot["Emissions intensity (gCO2e/kWh)"], mode="lines",
                                   line=dict(width=2, color=SERIES[0]),
                                   hovertemplate="%{x}: %{y:,.0f} g/kWh<extra></extra>"))
        fig.update_layout(title="Emissions per kWh, gCO₂e", hovermode="x")
        fig.update_yaxes(rangemode="tozero")
        st.plotly_chart(style(fig, 400, legend=False), width="stretch")

    solar = gen["Solar"]
    st.markdown(
        f"- Coal still makes **{coal_share_2025:.0f}%** of India's electricity and about "
        f"**{fleet.loc['Coal', 'gen_twh'] * fleet.loc['Coal', 'ef'] / 1000 / emis_2025 * 100:.0f}%** of its power emissions.\n"
        f"- Solar grew from **{solar.loc[2015]:,.0f} TWh in 2015 to {solar.loc[2025]:,.0f} TWh in 2025**, "
        "which is why emissions per kWh have started to fall.\n"
        f"- Demand has roughly doubled since 2010, so total emissions still climbed."
    )

# ---------------------------------------------------------------- 2. demand
with tab_demand:
    d = df[df["Electricity source"] == "Demand"].set_index("Year")["Generation (TWh)"]
    d = d[d.index >= 2000]
    lo, mid, hi = scen.total.min(), 2820, scen.total.max()
    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        fig = go.Figure()
        fig.add_scatter(x=d.index, y=d.values, mode="lines", name="Actual", line=dict(width=2, color=SERIES[0]),
                        hovertemplate="%{x}: %{y:,.0f} TWh<extra></extra>")
        fig.add_scatter(x=[2025, 2030], y=[d.loc[2025], mid], mode="lines", name="Central forecast",
                        line=dict(width=2, color=SERIES[0], dash="dot"), hoverinfo="skip")
        fig.add_scatter(x=[2030], y=[mid], mode="markers", name="2030 range",
                        marker=dict(size=10, color=SERIES[0], line=dict(width=2, color="#1c1d21")),
                        error_y=dict(type="data", symmetric=False, array=[hi - mid], arrayminus=[mid - lo],
                                     color=SERIES[0], thickness=2, width=8),
                        hovertemplate=f"2030: {mid:,} TWh (range {lo:,}–{hi:,})<extra></extra>")
        fig.add_annotation(x=2030, y=mid, text=f"{mid:,} TWh", showarrow=False, xanchor="right",
                           xshift=-12, font=dict(color=TEXT_2))
        fig.update_layout(title="Electricity demand, TWh", showlegend=False)
        st.plotly_chart(style(fig, 400, legend=False), width="stretch")
    with c2:
        grid = scen.pivot(index="gdp_case", columns="dc_case", values="total")
        grid.index = [i.split(" (")[0] + " GDP" for i in grid.index]
        grid.columns = [c.split(" (")[0] for c in grid.columns]
        grid = grid.loc[["Low GDP", "Base GDP", "High GDP"], ["Low", "Base", "High"]]
        st.markdown("**2030 demand scenarios, TWh**  \nRows: GDP growth · Columns: data-centre demand")
        st.dataframe(grid, width="stretch")
        st.markdown(
            '<p class="note">Demand = GDP elasticity model (elasticity 0.85, 2000–2025; '
            "5-year backtest error 3.7%) with IMF growth paths, plus a data-centre layer "
            "(S&P Global base case).</p>", unsafe_allow_html=True)

# ---------------------------------------------------------------- 3. interactive mix
with tab_mix:
    st.markdown("Change the assumptions and the model re-solves instantly.")
    f1, f2, f3, f4 = st.columns([1.1, 1.7, 1, 1])
    scenario = f1.radio("Build-limit scenario", list(m.SCENARIO_LABELS), format_func=m.SCENARIO_LABELS.get,
                        horizontal=True, help="Pipeline: everything under construction or officially targeted "
                        "is delivered. Recent pace: India keeps its 2025–26 record build rates, no faster.")
    labels = {f"{r.total:,} TWh: {r.gdp_case.split(' (')[0]} GDP, {r.dc_case.split(' (')[0]} data centres": r.total
              for r in scen.itertuples()}
    demand_label = f2.selectbox("2030 demand", list(labels), index=list(labels.values()).index(2820))
    peak = f3.slider("2030 peak demand, GW", 320, 380, 345, 5)
    margin = f4.slider("Reserve margin", 0, 20, 10, 1, format="%d%%") / 100

    base = m.BUILD_LIMITS[scenario]
    with st.expander("Adjust build limits (new GW allowed by 2030)"):
        e = st.columns(5)
        overrides = {
            "Solar": e[0].slider("Solar", 100, 300, int(base["Solar"]), 5, key=f"sol{scenario}"),
            "Wind": e[1].slider("Wind", 10.0, 80.0, float(base["Wind"]), 0.5, key=f"win{scenario}"),
            "Battery": e[2].slider("Battery", 0.0, 80.0, float(base["Battery"]), 0.5, key=f"bat{scenario}"),
            "Nuclear": e[3].slider("Nuclear", 0.0, 15.0, float(base["Nuclear"]), 0.2, key=f"nuc{scenario}"),
            "Coal": e[4].slider("Coal", 0.0, 60.0, float(base["Coal"]), 0.1, key=f"coa{scenario}"),
        }
        st.caption("Defaults: " + " · ".join(
            f"{s}: {m.LIMIT_NOTES[s][0 if scenario == 'pipeline' else 1]}" for s in overrides))

    result = solve(scenario, labels[demand_label], peak, margin, tuple(sorted(overrides.items())))
    if result is None:
        st.error("No feasible mix with these settings. Raise the build limits or lower demand.")
        st.stop()
    frontier, mix, summ = result

    k = st.columns(4)
    k[0].metric("2030 emissions", f"{summ['emissions_mt']:,.0f} Mt",
                f"{(summ['emissions_mt'] / emis_2025 - 1) * 100:+.0f}% vs 2025", delta_color="inverse")
    k[1].metric("Emissions per kWh", f"{summ['intensity']:,.0f} g",
                f"{(summ['intensity'] / int_2025 - 1) * 100:+.0f}% vs 2025", delta_color="inverse")
    k[2].metric("Coal share of generation", f"{summ['coal_share']:.0f}%",
                f"{summ['coal_share'] - coal_share_2025:+.0f} pts vs 2025", delta_color="inverse")
    k[3].metric("Non-fossil capacity", f"{summ['non_fossil_gw']:,.0f} GW",
                f"{summ['non_fossil_gw'] - 500:+,.0f} GW vs target",
                help="India's official target: 500 GW of non-fossil capacity by 2030")

    if summ["firm_shortfall_gw"] > 0.5:
        st.warning(f"**Reliability gap:** the fleet is {summ['firm_shortfall_gw']:,.0f} GW short of reliable capacity "
                   f"at the evening peak (needs {summ['firm_need']:,.0f} GW). Summer evenings would be tight "
                   "unless storage or gas supply grows faster.", icon=":material/warning:")
    else:
        st.success(f"Enough reliable capacity for the evening peak ({summ['firm_need']:,.0f} GW incl. reserve).",
                   icon=":material/check_circle:")

    mix_g = mix.assign(group=mix.index.map(SOURCE_GROUP)).groupby("group").sum(numeric_only=True)
    fleet_g = fleet.assign(group=fleet.index.map(SOURCE_GROUP)).groupby("group").sum(numeric_only=True)
    groups = [g for g in SOURCE_ORDER if g in mix_g.index]

    c1, c2 = st.columns(2, gap="large")
    for col, title, now_col, then_col, unit in (
            (c1, "Installed capacity, GW", "cap_gw", "cap_2030_gw", "GW"),
            (c2, "Generation, TWh", "gen_twh", "gen_twh", "TWh")):
        fig = go.Figure()
        for g in groups:
            if then_col == "gen_twh" and mix_g.loc[g, "gen_twh"] < 0.5 and fleet_g[now_col].get(g, 0) < 0.5:
                continue
            fig.add_bar(x=["2025", "2030"], y=[fleet_g[now_col].get(g, 0.0), mix_g.loc[g, then_col]], name=g,
                        marker=dict(color=SOURCE_COLORS[g], line=dict(color="#1c1d21", width=1.5)),
                        hovertemplate=f"{g}: %{{y:,.0f}} {unit}<extra></extra>")
        fig.update_layout(title=title, barmode="stack", bargap=0.45)
        col.plotly_chart(style(fig, 400, legend="right"), width="stretch")

    table = mix[["cap_2025_gw", "new_gw", "new_gw_per_yr", "cap_2030_gw", "gen_twh", "share_pct", "cf_pct",
                 "emissions_mt"]].copy()
    table.columns = ["2025 GW", "New GW", "New GW / yr", "2030 GW", "2030 TWh", "Share %", "Running %",
                     "Emissions Mt"]
    with st.expander("Full results table"):
        st.dataframe(table.round(1), width="stretch")
        st.caption("Running % = capacity factor (share of the year a plant runs at full output). "
                   "Storage adds reliable evening capacity but no net energy in this yearly model.")

# ---------------------------------------------------------------- 4. cost curve
with tab_curve:
    st.markdown("Each point is a buildable 2030 portfolio. Moving left cuts emissions; moving up costs more. "
                "Uses the demand, peak and reserve settings from the interactive tab.")
    fig = go.Figure()
    ends = []
    for i, sc in enumerate(m.BUILD_LIMITS):
        r = solve(sc, labels[demand_label], peak, margin, tuple(sorted(overrides.items())) if sc == scenario else ())
        if r is None:
            continue
        f = r[0]
        fig.add_scatter(x=f.emissions_mt, y=f.cost_bn_usd, mode="lines+markers", name=m.SCENARIO_LABELS[sc],
                        line=dict(width=2, color=SERIES[i]),
                        marker=dict(size=8, color=SERIES[i], line=dict(width=2, color="#1c1d21")),
                        hovertemplate="%{x:,.0f} Mt · $%{y:,.1f} bn/yr<extra>" + m.SCENARIO_LABELS[sc] + "</extra>")
        ends.append((f.emissions_mt.iloc[-1], f.cost_bn_usd.iloc[-1], m.SCENARIO_LABELS[sc]))
    for x, y, name in ends:
        fig.add_annotation(x=x, y=y, text=f"Lowest: {x:,.0f} Mt", showarrow=False, yshift=16,
                           font=dict(color=TEXT_2, size=12))
    fig.add_vline(x=emis_2025, line=dict(color=REFERENCE, dash="dash", width=1.5))
    fig.add_annotation(x=emis_2025, y=1, yref="paper", text="2025 level", showarrow=False, xanchor="left",
                       xshift=6, font=dict(color=TEXT_2, size=12))
    fig.update_layout(title="2030 yearly system cost vs emissions")
    fig.update_xaxes(title="2030 emissions, Mt CO₂e", gridcolor=GRID)
    fig.update_yaxes(title="Yearly system cost, $bn")
    st.plotly_chart(style(fig, 420), width="stretch")
    st.info("Costs are placeholder values, so read the curve's **shape**, not its dollar figures. "
            "The first cuts (mostly extra solar) are almost free; the last ones get steeply more "
            "expensive. The lowest-emission point does not depend on costs.", icon=":material/info:")

# ---------------------------------------------------------------- 5. method
with tab_method:
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("""
#### The model
A **linear program** (SciPy's HiGHS solver) that decides, for 2030:
- **new capacity** to build for each source (GW), and
- **how much each source generates** (TWh).

**Constraints**
- Generation meets 2030 demand (minus net imports).
- No source runs above its realistic capacity factor; solar, wind and hydro use their 2023–25 average.
- New builds stay within sourced **build limits**: two scenarios, *pipeline delivered* and *recent pace*.
- **Firm capacity** covers the evening peak plus a reserve margin. Solar counts zero, since India's
  binding peak is after sunset; captive industrial plants don't count either.
- An **emissions cap** is swept from the least-cost level down to the minimum possible.

**Objective:** least yearly cost (annualised build cost + upkeep + running cost).
""")
    with c2:
        st.markdown("""
#### Data & sources
- **Ember** yearly electricity data: India's 2025 fleet, generation, capacity, emissions factors.
- **CEA**: installed capacity, projects under construction, storage targets, peak demand projection.
- **MNRE / record build rates**: solar ~37.9 GW and wind 6.3 GW added in CY2025.
- **IMF WEO** growth paths and **S&P Global / Wood Mackenzie** data-centre cases for demand.
- **IEA** cross-check: the IEA expects solar to meet ~50% and coal ~25% of demand growth to 2030;
  this model's two scenarios bracket that.

#### Limitations
- One yearly energy balance: the firm-capacity rule stands in for hourly operation, and storage adds
  reliable capacity but does not shift solar into the evening.
- Costs are placeholders (they shape the cost curve, not the least-emission mix).
- Emissions factors are standard lifecycle values, not measured Indian plant data.
""")
