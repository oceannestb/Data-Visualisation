import pandas as pd

from src import analyses
from src.constants import (
    AI_NO_AVOIDANCE,
    AI_NOT_TRAINED,
    GROUP_COLUMN,
    GROUP_FRANCE,
    MIN_SAMPLE_SIZE,
)

SHORT_REASONS = {
    "Concern over losing job skills or training an AI to replace you": "Fear of losing skills or job",
    "Moral or ethical concerns": "Moral or ethical concerns",
    "Environmental concerns": "Environmental concerns",
    "Issues with privacy or security": "Privacy or security",
    "Difficulty or lack of training": "Lack of training",
}

APPROVED_TOOLS = ["We use a few approved tools or models", "We mostly use one approved tool or model"]
REASON_EXCLUDED = [AI_NO_AVOIDANCE, "Other, please specify:"]


def other_group(df):
    others = [g for g in df[GROUP_COLUMN].unique() if g != GROUP_FRANCE]
    return others[0]


def indicator_table(df):
    long = analyses.headline_indicators(df)
    other = other_group(df)
    france = long[long[GROUP_COLUMN] == GROUP_FRANCE].set_index("indicator")
    rest = long[long[GROUP_COLUMN] == other].set_index("indicator")
    table = pd.DataFrame(
        {
            "france": france["share"],
            "other": rest["share"],
            "n_france": france["answers"],
            "n_other": rest["answers"],
        }
    )
    table["gap"] = table["france"] - table["other"]
    table["reliable"] = (table["n_france"] >= MIN_SAMPLE_SIZE) & (table["n_other"] >= MIN_SAMPLE_SIZE)
    return table.reset_index()


def _share(df, column, values):
    flags = df[column].dropna().isin(values)
    if len(flags) < MIN_SAMPLE_SIZE:
        return None, len(flags)
    return float(flags.mean() * 100), len(flags)


def lever_table(df):
    other = other_group(df)
    rows = []
    for label, column, values in [
        ("Not trained on AI last year", "LearnAI", [AI_NOT_TRAINED]),
        ("Company uses approved tools", "AITry", APPROVED_TOOLS),
    ]:
        row = {"lever": label}
        for key, group in [("france", GROUP_FRANCE), ("other", other)]:
            share, n = _share(df[df[GROUP_COLUMN] == group], column, values)
            row[key] = share
            row[f"n_{key}"] = n
        row["gap"] = None if row["france"] is None or row["other"] is None else row["france"] - row["other"]
        rows.append(row)
    return pd.DataFrame(rows)


def reason_gap_table(result, other):
    columns = ["reason", "france", "other", "gap"]
    table = result.pivot_table(index="AIAvoid", columns=GROUP_COLUMN, values="share")
    if GROUP_FRANCE not in table.columns or other not in table.columns:
        return pd.DataFrame(columns=columns)
    table = table[[GROUP_FRANCE, other]].dropna()
    table.columns = ["france", "other"]
    table["gap"] = table["france"] - table["other"]
    table = table.reset_index().rename(columns={"AIAvoid": "reason"})
    table["reason"] = table["reason"].map(SHORT_REASONS).fillna(table["reason"])
    return table.sort_values("gap", ascending=False).reset_index(drop=True)[columns]


def _versus(row, other):
    return f"{row['france']:.0f}% in France vs {row['other']:.0f}% ({other}, {row['gap']:+.0f} pts)"


def recommendation_steps(levers, gaps, other):
    levers = levers.set_index("lever")
    steps = []

    training = levers.loc["Not trained on AI last year"]
    text = "**1. Train first.** Run a training plan on AI tooling before the rollout."
    if training["gap"] is not None:
        text += f" Developers with no AI training last year: {_versus(training, other)}."
    text += " Indicator to track: share of the pilot team trained."
    steps.append(text)

    tools = levers.loc["Company uses approved tools"]
    text = "**2. Make the tooling official.** Choose one or two approved assistants."
    if tools["gap"] is not None:
        text += f" Companies with approved tools: {_versus(tools, other)}, so this is a small gap and not the main blocker, but it is a cheap step."
    text += " Indicator to track: weekly active users in the pilot team."
    steps.append(text)

    text = "**3. Answer the declared concerns.**"
    if len(gaps) >= 2 and gaps.iloc[0]["gap"] > 0 and gaps.iloc[-1]["gap"] < 0:
        top, low = gaps.iloc[0], gaps.iloc[-1]
        text += (
            f" The reason that stands out most in France is {top['reason'].lower()} ({top['france']:.0f}% vs {top['other']:.0f}% in {other}),"
            f" while {low['reason'].lower()} is cited less ({low['france']:.0f}% vs {low['other']:.0f}%)."
        )
    text += " Address the concerns openly. Indicator to track: share of the pilot team with a favorable attitude."
    steps.append(text)
    return steps


def top_reasons(df, top_n=3):
    base = df[df["AIAvoid"].notna() & (df["AIAvoid"] != AI_NO_AVOIDANCE)]
    result = analyses.share_by_group(base, "AIAvoid", exclude_values=["Other, please specify:"])
    result = result[result["reliable"]]
    france = result[result[GROUP_COLUMN] == GROUP_FRANCE].nlargest(top_n, "share")
    return france[["AIAvoid", "share", "group_size"]].reset_index(drop=True), result
