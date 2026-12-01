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


def top_reasons(df, top_n=3):
    base = df[df["AIAvoid"].notna() & (df["AIAvoid"] != AI_NO_AVOIDANCE)]
    result = analyses.share_by_group(base, "AIAvoid", exclude_values=["Other, please specify:"])
    result = result[result["reliable"]]
    france = result[result[GROUP_COLUMN] == GROUP_FRANCE].nlargest(top_n, "share")
    return france[["AIAvoid", "share", "group_size"]].reset_index(drop=True), result
