import streamlit as st

st.markdown('<span class="status"><span class="dot"></span>Open to Data Analyst roles</span>',
            unsafe_allow_html=True)
st.markdown('<div class="eyebrow">Data portfolio</div>', unsafe_allow_html=True)
st.title("Mohak Paul")
st.markdown(
    '<p class="lede">I turn messy data into decisions: from cleaning and modelling in Python and SQL '
    "to dashboards people can explore. Computer Science graduate (University of Delhi, 2026) "
    "working across data, energy and finance.</p>",
    unsafe_allow_html=True,
)

c1, c2, c3, _ = st.columns([1, 1, 1, 3])
c1.link_button("LinkedIn", "https://www.linkedin.com/in/mohak-paul-9a3299293/", width="stretch")
c2.link_button("GitHub", "https://github.com/paulmohak", width="stretch")
c3.link_button("Email me", "mailto:paulmohak.work@gmail.com", width="stretch")

st.write("")
st.subheader("Projects")

left, right = st.columns(2, gap="large")

with left, st.container(border=True, key="card-india"):
    st.markdown("#### India's 2030 power mix: how low can emissions go?")
    st.markdown(
        '<span class="tag">Optimisation (LP)</span><span class="tag">Forecasting</span>'
        '<span class="tag">Python · SciPy</span><span class="tag">Ember data</span>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "A linear-programming model that picks what India should build by 2030 to meet "
        "~2,820 TWh of demand with the lowest emissions, using real build limits."
    )
    m1, m2 = st.columns(2)
    m1.metric("2030 emissions, best case", "1,527 Mt", "+10% vs 2025", delta_color="inverse")
    m2.metric("Emissions per kWh", "542 g", "-19% vs 2025", delta_color="inverse")
    st.page_link("views/india_emissions.py", label="Open the interactive dashboard", icon=":material/arrow_forward:")

with right, st.container(border=True, key="card-crypto"):
    st.markdown("#### Can an order book predict a profitable crypto trade?")
    st.markdown(
        '<span class="tag">Machine learning</span><span class="tag">Time series</span>'
        '<span class="tag">scikit-learn</span><span class="tag">Backtesting</span>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "Gradient boosting on 1M+ BTC limit-order-book snapshots, with leakage-free features, "
        "time-based validation and an honest after-fees backtest."
    )
    m1, m2 = st.columns(2)
    m1.metric("Test ROC AUC", "0.877")
    m2.metric("Profitable after fees", "0.035%")
    st.page_link("views/crypto_orderbook.py", label="Open the project", icon=":material/arrow_forward:")

st.write("")
st.subheader("Skills")
for col, (name, text) in zip(st.columns(3), [
        ("Analysis", "Python (pandas, NumPy, SciPy), SQL, Excel"),
        ("Modelling", "Linear programming, regression & forecasting, scikit-learn"),
        ("Reporting", "Power BI, Streamlit, Plotly, matplotlib")]):
    with col, st.container(border=True, key=f"card-skill-{name.lower()}"):
        st.markdown(f"**{name}**  \n<span class='note'>{text}</span>", unsafe_allow_html=True)
