from src.analyses_axis5 import ORG_BRACKETS
from src.constants import AI_FAVORABLE, GROUP_COLUMN, MIN_SAMPLE_SIZE

APPROACH_LABELS = {
    "We use a few approved tools or models": "A few approved tools",
    "We mostly use one approved tool or model": "One approved tool",
    "Different teams choose their own tools or models": "Each team chooses",
    "We are trying multiple tools or models before deciding what to use longer-term": "Still testing tools",
    "We are building internal tools or models": "Building internal tools",
    "We are not using AI tools or models in a meaningful way": "No meaningful use",
    "Not sure": "Not sure",
}

APPROACH_ORDER = list(APPROACH_LABELS.values())

MODES = {
    "A few approved tools": "Approved tools",
    "One approved tool": "Approved tools",
    "Each team chooses": "Free choice by team",
    "Still testing tools": "Still testing",
    "Building internal tools": "Building internal tools",
    "No meaningful use": "No use or not sure",
    "Not sure": "No use or not sure",
}

MODE_ORDER = [
    "Approved tools",
    "Free choice by team",
    "Still testing",
    "Building internal tools",
    "No use or not sure",
]

SIZE_ORDER = ["Small (under 100)", "Medium (100 to 999)", "Large (1,000 and over)"]


def with_approach(df):
    base = df.dropna(subset=["AITry"])
    approach = base["AITry"].map(APPROACH_LABELS)
    return base.assign(Approach=approach, Mode=approach.map(MODES))


def _share(base, by, flag):
    result = (
        base.groupby([GROUP_COLUMN, by])[flag]
        .agg(share=lambda s: s.mean() * 100, answers="count")
        .reset_index()
    )
    result["reliable"] = result["answers"] >= MIN_SAMPLE_SIZE
    return result


def approved_share_by_size(df):
    base = with_approach(df)
    base = base.assign(
        size=base["OrgSize"].map(ORG_BRACKETS),
        approved=base["Mode"].eq("Approved tools"),
    ).dropna(subset=["size"])
    return _share(base, "size", "approved")


def favorable_share_by_mode(df):
    base = with_approach(df).dropna(subset=["AISentiment"])
    base = base.assign(favorable=base["AISentiment"].isin(AI_FAVORABLE))
    return _share(base, "Mode", "favorable")


def approved_share(df):
    base = with_approach(df)
    result = base.groupby(GROUP_COLUMN)["Mode"].agg(
        share=lambda s: s.eq("Approved tools").mean() * 100, answers="count"
    )
    return result[result["answers"] >= MIN_SAMPLE_SIZE]
