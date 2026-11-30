import plotly.express as px
import streamlit as st

from src import analyses_axis4 as axis4
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE
from src.ui.charts import group_order
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame

st.set_page_config(page_title="Axis 4 — Barriers", layout="wide")

comparison = comparison_selector("4")
base_df = load_comparison_frame(comparison)
df, filter_labels = common_filters(base_df, "axis4")

st.title("Axis 4 — Barriers")
st.markdown(
    "Why do developers avoid AI tools at work? The survey asks for the **one reason** that best "
    "reflects their reasoning. These are **declared reasons**, not causes."
)
sample_warning()
population_caption(df, filters=filter_labels)

if len(df) == 0:
    st.warning("No respondents with these filters.")
    st.stop()

view = st.radio(
    "View",
    ["Who avoids AI", "Declared reasons", "Gap with comparison", "Avoidance by segment"],
    horizontal=True,
    key="axis4_view",
)


def group_share(result, group):
    row = result[(result[GROUP_COLUMN] == group) & result["reliable"]]
    return float(row["share"].iloc[0]) if len(row) else None


if view == "Who avoids AI":
    result = axis4.avoidance_share(df)
    shown = result[result["reliable"]]
    st.subheader("Share of developers who say they try to avoid AI at work")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        fig = px.bar(
            shown,
            x=GROUP_COLUMN,
            y="share",
            color=GROUP_COLUMN,
            text=shown.apply(lambda r: f"{r['share']:.0f}% (n={r['answers']})", axis=1),
            category_orders={GROUP_COLUMN: group_order(df)},
            labels={"share": "% who avoid AI", GROUP_COLUMN: ""},
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(shown["answers"].sum()), filter_labels)
        france, other = group_share(result, GROUP_FRANCE), group_share(result, comparison)
        if france is not None and other is not None:
            st.markdown(
                f"**What it tells the client:** {france:.0f}% of respondents in France say they avoid AI, "
                f"against {other:.0f}% in the comparison group. Reluctance is the starting point, "
                "so a rollout cannot simply assume developers will adopt the tools."
            )

elif view == "Declared reasons":
    result = axis4.reasons_among_avoiders(df)
    shown = result[result["reliable"]]
    st.subheader("Declared reason, among developers who avoid AI")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        order = shown[shown[GROUP_COLUMN] == GROUP_FRANCE].sort_values("share", ascending=False)["Reason"].tolist()
        fig = px.bar(
            shown,
            x="share",
            y="Reason",
            color=GROUP_COLUMN,
            orientation="h",
            barmode="group",
            text=shown["share"].map(lambda v: f"{v:.0f}%"),
            hover_data=["count", "group_size"],
            category_orders={"Reason": order or None, GROUP_COLUMN: group_order(df)},
            labels={"share": "% of those who avoid AI", "Reason": "", GROUP_COLUMN: ""},
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(shown.drop_duplicates(GROUP_COLUMN)["group_size"].sum()), filter_labels)
        st.caption("Respondents who do not avoid AI, and \"Other\" answers, are left out. One answer per respondent.")
        st.markdown(
            "**What it tells the client:** look at the order of the reasons in France. Concerns about skills, "
            "the environment and ethics are about values and careers, not only about tools or security."
        )

elif view == "Gap with comparison":
    gap = axis4.reason_gap(df)
    st.subheader(f"Gap between France and {comparison.lower()}, in percentage points")
    if gap.empty:
        st.warning(f"Not enough responses in both groups (threshold: {MIN_SAMPLE_SIZE}).")
    else:
        gap["side"] = gap["gap"].map(lambda v: "More cited in France" if v >= 0 else "Less cited in France")
        fig = px.bar(
            gap,
            x="gap",
            y="Reason",
            color="side",
            orientation="h",
            text=gap["gap"].map(lambda v: f"{v:+.0f} pts"),
            hover_data={"france": ":.1f", "comparison": ":.1f"},
            category_orders={"Reason": gap["Reason"].tolist()},
            labels={"gap": "Percentage points (France minus comparison)", "Reason": "", "side": ""},
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        reasons = axis4.reasons_among_avoiders(df)
        population_caption(df, int(reasons.drop_duplicates(GROUP_COLUMN)["group_size"].sum()), filter_labels)
        top, bottom = gap.iloc[0], gap.iloc[-1]
        st.markdown(
            f"**What it tells the client:** among those who avoid AI, \"{top['Reason']}\" is the reason most "
            f"over-cited in France ({top['gap']:+.0f} pts), and \"{bottom['Reason']}\" the most under-cited "
            f"({bottom['gap']:+.0f} pts). Answers should target the French reasons, not copy a global plan."
        )

else:
    segment = st.selectbox("Segment", list(axis4.SEGMENT_ORDERS), key="axis4_segment")
    result = axis4.avoidance_by_segment(df, segment)
    shown = result[result["reliable"]]
    st.subheader(f"Share who avoid AI, by {segment.lower()}")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per cell).")
    else:
        fig = px.bar(
            shown,
            x="segment",
            y="share",
            color=GROUP_COLUMN,
            barmode="group",
            text=shown["answers"].map(lambda n: f"n={n}"),
            category_orders={"segment": axis4.SEGMENT_ORDERS[segment], GROUP_COLUMN: group_order(df)},
            labels={"share": "% who avoid AI", "segment": "", GROUP_COLUMN: ""},
        )
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(shown["answers"].sum()), filter_labels)
        hidden = result[~result["reliable"]]
        if len(hidden):
            st.caption(f"Hidden cells (fewer than {MIN_SAMPLE_SIZE} responses): {len(hidden)}.")
        st.markdown(
            "**What it tells the client:** if the French gap appears in every segment, the reluctance is "
            "general and the rollout must address everyone, not only one profile."
        )
