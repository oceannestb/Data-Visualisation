import streamlit as st

from src.data import download_if_missing, read_results
from src.population import working_population


@st.cache_data(show_spinner="Loading 2026 data…")
def load_results():
    download_if_missing()
    return read_results()


@st.cache_data(show_spinner=False)
def load_working_population():
    return working_population(load_results())
