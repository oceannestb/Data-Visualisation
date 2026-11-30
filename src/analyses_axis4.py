import pandas as pd

from src.constants import AI_NO_AVOIDANCE, GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE

OTHER_REASON = "Other, please specify:"

REASON_LABELS = {
    "Concern over losing job skills or training an AI to replace you": "Losing skills or being replaced",
    "Environmental concerns": "Environmental concerns",
    "Moral or ethical concerns": "Moral or ethical concerns",
    "Issues with privacy or security": "Privacy or security",
    "Difficulty or lack of training": "Difficulty or lack of training",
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

ROLE_BRACKETS = {
    "Individual contributor": "Individual contributor",
    "Individual contributor in a senior or staff-level role": "Senior individual contributor",
    "Both people manager and individual contributor": "Manager or both",
    "People manager": "Manager or both",
}

EXPERIENCE_BINS = [-1, 5, 10, 20, 100]
EXPERIENCE_LABELS = ["0-5 years", "6-10 years", "11-20 years", "Over 20 years"]

SEGMENT_ORDERS = {
    "Age": ["Under 35", "35 and over"],
    "Company size": ["Small (under 100)", "Medium (100 to 999)", "Large (1,000 and over)"],
    "Role": ["Individual contributor", "Senior individual contributor", "Manager or both"],
    "Experience": EXPERIENCE_LABELS,
}


def years(series):
    text = series.astype("string")
    text = text.str.replace("Less than 1 year", "0", regex=False)
    text = text.str.replace("More than 50 years", "51", regex=False)
    return pd.to_numeric(text, errors="coerce")


def segment_values(df, segment):
    if segment == "Age":
        return df["Age"].map(AGE_BRACKETS)
    if segment == "Company size":
        return df["OrgSize"].map(ORG_BRACKETS)
    if segment == "Role":
        return df["ICorPM"].map(ROLE_BRACKETS)
    if segment == "Experience":
        return pd.cut(years(df["WorkExp"]), bins=EXPERIENCE_BINS, labels=EXPERIENCE_LABELS).astype("string")
    raise ValueError(f"Unknown segment: {segment}")


def answered(df):
    return df[df["AIAvoid"].notna()]


def avoidance_share(df):
    base = answered(df).assign(avoid=lambda d: d["AIAvoid"] != AI_NO_AVOIDANCE)
    result = (
        base.groupby(GROUP_COLUMN)["avoid"]
        .agg(share=lambda s: s.mean() * 100, answers="count")
        .reset_index()
    )
    result["reliable"] = result["answers"] >= MIN_SAMPLE_SIZE
    return result


def avoiders(df):
    base = answered(df)
    return base[~base["AIAvoid"].isin([AI_NO_AVOIDANCE, OTHER_REASON])].assign(
        Reason=lambda d: d["AIAvoid"].map(REASON_LABELS)
    )


def reasons_among_avoiders(df):
    base = avoiders(df)
    counts = base.groupby([GROUP_COLUMN, "Reason"]).size().reset_index(name="count")
    sizes = base.groupby(GROUP_COLUMN).size().rename("group_size").reset_index()
    result = counts.merge(sizes, on=GROUP_COLUMN)
    result["share"] = result["count"] / result["group_size"] * 100
    result["reliable"] = result["group_size"] >= MIN_SAMPLE_SIZE
    return result


def reason_gap(df):
    result = reasons_among_avoiders(df)
    reliable_groups = result.loc[result["reliable"], GROUP_COLUMN].unique()
    if GROUP_FRANCE not in reliable_groups or len(reliable_groups) < 2:
        return pd.DataFrame(columns=["Reason", "france", "comparison", "gap"])
    table = result.pivot(index="Reason", columns=GROUP_COLUMN, values="share").fillna(0)
    other = [g for g in table.columns if g != GROUP_FRANCE][0]
    gap = pd.DataFrame(
        {"france": table[GROUP_FRANCE], "comparison": table[other], "gap": table[GROUP_FRANCE] - table[other]}
    )
    return gap.sort_values("gap", ascending=False).reset_index()


def avoidance_by_segment(df, segment):
    base = answered(df).assign(segment=lambda d: segment_values(d, segment))
    base = base.dropna(subset=["segment"]).assign(avoid=lambda d: d["AIAvoid"] != AI_NO_AVOIDANCE)
    result = (
        base.groupby([GROUP_COLUMN, "segment"])["avoid"]
        .agg(share=lambda s: s.mean() * 100, answers="count")
        .reset_index()
    )
    result["reliable"] = result["answers"] >= MIN_SAMPLE_SIZE
    return result
