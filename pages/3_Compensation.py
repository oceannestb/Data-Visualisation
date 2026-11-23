import plotly.express as px
import streamlit as st

from src import analyses
from src.ui.display import population_caption, sample_warning, small_sample_alert
from src.ui.filters import common_filters
from src.ui.loading import load_working_population

st.set_page_config(page_title="Compensation", layout="wide")

df, filter_labels = common_filters(load_working_population(), "axis3")

st.title("Axis 3 — Compensation")
st.caption("Owner: to be filled in")
sample_warning()

valid = analyses.valid_compensation(df)
population_caption(df, len(valid), filter_labels)

if not small_sample_alert(len(valid)):
    fig = px.histogram(valid, x="ConvertedCompYearly", nbins=30, labels={"ConvertedCompYearly": "USD / year"})
    st.plotly_chart(fig, width="stretch")

st.info("To do: median by experience, role, company size and work setting.")
