import plotly.express as px
import streamlit as st

from src import analyses_axis5 as axis5
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE
from src.ui.charts import group_order, show_comparison
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame

st.set_page_config(page_title="Axis 5 — Attitude and trust", layout="wide")

comparison = comparison_selector("5")
base_df = load_comparison_frame(comparison)
df, filter_labels = common_filters(base_df, "axis5")

st.title("Axis 5 — Attitude and trust")
st.markdown(
    "Is the French reluctance a matter of **trust in AI output**, or of **attitude** toward using AI? "
    "Compare how developers feel about AI tools and how much they trust what they get."
)
sample_warning()
population_caption(df, filters=filter_labels)

if len(df) == 0:
    st.warning("No respondents with these filters.")
    st.stop()

view = st.radio(
    "View",
    ["Attitude", "Trust", "Gap with comparison", "Attitude by segment", "Trust by attitude"],
    horizontal=True,
    key="axis5_view",
)


def comparison_sentence(label, result):
    france = axis5.group_value(result, GROUP_FRANCE)
    other = axis5.group_value(result, comparison)
    if france is None or other is None:
        return None
    return france, other


if view == "Attitude":
    show_comparison(
        df,
        "AISentiment",
        "Attitude toward using AI tools at work",
        value_order=axis5.SENTIMENT_ORDER,
        filter_labels=filter_labels,
    )
    favorable = comparison_sentence("favorable", axis5.favorable_by_group(df))
    unfavorable = comparison_sentence("unfavorable", axis5.unfavorable_by_group(df))
    if favorable and unfavorable:
        st.markdown(
            f"**What it tells the client:** {favorable[0]:.0f}% of French respondents are favorable to AI tools, "
            f"against {favorable[1]:.0f}% in the comparison group, and {unfavorable[0]:.0f}% are unfavorable "
            f"against {unfavorable[1]:.0f}%. Most French developers are not hostile, but fewer are enthusiastic."
        )

elif view == "Trust":
    trust_df = df.assign(AITrust=df["AITrust"].map(axis5.TRUST_LABELS))
    show_comparison(
        trust_df,
        "AITrust",
        "Trust in AI output",
        value_order=list(axis5.TRUST_LABELS.values()),
        filter_labels=filter_labels,
    )
    trusting = comparison_sentence("trusting", axis5.trusting_by_group(df))
    no_trust = comparison_sentence("no trust", axis5.no_trust_by_group(df))
    if trusting and no_trust:
        st.markdown(
            f"**What it tells the client:** {trusting[0]:.0f}% of French respondents trust AI output at least when "
            f"they can verify it, against {trusting[1]:.0f}% in the comparison group, so verification works the same way. "
            f"The difference is a larger minority who do not trust it for most tasks: {no_trust[0]:.0f}% against {no_trust[1]:.0f}%."
        )

elif view == "Gap with comparison":
    question = st.selectbox("Question", ["Attitude", "Trust"], key="axis5_gap_question")
    if question == "Attitude":
        gap = axis5.category_gap(df, "AISentiment", axis5.SENTIMENT_ORDER)
    else:
        gap = axis5.category_gap(df, "AITrust", axis5.TRUST_ORDER, axis5.TRUST_LABELS)
    st.subheader(f"Gap between France and {comparison.lower()}, in percentage points")
    if gap.empty:
        st.warning(f"Not enough responses in both groups (threshold: {MIN_SAMPLE_SIZE}).")
    else:
        gap["side"] = gap["gap"].map(lambda v: "More in France" if v >= 0 else "Less in France")
        fig = px.bar(
            gap,
            x="gap",
            y="category",
            color="side",
            orientation="h",
            text=gap["gap"].map(lambda v: f"{v:+.0f} pts"),
            hover_data={"france": ":.1f", "comparison": ":.1f"},
            category_orders={"category": gap["category"].tolist()},
            labels={"gap": "Percentage points (France minus comparison)", "category": "", "side": ""},
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(df["AISentiment" if question == "Attitude" else "AITrust"].notna().sum()), filter_labels)
        top, bottom = gap.sort_values("gap").iloc[-1], gap.sort_values("gap").iloc[0]
        st.markdown(
            f"**What it tells the client:** \"{top['category']}\" is the answer most over-represented in France "
            f"({top['gap']:+.0f} pts) and \"{bottom['category']}\" the most under-represented ({bottom['gap']:+.0f} pts). "
            "Read the largest gaps first: they show where the French answer really differs."
        )

elif view == "Attitude by segment":
    segment = st.selectbox("Segment", list(axis5.SEGMENTS), key="axis5_segment")
    result = axis5.favorable_share_by_segment(df, segment)
    shown = result[result["reliable"]]
    st.subheader(f"Share with a favorable attitude, by {segment.lower()}")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per cell).")
    else:
        fig = px.bar(
            shown,
            x="segment",
            y="share",
            color=GROUP_COLUMN,
            barmode="group",
            text=shown.apply(lambda r: f"{r['share']:.0f}% (n={r['answers']})", axis=1),
            category_orders={GROUP_COLUMN: group_order(df)},
            labels={"share": "% favorable", "segment": "", GROUP_COLUMN: ""},
        )
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(shown["answers"].sum()), filter_labels)
        hidden = result[~result["reliable"]]
        if len(hidden):
            st.caption(f"Hidden cells (fewer than {MIN_SAMPLE_SIZE} responses): {len(hidden)}.")
        pivot = shown.pivot_table(index="segment", columns=GROUP_COLUMN, values="share")
        if GROUP_FRANCE in pivot.columns and comparison in pivot.columns:
            gaps = (pivot[GROUP_FRANCE] - pivot[comparison]).dropna()
            if len(gaps) and (gaps < 0).all():
                st.markdown(
                    "**What it tells the client:** French developers are less favorable than the comparison group "
                    "in every segment shown, so the reluctance is general and not limited to one profile."
                )
            elif len(gaps):
                st.markdown(
                    f"**What it tells the client:** the French gap is not the same everywhere: it is largest for "
                    f"\"{gaps.idxmin()}\" ({gaps.min():+.0f} pts) and smallest for \"{gaps.idxmax()}\" "
                    f"({gaps.max():+.0f} pts). Target the profiles with the largest gap first."
                )

else:
    result = axis5.trust_by_attitude(df)
    shown = result[result["reliable"]]
    st.subheader("Share trusting AI output at least when they can verify it, by attitude")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per cell).")
    else:
        fig = px.bar(
            shown,
            x="attitude",
            y="share",
            color=GROUP_COLUMN,
            barmode="group",
            text=shown.apply(lambda r: f"{r['share']:.0f}% (n={r['answers']})", axis=1),
            category_orders={GROUP_COLUMN: group_order(df)},
            labels={"share": "% trusting", "attitude": "", GROUP_COLUMN: ""},
        )
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(shown["answers"].sum()), filter_labels)
        st.markdown(
            "**What it tells the client:** attitude and trust go together. Developers who are unfavorable to AI "
            "trust its output less, in France as elsewhere: winning attitudes first is what moves trust."
        )
