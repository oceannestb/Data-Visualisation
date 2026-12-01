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


def pct(value):
    return f"{value:.0f}%"


def versus(values):
    return f"{pct(values['france'])} in France vs {pct(values['other'])}"


def direction(values):
    if values["gap"] >= 1:
        return "more often"
    if values["gap"] <= -1:
        return "less often"
    return "as often"


def client_takeaway(text):
    st.markdown(f"**What it tells the client:** {text}")


def not_enough():
    client_takeaway(
        f"Not enough responses in both groups to conclude with these filters (threshold: {MIN_SAMPLE_SIZE})."
    )


if view == "Approach (detail)":
    show_comparison(
        axis1.with_approach(df),
        "Approach",
        "How does your organization approach AI tools?",
        value_order=axis1.APPROACH_ORDER,
        filter_labels=filter_labels,
    )
    shares = axis1.mode_shares(df, "Approach")
    one = axis1.compare(shares, "Approach", "One approved tool", comparison)
    testing = axis1.compare(shares, "Approach", "Still testing tools", comparison)
    few = axis1.compare(shares, "Approach", "A few approved tools", comparison)
    if one and testing and few:
        client_takeaway(
            f"French companies {direction(one)} standardize on a single approved tool ({versus(one)}), "
            f"{direction(testing)} are still testing tools ({versus(testing)}), "
            f"and {direction(few)} offer a few approved tools ({versus(few)})."
        )
    else:
        not_enough()
elif view == "Approach (grouped)":
    show_comparison(
        axis1.with_approach(df),
        "Mode",
        "Approach to AI tools, grouped",
        value_order=axis1.MODE_ORDER,
        filter_labels=filter_labels,
    )
    shares = axis1.mode_shares(df, "Mode")
    approved = axis1.compare(shares, "Mode", "Approved tools", comparison)
    others = {mode: axis1.compare(shares, "Mode", mode, comparison) for mode in axis1.MODE_ORDER[1:]}
    if approved:
        rest = ", ".join(f"{mode.lower()} {pct(v['france'])}" for mode, v in others.items() if v)
        client_takeaway(
            f"{pct(approved['france'])} of French developers already work with approved tools, "
            f"against {pct(approved['other'])} in {comparison[0].lower() + comparison[1:]} (n={approved['n_france']} in France). "
            f"The rest of France is split between {rest}."
        )
    else:
        not_enough()
elif view == "Approved tools by company size":
    st.subheader("Share of developers whose company uses approved AI tools, by company size")
    result = axis1.approved_share_by_size(df)
    grouped_bars(result, "size", "% with approved tools", axis1.SIZE_ORDER)
    biggest, gaps = axis1.largest_gap(result, "size", axis1.SIZE_ORDER, comparison)
    if biggest:
        values = gaps[biggest]
        others = "; ".join(
            f"{size.split(' (')[0].lower()}: {versus(v)}" for size, v in gaps.items() if size != biggest
        )
        text = (
            f"the gap is mostly in {biggest.split(' (')[0].lower()} companies "
            f"({versus(values)}, n={values['n_france']} in France). Elsewhere: {others}."
        )
        medium = gaps.get(axis1.CLIENT_SIZE)
        if medium:
            text += (
                f" The client's scale-up (about 200 developers) is a medium company, where the gap is "
                f"{medium['gap']:+.0f} pts."
            )
        client_takeaway(text[0].upper() + text[1:])
    else:
        not_enough()
else:
    st.subheader("Share with a favorable attitude toward AI, by how the organization approaches AI")
    result = axis1.favorable_share_by_mode(df)
    grouped_bars(result, "Mode", "% favorable", axis1.MODE_ORDER)
    free = axis1.compare(result, "Mode", "Free choice by team", comparison)
    approved = axis1.compare(result, "Mode", "Approved tools", comparison)
    if free and approved:
        text = (
            f"we observe that in France, {pct(free['france'])} of developers whose teams choose their own tools "
            f"are favorable to AI (n={free['n_france']}), against {pct(approved['france'])} of those with "
            f"approved tools (n={approved['n_france']})."
        )
        if free["n_france"] < axis1.SMALL_SAMPLE:
            text += f" But the sample is small ({free['n_france']} responses): this is a lead to check, not a conclusion."
        text += " It is an association, not a cause: favorable developers may also push their team toward free choice."
        client_takeaway(text[0].upper() + text[1:])
    else:
        not_enough()
