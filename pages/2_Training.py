import streamlit as st

from src.analyses_axis2 import (
    multi_select_share,
    share_by_group,
    top_option_per_group,
)
from src.ui.charts import show_comparison
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame

GROUP = "Group"

st.set_page_config(page_title="Axis 2 — Training", layout="wide")

comparison = comparison_selector("2")
base_df = load_comparison_frame(comparison)
df, filter_labels = common_filters(base_df, "axis2")

top_n = st.sidebar.slider("Learning methods shown", 3, 10, 5, key="axis2_top_n")


def reading(shares, column):
    top = top_option_per_group(shares, column, GROUP)
    parts = [
        f"{row[GROUP]}: {row[column]} ({row['share']:.0f}%, n = {int(row['n'])})"
        for _, row in top.iterrows()
    ]
    return "Most common declared answer per group. " + " | ".join(parts)


def gap_sentence(chart, sizes):
    if "France" not in chart.columns or chart.shape[1] < 2:
        return None
    other = [c for c in chart.columns if c != "France"][0]
    gap = (chart["France"] - chart[other]).dropna()
    if gap.empty:
        return None
    parts = []
    if gap.max() > 0:
        more = gap.idxmax()
        parts.append(
            f"French developers cite “{more}” more often "
            f"({chart.loc[more, 'France']:.0f}% vs {chart.loc[more, other]:.0f}% "
            f"for {other})"
        )
    if gap.min() < 0:
        less = gap.idxmin()
        parts.append(
            f"“{less}” less often "
            f"({chart.loc[less, 'France']:.0f}% vs {chart.loc[less, other]:.0f}%)"
        )
    if not parts:
        return None
    return (
        "Declared learning methods: "
        + " and ".join(parts)
        + f". France n = {int(sizes['France'])}, {other} n = {int(sizes[other])}."
    )


st.title("AXIS 2 - French developers learn AI mostly from colleagues, less from the tools themselves")
sample_warning()
population_caption(df, filters=filter_labels)

st.header("1. Time spent learning AI tooling")
show_comparison(
    df,
    "LearnAI",
    "Did you spend time learning AI tooling last year?",
    filter_labels=filter_labels,
)
st.caption(reading(share_by_group(df, "LearnAI", GROUP), "LearnAI"))

st.header("2. French developers rely more on colleagues and less on AI tools")
learn_how = multi_select_share(df, "LearnAIHow", GROUP)
if learn_how.empty:
    st.info("Not enough responses (fewer than 30) to show this view.")
else:
    ranked = (
        learn_how.groupby("LearnAIHow")["share"].mean().nlargest(top_n).index
    )
    chart = learn_how[learn_how["LearnAIHow"].isin(ranked)].pivot(
        index="LearnAIHow", columns=GROUP, values="share"
    )
    st.bar_chart(chart, stack=False, horizontal=True)
    population_caption(df, filters=filter_labels)
    sizes = learn_how.groupby(GROUP)["n"].first()
    sentence = gap_sentence(chart, sizes)
    if sentence:
        st.write(sentence)
        st.write(
            "For the client: these are declared answers, not causes. They suggest "
            "building training around peer learning and approved tools."
        )
    st.caption(reading(learn_how, "LearnAIHow"))
    st.caption(
        "Shares are computed on respondents, who can select several methods, "
        "so they add up to more than 100%."
    )