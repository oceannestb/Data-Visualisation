import plotly.express as px
import streamlit as st

from src import analyses_axis1 as axis1
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE
from src.ui.charts import group_order, show_comparison
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame

st.set_page_config(page_title="Axis 1 — Organization", layout="wide")

comparison = comparison_selector("1")
base_df = load_comparison_frame(comparison)
df, filter_labels = common_filters(base_df, "axis1")

st.title("Axis 1 — Organization")
st.markdown(
    "How do companies organize AI tools: approved tools, free choice by team, or still testing? "
    "This tells the client which rollout model French developers already know."
)
sample_warning()
population_caption(df, filters=filter_labels)

if len(df) == 0:
    st.warning("No respondents with these filters.")
    st.stop()

headline = axis1.approved_share(df)
if GROUP_FRANCE in headline.index:
    columns = st.columns(len(headline))
    for column, group in zip(columns, group_order(df)):
        if group in headline.index:
            column.metric(
                f"{group}: approved tools",
                f"{headline.loc[group, 'share']:.0f}%",
                help=f"n={int(headline.loc[group, 'answers'])} responses",
            )

view = st.radio(
    "View",
    ["Approach (detail)", "Approach (grouped)", "Approved tools by company size", "Attitude by approach"],
    horizontal=True,
    key="axis1_view",
)


def grouped_bars(result, x, y_label, order):
    shown = result[result["reliable"]]
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per cell).")
        return
    fig = px.bar(
        shown,
        x=x,
        y="share",
        color=GROUP_COLUMN,
        barmode="group",
        text=shown["answers"].map(lambda n: f"n={n}"),
        category_orders={x: order, GROUP_COLUMN: group_order(df)},
        labels={"share": y_label, x: "", GROUP_COLUMN: ""},
    )
    st.plotly_chart(fig, width="stretch")
    population_caption(df, int(shown["answers"].sum()), filter_labels)
    hidden = result[~result["reliable"]]
    if len(hidden):
        st.caption(f"Hidden cells (fewer than {MIN_SAMPLE_SIZE} responses): {len(hidden)}.")


if view == "Approach (detail)":
    show_comparison(
        axis1.with_approach(df),
        "Approach",
        "How does your organization approach AI tools?",
        value_order=axis1.APPROACH_ORDER,
        filter_labels=filter_labels,
    )
    st.markdown(
        "**Reading:** French companies more often standardize on a single tool or are still testing, "
        "and less often offer a few approved tools."
    )
elif view == "Approach (grouped)":
    show_comparison(
        axis1.with_approach(df),
        "Mode",
        "Approach to AI tools, grouped",
        value_order=axis1.MODE_ORDER,
        filter_labels=filter_labels,
    )
    st.markdown(
        "**Reading:** about half of French developers already work with approved tools; "
        "the rest are split between free choice, testing and no real use."
    )
elif view == "Approved tools by company size":
    st.subheader("Share of developers whose company uses approved AI tools, by company size")
    grouped_bars(axis1.approved_share_by_size(df), "size", "% with approved tools", axis1.SIZE_ORDER)
    st.markdown(
        "**Reading:** the gap with other countries is in medium and large companies, "
        "the size of the client's scale-up; small companies are at the same level."
    )
else:
    st.subheader("Share with a favorable attitude toward AI, by how the organization approaches AI")
    grouped_bars(axis1.favorable_share_by_mode(df), "Mode", "% favorable", axis1.MODE_ORDER)
    st.markdown(
        "**Reading:** this is an association, not a cause. In France, developers free to choose their tools "
        "are more often favorable than those with approved tools: approving tools is not enough, "
        "leaving some choice may help adoption."
    )
