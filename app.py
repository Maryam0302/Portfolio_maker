"""app.py - main file. Run it with: streamlit run app.py"""

import streamlit as st

from sections import show_home, show_builder, show_preview, show_download

st.set_page_config(page_title="Portfolio Maker", page_icon="💻")

# Dictionary: page name -> function that shows that page
PAGES = {
    "Home": show_home,
    "Build": show_builder,
    "Preview": show_preview,
    "Download": show_download,
}


def main():
    st.sidebar.title("Portfolio Maker")
    choice = st.sidebar.radio("Go to", list(PAGES.keys()))
    PAGES[choice]()


main()