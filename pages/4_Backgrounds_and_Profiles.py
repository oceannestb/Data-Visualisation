import plotly.express as px
import streamlit as st

from src import analyses_axis4 as axis4
from src.constants import MIN_SAMPLE_SIZE
from src.population import question_count
from src.ui.display import population_caption, sample_warning, small_sample_alert
from src.ui.filters import common_filters
from src.ui.loading import load_working_population

st.set_page_config(page_title="Backgrounds and profiles", layout="wide")

df, filter_labels = common_filters(load_working_population(), "axis4")

roles = st.sidebar.multiselect("Role", axis4.role_options(df), key="axis4_role")
df = axis4.filter_roles(df, roles)
if roles:
    filter_labels = filter_labels + ["role: " + ", ".join(roles)]

st.title("Axis 4 — Backgrounds and profiles")
st.caption("Owner: Martin · Who are the working developers who answered the survey in France?")
sample_warning()
population_caption(df, filters=filter_labels)

if small_sample_alert(len(df)):
    st.stop()

# Key figures
summary = axis4.experience_summary(df)
col1, col2, col3 = st.columns(3)
col1.metric("Respondents", len(df))
col2.metric(
    "Median professional experience",
    f"{summary['work_median']:.0f} years" if summary["work_median"] is not None else "n/a",
)
col2.caption(f"WorkExp · {summary['work_count']} responses · 2026")
col3.metric(
    "Median years of coding (incl. studies)",
    f"{summary['code_median']:.0f} years" if summary["code_median"] is not None else "n/a",
)
col3.caption(f"YearsCode · {summary['code_count']} responses · 2026")

# 1. Age and 2. Education
left, right = st.columns(2)
with left:
    st.subheader("Age")
    ages = axis4.age_distribution(df)
    fig = px.bar(ages, x="Age", y="share", text_auto=".0f",
                 labels={"share": "% of respondents", "Age": ""})
    st.plotly_chart(fig, width="stretch")
    population_caption(df, question_count(df, "Age"), filter_labels)

with right:
    st.subheader("Highest degree")
    education = axis4.education_distribution(df)
    fig = px.bar(education, x="share", y="Education", orientation="h", text_auto=".0f",
                 labels={"share": "% of respondents", "Education": ""})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, width="stretch")
    population_caption(df, question_count(df, "Education"), filter_labels)
    st.caption("A highly educated population: do not generalise to all developers in France.")

# 3. Experience and 4. Roles
left, right = st.columns(2)
with left:
    st.subheader("Professional experience")
    experience = axis4.experience_distribution(df)
    fig = px.bar(experience, x="Experience", y="share", text_auto=".0f",
                 labels={"share": "% of respondents", "Experience": "Years of professional experience"})
    st.plotly_chart(fig, width="stretch")
    population_caption(df, int(experience["count"].sum()), filter_labels)

with right:
    st.subheader(f"Top {axis4.TOP_ROLES} roles")
    role_dist = axis4.role_distribution(df)
    fig = px.bar(role_dist, x="share", y="Role", orientation="h", text_auto=".0f",
                 labels={"share": "% of respondents", "Role": ""})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, width="stretch")
    population_caption(df, question_count(df, "Role"), filter_labels)

# 5. Contributor or manager by experience
st.subheader("Individual contributor or manager, by experience")
status = axis4.status_by_experience(df)
reliable = status[status["group_size"] >= MIN_SAMPLE_SIZE]
fig = px.bar(reliable, x="Experience", y="share", color="Status", text_auto=".0f",
             hover_data=["count", "group_size"],
             labels={"share": "% of the bracket", "Experience": "Years of professional experience"})
st.plotly_chart(fig, width="stretch")
population_caption(df, int(status["count"].sum()), filter_labels)
st.caption(f"\"People manager\" is merged with \"Both\" (too few answers). Brackets under {MIN_SAMPLE_SIZE} responses are hidden.")

# 6. Education by age
st.subheader("Highest degree by age group")
edu_age = axis4.education_by_age(df)
reliable = edu_age[edu_age["group_size"] >= MIN_SAMPLE_SIZE]
fig = px.bar(reliable, x="Age group", y="share", color="Education", text_auto=".0f",
             hover_data=["count", "group_size"],
             labels={"share": "% of the age group", "Age group": ""})
st.plotly_chart(fig, width="stretch")
population_caption(df, int(edu_age["count"].sum()), filter_labels)
st.caption(f"Age groups under {MIN_SAMPLE_SIZE} responses are hidden.")
