import streamlit as st

from src.data import download_if_missing, read_results
from src.data_2025 import download_2025_if_missing, read_results_2025
from src.population import comparison_frame, working_population


@st.cache_data(show_spinner="Loading 2026 data…")
def load_results():
    download_if_missing()
    return read_results()


@st.cache_data(show_spinner=False)
def load_working_population():
    return working_population(load_results())


@st.cache_data(show_spinner=False)
def load_comparison_frame(comparison):
    return comparison_frame(load_results(), comparison)


@st.cache_data(show_spinner="Loading 2025 data (first time: about 140 MB to download)…")
def load_results_2025():
    download_2025_if_missing()
    return read_results_2025()


@st.cache_data(show_spinner=False)
def load_comparison_frame_2025(comparison):
    return comparison_frame(load_results_2025(), comparison)
