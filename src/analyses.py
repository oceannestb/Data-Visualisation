import pandas as pd

from src.constants import (
    AI_FAVORABLE,
    AI_NO_AVOIDANCE,
    AI_NO_USE,
    AI_NOT_TRAINED,
    AI_TRUST_IF_VERIFIABLE,
    COMPENSATION_MAX_USD,
    COMPENSATION_MIN_USD,
    GROUP_COLUMN,
    MIN_SAMPLE_SIZE,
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


def valid_compensation(df):
    series = df["ConvertedCompYearly"]
    mask = series.between(COMPENSATION_MIN_USD, COMPENSATION_MAX_USD)
    return df.loc[mask]


def median_compensation(df):
    valid = valid_compensation(df)
    if len(valid) < MIN_SAMPLE_SIZE:
        return None
    return float(valid["ConvertedCompYearly"].median())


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


def ai_usage(value):
    if pd.isna(value):
        return None
    tools = [tool.strip() for tool in value.split(";")]
    if AI_NO_USE in tools:
        return False if len(tools) == 1 else None
    return True


def _flag(test):
    def flag(series):
        return series.map(lambda value: None if pd.isna(value) else test(value))

    return flag


HEADLINE_INDICATORS = {
    "Use AI tools at work": ("AISelect", lambda series: series.map(ai_usage)),
    "Do not avoid AI": ("AIAvoid", _flag(lambda value: value == AI_NO_AVOIDANCE)),
    "Trained on AI last year": ("LearnAI", _flag(lambda value: value != AI_NOT_TRAINED)),
    "Favorable attitude": ("AISentiment", _flag(lambda value: value in AI_FAVORABLE)),
    "Trust output if easy to verify": ("AITrust", _flag(lambda value: value == AI_TRUST_IF_VERIFIABLE)),
}


def headline_indicators(df):
    rows = []
    for name, (column, flag) in HEADLINE_INDICATORS.items():
        for group, part in df.groupby(GROUP_COLUMN):
            flags = flag(part[column]).dropna().astype(bool)
            answers = len(flags)
            rows.append(
                {
                    "indicator": name,
                    GROUP_COLUMN: group,
                    "share": float(flags.mean() * 100) if answers else None,
                    "answers": answers,
                    "reliable": answers >= MIN_SAMPLE_SIZE,
                }
            )
    return pd.DataFrame(rows)


def share_by_group(df, value_column, group_column=GROUP_COLUMN, value_order=None, exclude_values=None):
    base = df[[group_column, value_column]].dropna()
    if exclude_values:
        base = base[~base[value_column].isin(exclude_values)]
    if value_order is not None:
        base = base[base[value_column].isin(value_order)]
    counts = base.groupby([group_column, value_column]).size().reset_index(name="count")
    sizes = base.groupby(group_column).size().rename("group_size").reset_index()
    result = counts.merge(sizes, on=group_column)
    result["share"] = result["count"] / result["group_size"] * 100
    result["reliable"] = result["group_size"] >= MIN_SAMPLE_SIZE
    if value_order is not None:
        result[value_column] = pd.Categorical(result[value_column], categories=value_order, ordered=True)
        result = result.sort_values([group_column, value_column])
    return result.reset_index(drop=True)


def multi_choice_shares(df, column, group_column=GROUP_COLUMN):
    base = df[[group_column, column]].dropna()
    sizes = base.groupby(group_column).size().rename("group_size").reset_index()
    exploded = base.assign(option=base[column].str.split(";")).explode("option")
    exploded["option"] = exploded["option"].str.strip()
    counts = exploded.groupby([group_column, "option"]).size().reset_index(name="count")
    result = counts.merge(sizes, on=group_column)
    result["share"] = result["count"] / result["group_size"] * 100
    result["reliable"] = result["group_size"] >= MIN_SAMPLE_SIZE
    return result.sort_values([group_column, "share"], ascending=[True, False]).reset_index(drop=True)
