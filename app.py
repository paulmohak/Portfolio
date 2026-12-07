"""Mohak Paul - data portfolio. Run with:  streamlit run app.py"""
import streamlit as st

from lib import ui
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
    st.markdown(
        f'<div class="side-profile">{ui.avatar(44, ring=False)}<span><b>{ui.NAME}</b>'
        "<small>Data Analyst · B.Sc. (Hons) Computer Science, University of Delhi</small></span></div>"
        f'<div class="side-links"><a href="{ui.LINKEDIN}" target="_blank">LinkedIn</a>'
        f'<a href="{ui.GITHUB}" target="_blank">GitHub</a><a href="{ui.EMAIL}">Email</a></div>',
        unsafe_allow_html=True)

nav.run()
