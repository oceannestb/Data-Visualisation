import streamlit as st

from src import analyses
from src.constants import GROUP_COLUMN
from src.ui.charts import show_comparison
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame

st.set_page_config(page_title="Axis 3 — Delegation", layout="wide")

comparison = comparison_selector("3")
base_df = load_comparison_frame(comparison)
df, filter_labels = common_filters(base_df, "axis3")

st.title("Axis 3 — Delegation")
sample_warning()
population_caption(df, filters=filter_labels)

shares = analyses.multi_choice_shares(df, "AIWorkCurrentlyUse")
shares = shares[shares["reliable"]].groupby(GROUP_COLUMN).head(8)
if shares.empty:
    st.warning("Not enough responses.")
else:
    import plotly.express as px

    fig = px.bar(shares, x="share", y="option", color=GROUP_COLUMN, orientation="h", barmode="group", labels={"share": "% of group responses", "option": "", GROUP_COLUMN: ""})
    fig.update_yaxes(autorange="reversed", automargin=True)
    st.subheader("Which tasks do you currently do with AI?")
    st.plotly_chart(fig, width="stretch")
    population_caption(df, int(df["AIWorkCurrentlyUse"].notna().sum()), filter_labels)
