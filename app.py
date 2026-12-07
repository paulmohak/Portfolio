"""Mohak Paul - data portfolio. Run with:  streamlit run app.py"""
import streamlit as st

from lib.style import CSS

st.set_page_config(page_title="Mohak Paul · Data Portfolio", page_icon="📊", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

pages = {
    "": [st.Page("views/home.py", title="Home", icon=":material/home:", default=True)],
    "Projects": [
        st.Page("views/india_emissions.py", title="India 2030 power mix", icon=":material/bolt:",
                url_path="india-power-mix"),
        st.Page("views/crypto_orderbook.py", title="Crypto order-book trades", icon=":material/candlestick_chart:",
                url_path="crypto-order-book"),
    ],
}
nav = st.navigation(pages)

with st.sidebar:
    st.markdown("**Mohak Paul**  \nData Analyst · B.Sc. (Hons) Computer Science, University of Delhi")
    st.markdown("[LinkedIn](https://www.linkedin.com/in/mohak-paul-9a3299293/) · "
                "[GitHub](https://github.com/paulmohak) · "
                "[Email](mailto:paulmohak.work@gmail.com)")

nav.run()
