import plotly.express as px
import streamlit as st

from src import analyses_axis3 as axis3
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE
from src.ui.charts import group_order
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame

st.set_page_config(page_title="Axis 3 — Delegation", layout="wide")

comparison = comparison_selector("3")
base_df = load_comparison_frame(comparison)
df, filter_labels = common_filters(base_df, "axis3")

st.sidebar.header("Axis 3 options")
families = st.sidebar.multiselect("Task families", axis3.FAMILIES, key="axis3_families")
include_non_users = st.sidebar.checkbox(
    "Count non-users of AI as delegating nothing",
    key="axis3_non_users",
    help="By default the base is the AI users who answered the workflow question (only they were asked).",
)

labels = list(filter_labels)
if families:
    labels.append("tasks: " + ", ".join(families))
if include_non_users:
    labels.append("non-users counted as delegating nothing")
base_label = "AI users and non-users" if include_non_users else "AI users who answered the workflow question"

st.title("Axis 3 — Delegation: which tasks do developers hand over to AI?")
st.markdown(
    "French AI users delegate code writing, debugging and tests as much as their peers. "
    "They lag behind on knowledge tasks (internal search, onboarding, simple questions) "
    "and refuse AI more often for the future."
)
sample_warning()
population_caption(df, filters=labels)

if len(df) == 0:
    st.warning("No respondents with these filters.")
    st.stop()


def responses(table):
    return int(table[table["reliable"]].drop_duplicates(GROUP_COLUMN)["base"].sum())


def hidden_note(table):
    hidden = table.loc[~table["reliable"], GROUP_COLUMN].unique().tolist()
    if hidden:
        st.caption(f"Hidden (fewer than {MIN_SAMPLE_SIZE} responses): {', '.join(hidden)}.")


def group_sizes(table):
    sizes = table.drop_duplicates(GROUP_COLUMN).set_index(GROUP_COLUMN)["base"]
    return " · ".join(f"{group}: n = {int(sizes[group])}" for group in group_order(df) if group in sizes)


view = st.radio(
    "View",
    ["Tasks by status", "Gap France vs comparison", "Zoom on one task", "Breadth and number of tools"],
    horizontal=True,
    key="axis3_view",
)

if view == "Tasks by status":
    status = st.selectbox("Answer", list(axis3.STATUS_COLUMNS), key="axis3_status")
    shares = axis3.task_shares(df, status, include_non_users, families)
    shown = shares[shares["reliable"]]
    st.subheader(f"Share of respondents per task: “{status}”")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        order = (
            shown[shown[GROUP_COLUMN] == GROUP_FRANCE].sort_values("share", ascending=False)["label"].tolist()
            or shown.groupby("label")["share"].max().sort_values(ascending=False).index.tolist()
        )
        fig = px.bar(
            shown,
            x="share",
            y="label",
            color=GROUP_COLUMN,
            orientation="h",
            barmode="group",
            hover_data={"family": True, "count": True, "base": True},
            category_orders={"label": order[::-1], GROUP_COLUMN: group_order(df)},
            labels={"share": f"% of {base_label.lower()}", "label": "", GROUP_COLUMN: "", "base": "n"},
            height=max(400, 28 * len(order) + 120),
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        population_caption(df, responses(shares), labels)
        st.caption(f"Base: {base_label} ({group_sizes(shown)}). A respondent can choose several tasks: bars do not add up to 100%.")
        hidden_note(shares)
        france = shown[shown[GROUP_COLUMN] == GROUP_FRANCE].sort_values("share", ascending=False)
        if not france.empty:
            top = france.iloc[0]
            st.markdown(
                f"**Reading:** in France, the task most often answered “{status}” is "
                f"*{top['label']}* ({top['share']:.0f}% of n = {int(top['base'])})."
            )

elif view == "Gap France vs comparison":
    status = st.selectbox("Answer", list(axis3.STATUS_COLUMNS), key="axis3_gap_status")
    gaps = axis3.task_gaps(axis3.task_shares(df, status, include_non_users, families))
    st.subheader(f"Gap France minus {comparison} in points: “{status}”")
    if gaps.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        gaps = gaps.assign(
            difference=gaps["clear"].map({True: "Beyond the margin of error", False: "Within the margin of error"})
        )
        fig = px.bar(
            gaps,
            x="gap",
            y="label",
            color="difference",
            orientation="h",
            error_x="margin",
            hover_data={"france": ":.1f", "other": ":.1f", "margin": ":.1f", "family": True},
            category_orders={
                "label": gaps["label"].tolist(),
                "difference": ["Beyond the margin of error", "Within the margin of error"],
            },
            color_discrete_map={"Beyond the margin of error": "#1f77b4", "Within the margin of error": "#c7c7c7"},
            labels={"gap": "Points (France minus comparison)", "label": "", "difference": ""},
            height=max(400, 28 * len(gaps) + 120),
        )
        fig.add_vline(x=0, line_color="grey")
        fig.update_yaxes(automargin=True)
        st.plotly_chart(fig, width="stretch")
        n_france = int(gaps["n_france"].iloc[0])
        n_other = int(gaps["n_other"].iloc[0])
        population_caption(df, n_france + n_other, labels)
        st.caption(
            f"Base: {base_label} (France: n = {n_france} · {comparison}: n = {n_other}). "
            "Black lines: 95% margin of error of the gap. Grey bars: the gap could be due to chance."
        )
        clear = gaps[gaps["clear"]]
        if clear.empty:
            st.markdown("**Reading:** no gap is larger than the margin of error with these filters.")
        else:
            low = clear.iloc[0]
            high = clear.iloc[-1]
            parts = []
            if low["gap"] < 0:
                parts.append(f"less often for *{low['label']}* ({low['france']:.0f}% vs {low['other']:.0f}%)")
            if high["gap"] > 0:
                parts.append(f"more often for *{high['label']}* ({high['france']:.0f}% vs {high['other']:.0f}%)")
            st.markdown(f"**Reading:** French respondents answer “{status}” " + " and ".join(parts) + ".")

elif view == "Zoom on one task":
    tasks = [t for t in axis3.TASKS if not families or axis3.TASK_FAMILY[t] in families]
    task = st.selectbox("Task", tasks, format_func=axis3.TASK_LABELS.get, key="axis3_task")
    profile = axis3.task_status_profile(df, task)
    shown = profile[profile["reliable"]]
    st.subheader(f"How respondents position themselves on “{axis3.TASK_LABELS[task]}”")
    st.caption(f"Full wording: {task}")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        fig = px.bar(
            shown,
            x="share",
            y="status",
            color=GROUP_COLUMN,
            orientation="h",
            barmode="group",
            text=shown["share"].map(lambda v: f"{v:.0f}%"),
            category_orders={"status": list(axis3.STATUS_COLUMNS)[::-1], GROUP_COLUMN: group_order(df)},
            labels={"share": "% of AI users who answered the workflow question", "status": "", GROUP_COLUMN: ""},
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        population_caption(df, responses(profile), filter_labels)
        st.caption(
            f"Base: AI users who answered the workflow question ({group_sizes(shown)}). "
            "“Currently use” and “expect more” can both be chosen for the same task."
        )
        hidden_note(profile)
        table = shown.pivot(index="status", columns=GROUP_COLUMN, values="share")
        if GROUP_FRANCE in table.columns and table.shape[1] > 1:
            other = [g for g in table.columns if g != GROUP_FRANCE][0]
            st.markdown(
                f"**Reading:** in France, {table.loc[axis3.CURRENT, GROUP_FRANCE]:.0f}% already use AI for this task "
                f"({table.loc[axis3.CURRENT, other]:.0f}% for {other}) and "
                f"{table.loc[axis3.REFUSE, GROUP_FRANCE]:.0f}% refuse it ({table.loc[axis3.REFUSE, other]:.0f}%)."
            )

else:
    left, right = st.columns(2)
    with left:
        breadth = axis3.delegation_breadth(df, include_non_users)
        shown = breadth[breadth["reliable"]]
        st.subheader("Number of tasks currently delegated to AI")
        if shown.empty:
            st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
        else:
            fig = px.bar(
                shown,
                x="band",
                y="share",
                color=GROUP_COLUMN,
                barmode="group",
                category_orders={"band": [b[2] for b in axis3.BREADTH_BANDS], GROUP_COLUMN: group_order(df)},
                labels={"share": "% of respondents", "band": f"Tasks out of {len(axis3.TASKS)}", GROUP_COLUMN: ""},
            )
            st.plotly_chart(fig, width="stretch")
            population_caption(df, responses(breadth), labels)
            medians = axis3.breadth_medians(df, include_non_users)
            medians = medians[medians["reliable"]]
            st.caption(
                f"Base: {base_label}. Median number of tasks: "
                + " · ".join(f"{r[GROUP_COLUMN]}: {r['median']:.0f} (n = {int(r['answers'])})" for _, r in medians.iterrows())
                + ". The task-family filter does not apply here."
            )
            hidden_note(breadth)
    with right:
        tools = axis3.tool_count_bands(df)
        shown = tools[tools["reliable"]]
        st.subheader("Number of distinct AI tools used in a typical week")
        if shown.empty:
            st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
        else:
            fig = px.bar(
                shown,
                x="band",
                y="share",
                color=GROUP_COLUMN,
                barmode="group",
                category_orders={"band": [b[2] for b in axis3.TOOL_COUNT_BANDS], GROUP_COLUMN: group_order(df)},
                labels={"share": "% of respondents to the question", "band": "AI tools per week", GROUP_COLUMN: ""},
            )
            fig.update_xaxes(type="category")
            st.plotly_chart(fig, width="stretch")
            population_caption(df, responses(tools), filter_labels)
            st.caption(
                f"Base: respondents to the question ({group_sizes(shown)}). "
                f"Answers above {axis3.TOOL_COUNT_MAX} tools removed as implausible."
            )
            hidden_note(tools)
            one_tool = shown[shown["band"].isin(["0", "1"])].groupby(GROUP_COLUMN)["share"].sum()
            if GROUP_FRANCE in one_tool and len(one_tool) > 1:
                other = [g for g in one_tool.index if g != GROUP_FRANCE][0]
                st.markdown(
                    f"**Reading:** {one_tool[GROUP_FRANCE]:.0f}% of French respondents use at most one AI tool "
                    f"per week, vs {one_tool[other]:.0f}% for {other}. Fewer tools also means fewer tasks covered: "
                    "see axis 1 for how companies choose and approve tools."
                )

st.divider()
st.markdown(
    "**For the head of engineering:** start the roll-out with the tasks French developers already accept "
    "(code, debugging, tests, documentation), then work on the knowledge tasks where they lag behind "
    "(internal search, onboarding) with approved tools connected to internal sources."
)
