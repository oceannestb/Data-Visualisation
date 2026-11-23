"""Axis 4: backgrounds and profiles of working developers in France.

Pure pandas functions, no Streamlit: the page only calls them and displays.
"""

import pandas as pd

from src.analyses import distribution
from src.constants import AGE_GROUP_ORDER

EXPERIENCE_BINS = [-1, 2, 5, 10, 20, 100]
EXPERIENCE_LABELS = ["0-2 years", "3-5 years", "6-10 years", "11-20 years", "Over 20 years"]

AGE_GROUPS = {
    "Under 18 years old": "Under 25",
    "18-24 years old": "Under 25",
    "25-34 years old": "25-34",
    "35-44 years old": "35-44",
    "45-54 years old": "45 and over",
    "55-64 years old": "45 and over",
    "65 years or older": "45 and over",
}
AGE_GROUP_SHORT_ORDER = ["Under 25", "25-34", "35-44", "45 and over"]

TOP_ROLES = 10
OTHER = "Other"


def years(series):
    """Convert a years column to numbers ("Less than 1 year" -> 0, "More than 50 years" -> 51)."""
    text = series.astype("string")
    text = text.str.replace("Less than 1 year", "0", regex=False)
    text = text.str.replace("More than 50 years", "51", regex=False)
    return pd.to_numeric(text, errors="coerce")


def experience_bracket(series):
    """Group professional experience (WorkExp) into 5 brackets."""
    return pd.cut(years(series), bins=EXPERIENCE_BINS, labels=EXPERIENCE_LABELS)


def short_label(label):
    """Shorten long survey labels: keep the text before the first parenthesis."""
    if pd.isna(label):
        return label
    return str(label).split("(")[0].strip()


def age_distribution(df):
    """Respondents by age group, in age order."""
    return distribution(df, "Age", order=AGE_GROUP_ORDER)


def education_distribution(df):
    """Respondents by degree level, most frequent first."""
    result = distribution(df, "Education")
    result["Education"] = result["Education"].map(short_label)
    return result


def experience_distribution(df):
    """Respondents by bracket of professional experience (WorkExp, not YearsCode)."""
    base = pd.DataFrame({"Experience": experience_bracket(df["WorkExp"])}).dropna()
    return distribution(base, "Experience", order=EXPERIENCE_LABELS)


def experience_summary(df):
    """Median of professional experience and of coding practice, with their counts."""
    work = years(df["WorkExp"]).dropna()
    code = years(df["YearsCode"]).dropna()
    return {
        "work_median": float(work.median()) if len(work) else None,
        "work_count": int(len(work)),
        "code_median": float(code.median()) if len(code) else None,
        "code_count": int(len(code)),
    }


def group_roles(series, top=TOP_ROLES):
    """Keep the `top` most frequent roles, group the others as "Other"."""
    kept = series.value_counts().head(top).index
    return series.where(series.isin(kept) | series.isna(), OTHER)


def role_distribution(df, top=TOP_ROLES):
    """Top roles plus "Other", with counts and shares."""
    base = pd.DataFrame({"Role": group_roles(df["Role"].dropna(), top)})
    result = distribution(base, "Role")
    others = result[result["Role"] == OTHER]
    return pd.concat([result[result["Role"] != OTHER], others], ignore_index=True)


def career_status(series):
    """Group ICorPM: every answer that mentions managing people becomes "Manager or both".

    "People manager" alone has too few responses (26), so it is merged with "Both".
    """
    def group(label):
        if pd.isna(label):
            return label
        text = str(label).lower()
        if "manag" in text or text.startswith("both"):
            return "Manager or both"
        return short_label(label)

    return series.map(group)


def status_by_experience(df):
    """Share of each career status within each experience bracket (each bracket = 100%)."""
    base = pd.DataFrame(
        {
            "Experience": experience_bracket(df["WorkExp"]),
            "Status": career_status(df["ICorPM"]),
        }
    ).dropna()
    return share_table(base, "Experience", "Status", EXPERIENCE_LABELS)


def education_by_age(df):
    """Share of each degree level within each age group (each age group = 100%)."""
    base = pd.DataFrame(
        {
            "Age group": df["Age"].map(AGE_GROUPS),
            "Education": df["Education"].map(short_label),
        }
    ).dropna()
    return share_table(base, "Age group", "Education", AGE_GROUP_SHORT_ORDER)


def share_table(base, group_column, value_column, group_order):
    """Long table: group, value, count, share within the group, group size."""
    counts = base.groupby([group_column, value_column], observed=True).size().reset_index(name="count")
    sizes = counts.groupby(group_column, observed=True)["count"].transform("sum")
    counts["share"] = counts["count"] / sizes * 100
    counts["group_size"] = sizes
    counts[group_column] = pd.Categorical(counts[group_column].astype(str), categories=group_order, ordered=True)
    return counts.sort_values([group_column, value_column]).reset_index(drop=True)


def role_options(df, top=TOP_ROLES):
    """Role list for the sidebar filter: the top roles, then "Other"."""
    return df["Role"].dropna().value_counts().head(top).index.tolist() + [OTHER]


def filter_roles(df, selected, top=TOP_ROLES):
    """Keep only the selected roles (grouping applied first). Empty selection = no filter."""
    if not selected:
        return df
    grouped = group_roles(df["Role"], top)
    return df[grouped.isin(selected)]
