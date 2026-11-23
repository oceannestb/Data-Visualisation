import plotly.express as px
import streamlit as st

from src import analyses
from src.population import question_count
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters
from src.ui.loading import load_working_population

st.set_page_config(page_title="Satisfaction", layout="wide")

df, filter_labels = common_filters(load_working_population(), "axis2")

st.title("Axis 2 — Job satisfaction")
st.caption("Owner: to be filled in")
sample_warning()
population_caption(df, question_count(df, "JobSat"), filter_labels)

dist = analyses.distribution(df, "JobSat")
fig = px.bar(dist.sort_values("JobSat"), x="JobSat", y="share", labels={"share": "% of respondents"})
st.plotly_chart(fig, width="stretch")

st.info("To do: factors that make work easier or harder (JobEase, JobDifficulty).")
