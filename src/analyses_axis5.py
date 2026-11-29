import pandas as pd

from src.constants import AI_FAVORABLE, GROUP_COLUMN, MIN_SAMPLE_SIZE

SENTIMENT_ORDER = [
    "Very favorable",
    "Somewhat favorable",
    "Neutral",
    "Somewhat unfavorable",
    "Very unfavorable",
    "Not sure",
]

TRUST_ORDER = [
    "I trust it for many tasks, including important work decisions",
    "I trust it when I can easily verify the output",
    "I trust it for many tasks, but not important work decisions",
    "I trust it for low-risk work tasks only",
    "I do not trust it for most work tasks",
]

TRUST_LABELS = {
    TRUST_ORDER[0]: "Many tasks, incl. important decisions",
    TRUST_ORDER[1]: "When I can easily verify",
    TRUST_ORDER[2]: "Many tasks, not important decisions",
    TRUST_ORDER[3]: "Low-risk tasks only",
    TRUST_ORDER[4]: "Not for most tasks",
}

AGE_BRACKETS = {
    "Under 18 years old": "Under 35",
    "18-24 years old": "Under 35",
    "25-34 years old": "Under 35",
    "35-44 years old": "35 and over",
    "45-54 years old": "35 and over",
    "55-64 years old": "35 and over",
    "65 years or older": "35 and over",
}

ORG_BRACKETS = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Small (under 100)",
    "Less than 20 employees": "Small (under 100)",
    "20 to 99 employees": "Small (under 100)",
    "100 to 499 employees": "Medium (100 to 999)",
    "500 to 999 employees": "Medium (100 to 999)",
    "1,000 to 4,999 employees": "Large (1,000 and over)",
    "5,000 to 9,999 employees": "Large (1,000 and over)",
    "10,000 or more employees": "Large (1,000 and over)",
}

SEGMENTS = {"Age": ("Age", AGE_BRACKETS), "Company size": ("OrgSize", ORG_BRACKETS)}


def favorable_share_by_segment(df, segment_label):
    column, brackets = SEGMENTS[segment_label]
    base = df[[GROUP_COLUMN, column, "AISentiment"]].dropna()
    base = base.assign(
        segment=base[column].map(brackets),
        favorable=base["AISentiment"].isin(AI_FAVORABLE),
    ).dropna(subset=["segment"])
    result = (
        base.groupby([GROUP_COLUMN, "segment"])["favorable"]
        .agg(share=lambda s: s.mean() * 100, answers="count")
        .reset_index()
    )
    result["reliable"] = result["answers"] >= MIN_SAMPLE_SIZE
    return result


def trust_by_attitude(df):
    base = df[[GROUP_COLUMN, "AISentiment", "AITrust"]].dropna()
    base = base.assign(
        attitude=base["AISentiment"].map(
            lambda v: "Favorable" if v in AI_FAVORABLE else ("Unfavorable" if "unfavorable" in v else None)
        ),
        verify_or_more=base["AITrust"].isin(TRUST_ORDER[:2]),
    ).dropna(subset=["attitude"])
    result = (
        base.groupby([GROUP_COLUMN, "attitude"])["verify_or_more"]
        .agg(share=lambda s: s.mean() * 100, answers="count")
        .reset_index()
    )
    result["reliable"] = result["answers"] >= MIN_SAMPLE_SIZE
    return result
