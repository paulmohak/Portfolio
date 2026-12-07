import streamlit as st

from lib import ui

st.markdown(
    f"""
<div class="hero">
  <div class="hero-text">
    <span class="status"><span class="dot"></span>Open to Data Analyst roles</span>
    <div class="eyebrow" style="margin-top:18px">Data portfolio</div>
    <h1 class="page-title">{ui.NAME}</h1>
    <p class="lede">I turn messy data into decisions: from cleaning and modelling in Python and SQL to
    dashboards people can explore. Computer Science graduate (University of Delhi, 2026) working across
    data, energy and finance.</p>
    <div class="actions">
      <a class="btn primary" href="{ui.LINKEDIN}" target="_blank" rel="noopener">LinkedIn<span class="arr">↗</span></a>
      <a class="btn" href="{ui.GITHUB}" target="_blank" rel="noopener">GitHub<span class="arr">↗</span></a>
      <a class="btn" href="{ui.EMAIL}">Email me<span class="arr">↗</span></a>
    </div>
  </div>
  <a class="hero-photo" href="{ui.LINKEDIN}" target="_blank" rel="noopener">{ui.avatar(168)}</a>
</div>
""",
    unsafe_allow_html=True,
)

ui.section("Projects", "Click a project to open its dashboard.")
left, right = st.columns(2, gap="large")
with left:
    ui.project_card(
        "india", "views/india_emissions.py", "Energy · Optimisation",
        "India's 2030 power mix: how low can emissions go?",
        "A linear-programming model that picks what India should build by 2030 to meet ~2,820 TWh "
        "of demand with the lowest emissions, using real build limits.",
        ["Optimisation (LP)", "Forecasting", "Python · SciPy", "Ember data"],
        [("2030 emissions, best case", "1,527 Mt", "bad:↑ 10% vs 2025"),
         ("Emissions per kWh", "542 g", "good:↓ 19% vs 2025")],
        "Open the interactive dashboard")
with right:
    ui.project_card(
        "crypto", "views/crypto_orderbook.py", "Finance · Machine learning",
        "Can an order book predict a profitable crypto trade?",
        "Gradient boosting on 1M+ BTC limit-order-book snapshots, with leakage-free features, "
        "time-based validation and an honest after-fees backtest.",
        ["Machine learning", "Time series", "scikit-learn", "Backtesting"],
        [("Test ROC AUC", "0.877", "ranks trades well"),
         ("Profitable after fees", "0.035%", "of all round trips")],
        "Open the project")

ui.section("Skills")
for col, (name, text) in zip(st.columns(3), [
        ("Analysis", "Python (pandas, NumPy, SciPy), SQL, Excel"),
        ("Modelling", "Linear programming, regression & forecasting, scikit-learn"),
        ("Reporting", "Power BI, Streamlit, Plotly, matplotlib")]):
    with col, st.container(border=True, key=f"card-skill-{name.lower()}"):
        st.markdown(f"**{name}**  \n<span class='note'>{text}</span>", unsafe_allow_html=True)
