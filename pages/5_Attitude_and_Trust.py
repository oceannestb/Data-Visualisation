import plotly.express as px
import streamlit as st

from src import analyses_axis5 as axis5
from src.constants import GROUP_COLUMN, MIN_SAMPLE_SIZE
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
    "Is the French reluctance a matter of trust in AI output, or of attitude? "
    "Compare how developers feel about AI tools and how much they trust what they get."
)
sample_warning()
population_caption(df, filters=filter_labels)

if len(df) == 0:
    st.warning("No respondents with these filters.")
    st.stop()

view = st.radio(
    "View",
    ["Attitude", "Trust", "Attitude by segment", "Trust by attitude"],
    horizontal=True,
    key="axis5_view",
)

if view == "Attitude":
    show_comparison(
        df,
        "AISentiment",
        "Attitude toward using AI tools at work",
        value_order=axis5.SENTIMENT_ORDER,
        filter_labels=filter_labels,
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
    st.caption("Trust is the same question for everyone: compare the bars before concluding.")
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
            text=shown["answers"].map(lambda n: f"n={n}"),
            category_orders={GROUP_COLUMN: group_order(df)},
            labels={"share": "% favorable", "segment": "", GROUP_COLUMN: ""},
        )
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(shown["answers"].sum()), filter_labels)
        hidden = result[~result["reliable"]]
        if len(hidden):
            st.caption(f"Hidden cells (fewer than {MIN_SAMPLE_SIZE} responses): {len(hidden)}.")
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
            text=shown["answers"].map(lambda n: f"n={n}"),
            category_orders={GROUP_COLUMN: group_order(df)},
            labels={"share": "% trusting", "attitude": "", GROUP_COLUMN: ""},
        )
        st.plotly_chart(fig, width="stretch")
        population_caption(df, int(shown["answers"].sum()), filter_labels)
