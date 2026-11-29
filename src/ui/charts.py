import plotly.express as px
import streamlit as st

from src import analyses
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE
from src.ui.display import population_caption


def group_order(df):
    others = [g for g in df[GROUP_COLUMN].unique() if g != GROUP_FRANCE]
    return [GROUP_FRANCE] + others


def show_comparison(df, column, title, value_order=None, exclude_values=None, filter_labels=None):
    st.subheader(title)
    result = analyses.share_by_group(df, column, value_order=value_order, exclude_values=exclude_values)
    shown = result[result["reliable"]]
    hidden = result.loc[~result["reliable"], GROUP_COLUMN].unique().tolist()
    if shown.empty:
        st.warning(f"Not enough responses to show this chart (threshold: {MIN_SAMPLE_SIZE} per group).")
        return
    order = value_order or shown.groupby(column, observed=True)["share"].max().sort_values(ascending=False).index.tolist()
    fig = px.bar(
        shown,
        x="share",
        y=column,
        color=GROUP_COLUMN,
        orientation="h",
        barmode="group",
        category_orders={column: [str(o) for o in order], GROUP_COLUMN: group_order(df)},
        labels={"share": "% of group responses", column: "", GROUP_COLUMN: ""},
    )
    fig.update_yaxes(autorange="reversed", automargin=True)
    st.plotly_chart(fig, width="stretch")
    responses = int(shown.drop_duplicates(GROUP_COLUMN)["group_size"].sum())
    population_caption(df, responses, filter_labels)
    if hidden:
        st.caption(f"Hidden (fewer than {MIN_SAMPLE_SIZE} responses): {', '.join(hidden)}.")
