import plotly.express as px
import streamlit as st

from src import analyses
from src.constants import COMPANY_SIZE_ORDER
from src.population import question_count
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters
from src.ui.loading import load_working_population

st.set_page_config(page_title="Work settings", layout="wide")

df, filter_labels = common_filters(load_working_population(), "axis1")

st.title("Axis 1 — Work settings")
st.caption("Owner: to be filled in")
sample_warning()
population_caption(df, question_count(df, "WorkSetting"), filter_labels)

dist = analyses.work_setting_distribution(df)
fig = px.bar(dist, x="share", y="WorkSetting", orientation="h")
st.plotly_chart(fig, width="stretch")

st.info("To do: cross with age, company size and industry.")
