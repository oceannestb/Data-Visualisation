import streamlit as st

from src.ui.charts import show_comparison
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame

st.set_page_config(page_title="Axis 4 — Barriers", layout="wide")

comparison = comparison_selector("4")
base_df = load_comparison_frame(comparison)
df, filter_labels = common_filters(base_df, "axis4")

st.title("Axis 4 — Barriers")
sample_warning()
population_caption(df, filters=filter_labels)

show_comparison(df, "AIAvoid", "Why do you avoid AI at work?", filter_labels=filter_labels, exclude_values=["Other, please specify:"])
