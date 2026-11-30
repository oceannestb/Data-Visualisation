import math

import pandas as pd

from src.analyses import ai_usage
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE

STATUS_COLUMNS = {
    "Currently use AI for it": "AIWorkCurrentlyUse",
    "Expect to use AI more": "AIWorkExpectMore",
    "Expect to use AI less": "AIWorkExpectLess",
    "Do not use AI and do not plan to": "AIWorkDoNotPlanToUse",
    "Not part of my workflow": "AIWorkNotInWorkflow",
}

CURRENT = "Currently use AI for it"
REFUSE = "Do not use AI and do not plan to"

TASKS = {
    "Generating code in a familiar area": ("Code in a familiar area", "Writing code"),
    "Generating code in an unfamiliar area": ("Code in an unfamiliar area", "Writing code"),
    "Debugging, troubleshooting, or refactoring code": ("Debugging, refactoring", "Writing code"),
    "Writing or improving tests": ("Tests", "Code quality"),
    "Reviewing code, pull requests, or design decisions": ("Code review", "Code quality"),
    "Finding or fixing security issues": ("Security issues", "Code quality"),
    "Writing documentation, comments, or knowledge base content": ("Documentation", "Knowledge"),
    "Answering straightforward technical questions": ("Simple technical questions", "Knowledge"),
    "Answering complex or ambiguous technical questions": ("Complex technical questions", "Knowledge"),
    "Understanding or onboarding to a new codebase": ("Onboarding to a codebase", "Knowledge"),
    "Searching, summarizing, or interpreting internal knowledge": ("Internal knowledge search", "Knowledge"),
    "Architecture or technical design exploration": ("Architecture, design", "Design and planning"),
    "Product, UX, or visual design": ("Product, UX design", "Design and planning"),
    "Writing tickets, requirements, plans, or project updates": ("Tickets, plans", "Design and planning"),
    "Analyzing data, logs, metrics, or query results": ("Data, logs analysis", "Operations"),
    "Creating or configuring development/test environments": ("Dev/test environments", "Operations"),
    "Deploying, operating, or troubleshooting production systems": ("Production, deployment", "Operations"),
    "Writing emails, messages, summaries, or other communication": ("Emails, messages", "Communication"),
    "Generating visual, audio, or multimedia elements": ("Multimedia content", "Communication"),
}

FAMILIES = list(dict.fromkeys(family for _, family in TASKS.values()))
TASK_LABELS = {task: label for task, (label, _) in TASKS.items()}
TASK_FAMILY = {task: family for task, (_, family) in TASKS.items()}

TOOL_COUNT_MAX = 30
TOOL_COUNT_BANDS = [(0, 0, "0"), (1, 1, "1"), (2, 2, "2"), (3, 3, "3"), (4, 5, "4-5"), (6, TOOL_COUNT_MAX, "6 or more")]
BREADTH_BANDS = [(0, 0, "None"), (1, 3, "1-3 tasks"), (4, 7, "4-7 tasks"), (8, 12, "8-12 tasks"), (13, len(TASKS), "13 or more")]

Z_95 = 1.96


def split_tasks(value):
    if pd.isna(value):
        return []
    return [task.strip() for task in value.split(";") if task.strip()]


def matrix_respondents(df):
    return df[list(STATUS_COLUMNS.values())].notna().any(axis=1)


def non_users(df):
    return df["AISelect"].map(ai_usage).eq(False)


def delegation_base(df, include_non_users=False):
    mask = matrix_respondents(df)
    if include_non_users:
        mask = mask | non_users(df)
    return df.loc[mask]


def _task_counts(base, column, tasks):
    exploded = base[[GROUP_COLUMN, column]].assign(task=base[column].map(split_tasks)).explode("task")
    exploded = exploded[exploded["task"].isin(tasks)]
    return exploded.groupby([GROUP_COLUMN, "task"]).size()


def task_shares(df, status=CURRENT, include_non_users=False, families=None):
    base = delegation_base(df, include_non_users)
    tasks = [t for t in TASKS if not families or TASK_FAMILY[t] in families]
    sizes = base[GROUP_COLUMN].value_counts()
    index = pd.MultiIndex.from_product([sizes.index, tasks], names=[GROUP_COLUMN, "task"])
    counts = _task_counts(base, STATUS_COLUMNS[status], tasks).reindex(index, fill_value=0)
    result = counts.rename("count").reset_index()
    result["base"] = result[GROUP_COLUMN].map(sizes).astype(int)
    result["share"] = result["count"] / result["base"] * 100
    result["reliable"] = result["base"] >= MIN_SAMPLE_SIZE
    result["label"] = result["task"].map(TASK_LABELS)
    result["family"] = result["task"].map(TASK_FAMILY)
    return result


def margin_of_error(share, n):
    p = share / 100
    return Z_95 * math.sqrt(p * (1 - p) / n) * 100 if n else float("nan")


def task_gaps(shares):
    reliable = shares[shares["reliable"]]
    groups = reliable[GROUP_COLUMN].unique().tolist()
    others = [g for g in groups if g != GROUP_FRANCE]
    if GROUP_FRANCE not in groups or not others:
        return pd.DataFrame(columns=["task", "label", "family", "france", "other", "gap", "margin", "clear"])
    other = others[0]
    france = reliable[reliable[GROUP_COLUMN] == GROUP_FRANCE].set_index("task")
    rest = reliable[reliable[GROUP_COLUMN] == other].set_index("task")
    result = pd.DataFrame(
        {
            "label": france["label"],
            "family": france["family"],
            "france": france["share"],
            "other": rest["share"],
            "n_france": france["base"],
            "n_other": rest["base"],
        }
    )
    result["gap"] = result["france"] - result["other"]
    result["margin"] = [
        Z_95 * math.sqrt(f / 100 * (1 - f / 100) / nf + o / 100 * (1 - o / 100) / no) * 100
        for f, o, nf, no in zip(result["france"], result["other"], result["n_france"], result["n_other"])
    ]
    result["clear"] = result["gap"].abs() > result["margin"]
    result["comparison"] = other
    return result.reset_index().sort_values("gap").reset_index(drop=True)


def task_status_profile(df, task):
    base = delegation_base(df)
    sizes = base[GROUP_COLUMN].value_counts()
    rows = []
    for status, column in STATUS_COLUMNS.items():
        chosen = base[column].map(lambda value: task in split_tasks(value))
        counts = chosen.groupby(base[GROUP_COLUMN]).sum()
        for group, size in sizes.items():
            rows.append(
                {
                    GROUP_COLUMN: group,
                    "status": status,
                    "count": int(counts.get(group, 0)),
                    "base": int(size),
                    "share": counts.get(group, 0) / size * 100,
                    "reliable": size >= MIN_SAMPLE_SIZE,
                }
            )
    return pd.DataFrame(rows)


def _band(value, bands):
    for low, high, label in bands:
        if low <= value <= high:
            return label
    return None


def _band_shares(values, groups, bands):
    frame = pd.DataFrame({GROUP_COLUMN: groups, "band": values.map(lambda v: _band(v, bands))}).dropna()
    order = [label for _, _, label in bands]
    sizes = frame[GROUP_COLUMN].value_counts()
    index = pd.MultiIndex.from_product([sizes.index, order], names=[GROUP_COLUMN, "band"])
    counts = frame.groupby([GROUP_COLUMN, "band"]).size().reindex(index, fill_value=0)
    result = counts.rename("count").reset_index()
    result["base"] = result[GROUP_COLUMN].map(sizes).astype(int)
    result["share"] = result["count"] / result["base"] * 100
    result["reliable"] = result["base"] >= MIN_SAMPLE_SIZE
    return result


def delegation_breadth(df, include_non_users=False):
    base = delegation_base(df, include_non_users)
    breadth = base[STATUS_COLUMNS[CURRENT]].map(lambda v: len([t for t in split_tasks(v) if t in TASKS]))
    return _band_shares(breadth, base[GROUP_COLUMN], BREADTH_BANDS)


def breadth_medians(df, include_non_users=False):
    base = delegation_base(df, include_non_users)
    breadth = base[STATUS_COLUMNS[CURRENT]].map(lambda v: len([t for t in split_tasks(v) if t in TASKS]))
    result = breadth.groupby(base[GROUP_COLUMN]).agg(median="median", answers="count").reset_index()
    result["reliable"] = result["answers"] >= MIN_SAMPLE_SIZE
    return result


def valid_tool_count(df):
    return df.loc[df["AIToolCount"].between(0, TOOL_COUNT_MAX)]


def tool_count_bands(df):
    valid = valid_tool_count(df)
    return _band_shares(valid["AIToolCount"], valid[GROUP_COLUMN], TOOL_COUNT_BANDS)


CURRENT_2025_COLUMNS = ["AIToolCurrently partially AI", "AIToolCurrently mostly AI"]
MATRIX_2025_COLUMNS = CURRENT_2025_COLUMNS + [
    "AIToolPlan to partially use AI",
    "AIToolPlan to mostly use AI",
    "AIToolDon't plan to use AI for this task",
]
AI_USERS_2025_PREFIX = "Yes"

HARMONISED_TASKS = {
    "Writing code": (
        ["Generating code in a familiar area", "Generating code in an unfamiliar area"],
        ["Writing code"],
    ),
    "Debugging": (["Debugging, troubleshooting, or refactoring code"], ["Debugging or fixing code"]),
    "Testing": (["Writing or improving tests"], ["Testing code"]),
    "Documentation": (
        ["Writing documentation, comments, or knowledge base content"],
        ["Documenting code", "Creating or maintaining documentation"],
    ),
    "Learning a codebase": (["Understanding or onboarding to a new codebase"], ["Learning about a codebase"]),
    "Searching for answers": (
        ["Answering straightforward technical questions", "Answering complex or ambiguous technical questions"],
        ["Search for answers"],
    ),
    "Code review": (["Reviewing code, pull requests, or design decisions"], ["Committing and reviewing code"]),
    "Deployment and monitoring": (
        ["Deploying, operating, or troubleshooting production systems"],
        ["Deployment and monitoring"],
    ),
    "Project planning": (
        ["Writing tickets, requirements, plans, or project updates"],
        ["Project planning"],
    ),
}


def _harmonised_flags(tasks_per_row, year_index):
    return pd.DataFrame(
        {
            name: tasks_per_row.map(lambda tasks, wanted=set(sources[year_index]): bool(wanted & tasks))
            for name, sources in HARMONISED_TASKS.items()
        }
    )


def _current_tasks_2026(df):
    base = df.loc[matrix_respondents(df)]
    return base, base[STATUS_COLUMNS[CURRENT]].map(lambda v: set(split_tasks(v)))


def _current_tasks_2025(df):
    answered = df[MATRIX_2025_COLUMNS].notna().any(axis=1)
    users = df["AISelect"].fillna("").str.startswith(AI_USERS_2025_PREFIX)
    base = df.loc[answered & users]
    tasks = base[CURRENT_2025_COLUMNS].apply(lambda row: set().union(*(set(split_tasks(v)) for v in row)), axis=1)
    return base, tasks


def harmonised_current_use(df, year):
    base, tasks = _current_tasks_2026(df) if year == 2026 else _current_tasks_2025(df)
    flags = _harmonised_flags(tasks, 0 if year == 2026 else 1)
    flags[GROUP_COLUMN] = base[GROUP_COLUMN].values
    sizes = flags[GROUP_COLUMN].value_counts()
    counts = flags.groupby(GROUP_COLUMN)[list(HARMONISED_TASKS)].sum()
    result = counts.stack().rename("count").reset_index().rename(columns={"level_1": "task"})
    result["base"] = result[GROUP_COLUMN].map(sizes).astype(int)
    result["share"] = result["count"] / result["base"] * 100
    result["reliable"] = result["base"] >= MIN_SAMPLE_SIZE
    result["year"] = year
    return result


def harmonised_comparison(df_2026, df_2025):
    return pd.concat(
        [harmonised_current_use(df_2025, 2025), harmonised_current_use(df_2026, 2026)], ignore_index=True
    )
