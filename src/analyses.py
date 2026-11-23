import pandas as pd

from src.constants import (
    COMPENSATION_MAX_USD,
    COMPENSATION_MIN_USD,
    MIN_SAMPLE_SIZE,
    WORK_SETTING_LABELS,
)


def distribution(df, column, order=None, labels=None):
    series = df[column].dropna()
    counts = series.value_counts()
    if order is not None:
        counts = counts.reindex([o for o in order if o in counts.index])
    result = counts.rename_axis(column).reset_index(name="count")
    total = int(result["count"].sum())
    result["share"] = result["count"] / total * 100 if total else 0.0
    if labels:
        result[column] = result[column].map(labels).fillna(result[column])
    return result


def work_setting_distribution(df):
    return distribution(df, "WorkSetting", labels=WORK_SETTING_LABELS)


def remote_or_hybrid_share(df):
    series = df["WorkSetting"].dropna()
    if series.empty:
        return None
    return float((series != "In-person").mean() * 100)


def valid_compensation(df):
    series = df["ConvertedCompYearly"]
    mask = series.between(COMPENSATION_MIN_USD, COMPENSATION_MAX_USD)
    return df.loc[mask]


def median_compensation(df):
    valid = valid_compensation(df)
    if len(valid) < MIN_SAMPLE_SIZE:
        return None
    return float(valid["ConvertedCompYearly"].median())


def mean_satisfaction(df):
    series = df["JobSat"].dropna()
    if len(series) < MIN_SAMPLE_SIZE:
        return None
    return float(series.mean())


def median_by_group(df, group_column, value_column, order=None):
    base = df[[group_column, value_column]].dropna()
    if value_column == "ConvertedCompYearly":
        base = valid_compensation(base)
    aggregated = (
        base.groupby(group_column)[value_column]
        .agg(median="median", count="count")
        .reset_index()
    )
    aggregated["reliable"] = aggregated["count"] >= MIN_SAMPLE_SIZE
    if order is not None:
        aggregated[group_column] = pd.Categorical(aggregated[group_column], categories=order, ordered=True)
        aggregated = aggregated.sort_values(group_column)
    return aggregated
