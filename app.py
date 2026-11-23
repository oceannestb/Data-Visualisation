import plotly.express as px
import streamlit as st

from src import analyses
from src.constants import AGE_GROUP_ORDER
from src.population import question_count
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters
from src.ui.loading import load_working_population

st.set_page_config(page_title="Developers in France — Numeum", layout="wide")

base_df = load_working_population()
df, filter_labels = common_filters(base_df, "home")

st.title("Attracting and retaining developers in France")
st.markdown(
    "**Message for Numeum:** based on the Stack Overflow Developer Survey 2026, "
    "this dashboard looks at what matters to working developers in France: "
    "work setting, satisfaction, compensation and career paths."
)
sample_warning()
population_caption(df, filters=filter_labels)

if len(df) == 0:
    st.warning("No respondents with these filters.")
    st.stop()

col1, col2, col3 = st.columns(3)

flex_share = analyses.remote_or_hybrid_share(df)
col1.metric(
    "Share not fully in person",
    f"{flex_share:.0f}%" if flex_share is not None else "n/a",
)
col1.caption(f"{question_count(df, 'WorkSetting')} responses · 2026")

satisfaction = analyses.mean_satisfaction(df)
col2.metric(
    "Average satisfaction (out of 10)",
    f"{satisfaction:.1f}" if satisfaction is not None else "n/a",
)
col2.caption(f"{question_count(df, 'JobSat')} responses · 2026")

median = analyses.median_compensation(df)
col3.metric(
    "Median annual compensation (USD)",
    f"{median:,.0f}" if median is not None else "n/a",
)
col3.caption(f"{len(analyses.valid_compensation(df))} valid responses · 2026")

left, right = st.columns(2)

with left:
    st.subheader("Work setting")
    dist = analyses.work_setting_distribution(df)
    fig = px.bar(dist, x="share", y="WorkSetting", orientation="h", labels={"share": "% of respondents", "WorkSetting": ""})
    st.plotly_chart(fig, width="stretch")
    population_caption(df, question_count(df, "WorkSetting"), filter_labels)

with right:
    st.subheader("Median compensation by age group")
    groups = analyses.median_by_group(df, "Age", "ConvertedCompYearly", AGE_GROUP_ORDER)
    groups = groups[groups["reliable"]]
    fig = px.bar(groups, x="Age", y="median", labels={"median": "USD / year", "Age": ""})
    st.plotly_chart(fig, width="stretch")
    population_caption(df, int(groups["count"].sum()), filter_labels)
    st.caption("Age groups with fewer than 30 responses are hidden.")
