import plotly.express as px
import streamlit as st

from src import analyses
from src.constants import GROUP_COLUMN, MIN_SAMPLE_SIZE
from src.ui.charts import group_order
from src.ui.display import population_caption, sample_warning
from src.ui.filters import comparison_selector
from src.ui.loading import load_comparison_frame

st.set_page_config(page_title="AI adoption: France vs the world", layout="wide")

comparison = comparison_selector("home")
df = load_comparison_frame(comparison)

st.title("French developers and AI coding assistants")
st.markdown(
    "**Message for the head of engineering:** French developers are more reluctant "
    "about AI than their peers abroad. Before rolling out coding assistants, "
    "address the reasons they declare, starting with training and approved tools."
)
sample_warning()
population_caption(df)

indicators = analyses.headline_indicators(df)
shown = indicators[indicators["reliable"]]
fig = px.bar(
    shown,
    x="share",
    y="indicator",
    color=GROUP_COLUMN,
    orientation="h",
    barmode="group",
    category_orders={GROUP_COLUMN: group_order(df)},
    labels={"share": "% of respondents to each question", "indicator": "", GROUP_COLUMN: ""},
)
fig.update_yaxes(autorange="reversed", automargin=True)
st.plotly_chart(fig, width="stretch")
answers = indicators.groupby("indicator")["answers"].min()
st.caption(
    "Population: working developers (employees and independents), 2026. "
    f"Smallest group base per indicator: {int(answers.min())}–{int(answers.max())} responses "
    f"(groups under {MIN_SAMPLE_SIZE} hidden)."
)
population_caption(df)

st.markdown(
    "Explore the five axes in the sidebar: organization, training, delegation, "
    "barriers, attitude and trust."
)
