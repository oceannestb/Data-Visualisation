import plotly.express as px
import streamlit as st

from src import analyses
from src.population import question_count
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters
from src.ui.loading import load_working_population

st.set_page_config(page_title="AI at work", layout="wide")

df, filter_labels = common_filters(load_working_population(), "axis5")

st.title("Axis 5 — AI at work")
st.caption("Owner: to be filled in")
sample_warning()
population_caption(df, question_count(df, "AISelect"), filter_labels)

dist = analyses.distribution(df, "AISelect")
fig = px.bar(dist, x="share", y="AISelect", orientation="h")
st.plotly_chart(fig, width="stretch")

st.info("To do: sentiment, trust and AI usage by job and experience.")
