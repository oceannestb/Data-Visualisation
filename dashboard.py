import plotly.express as px
import streamlit as st

from src import analyses_dashboard as board
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE
from src.ui.charts import group_order
from src.ui.display import population_caption, sample_warning
from src.ui.filters import comparison_selector
from src.ui.loading import load_comparison_frame

comparison = comparison_selector("home")
df = load_comparison_frame(comparison)
other = board.other_group(df)

st.title("French developers and AI coding assistants")
st.markdown(
    "**Question:** Why are developers in France more reluctant about AI than their international peers, "
    "and what should be done to roll out coding assistants?  \n"
    "**Client:** head of engineering of a Paris scale-up of about 200 developers."
)
st.markdown(
    "**Message for the head of engineering:** French developers are more reluctant "
    "about AI than their peers abroad, yet they trust its output as much when it is easy to verify. "
    "The gap comes with less AI training and a different mix of declared reasons: "
    "train first, make the tooling official, then answer the concerns that stand out in France."
)
sample_warning()
population_caption(df)

indicators = board.indicator_table(df)
reliable = indicators[indicators["reliable"]].set_index("indicator")

st.subheader("France vs " + other.lower())
columns = st.columns(len(reliable))
for column, (name, row) in zip(columns, reliable.iterrows()):
    same = abs(row["gap"]) < 0.5
    column.metric(
        name,
        f"{row['france']:.0f}%",
        f"same as {other.lower()}" if same else f"{row['gap']:+.0f} pts vs {other.lower()}",
        delta_color="off",
        delta_arrow="off" if same else "auto",
    )
    column.caption(f"France n = {int(row['n_france'])} · {other} n = {int(row['n_other'])}")

long = indicators.melt(
    id_vars=["indicator", "reliable"],
    value_vars=["france", "other"],
    var_name="side",
    value_name="share",
)
long = long[long["reliable"]]
long[GROUP_COLUMN] = long["side"].map({"france": GROUP_FRANCE, "other": other})
fig = px.bar(
    long,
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
st.caption(
    "Population: working developers (employees and independents), 2026. "
    f"Responses per group and indicator: {int(reliable['n_france'].min())}–{int(reliable['n_france'].max())} for France, "
    f"{int(reliable['n_other'].min())}–{int(reliable['n_other'].max())} for {other} "
    f"(groups under {MIN_SAMPLE_SIZE} hidden)."
)

left, right = st.columns([3, 2])

with left:
    st.subheader("Why French developers hold back")
    reasons, all_reasons = board.top_reasons(df)
    if reasons.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE}).")
    else:
        chosen = all_reasons[all_reasons["AIAvoid"].isin(reasons["AIAvoid"])].assign(
            reason=lambda d: d["AIAvoid"].map(board.SHORT_REASONS).fillna(d["AIAvoid"])
        )
        fig = px.bar(
            chosen,
            x="share",
            y="reason",
            color=GROUP_COLUMN,
            orientation="h",
            barmode="group",
            category_orders={GROUP_COLUMN: group_order(df)},
            labels={"share": "% of those who avoid AI", "reason": "", GROUP_COLUMN: ""},
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        st.caption(
            "Declared reasons, not causes. Base: respondents who avoid AI for at least one reason. "
            + " · ".join(f"{g}: n = {int(n)}" for g, n in all_reasons.drop_duplicates(GROUP_COLUMN).set_index(GROUP_COLUMN)["group_size"].items())
        )

with right:
    st.subheader("Levers for the rollout")
    levers = board.lever_table(df)
    for _, row in levers.iterrows():
        if row["gap"] is None:
            st.metric(row["lever"], "n/a")
            continue
        st.metric(
            row["lever"],
            f"{row['france']:.0f}% in France",
            f"{row['gap']:+.0f} pts vs {other.lower()} ({row['other']:.0f}%)",
            delta_color="off",
        )
        st.caption(f"France n = {int(row['n_france'])} · {other} n = {int(row['n_other'])}")

st.subheader("Recommended plan in three steps")
steps = board.recommendation_steps(levers, board.reason_gap_table(all_reasons, other), other)
st.markdown("\n\n".join(steps))
st.caption(
    "These steps are hypotheses to test with a pilot team: the survey observes attitudes, "
    "it does not measure the effect of any action. Figures come from the charts above."
)
st.caption("Open the five axes in the sidebar to check each point in detail.")
