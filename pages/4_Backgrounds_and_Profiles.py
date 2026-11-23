import plotly.express as px
import streamlit as st

from src import analyses
from src.population import question_count
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters
from src.ui.loading import load_working_population

st.set_page_config(page_title="Backgrounds and profiles", layout="wide")

df, filter_labels = common_filters(load_working_population(), "axis4")

st.title("Axis 4 — Backgrounds and profiles")
st.caption("Owner: to be filled in")
sample_warning()
population_caption(df, question_count(df, "Role"), filter_labels)

dist = analyses.distribution(df, "Role").head(10)
fig = px.bar(dist, x="share", y="Role", orientation="h")
st.plotly_chart(fig, width="stretch")

st.info("To do: education, years of experience, individual contributor or manager.")
