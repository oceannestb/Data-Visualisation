from dataclasses import dataclass

import pandas as pd

from src.constants import (
    ACTIVE_STATUSES,
    COMPARISON_EUROPE,
    COUNTRY,
    GROUP_COLUMN,
    GROUP_FRANCE,
    WESTERN_EUROPE,
    YEAR,
)


@dataclass(frozen=True)
class Population:
    year: int
    description: str
    size: int


def all_working(df):
    return df.loc[df["Employment"].isin(ACTIVE_STATUSES)].copy()


def working_population(df):
    workers = all_working(df)
    return workers.loc[workers["Country"] == COUNTRY].copy()


def comparison_frame(df, comparison):
    workers = all_working(df)
    france = workers[workers["Country"] == COUNTRY].assign(**{GROUP_COLUMN: GROUP_FRANCE})
    others = workers[workers["Country"] != COUNTRY]
    if comparison == COMPARISON_EUROPE:
        others = others[others["Country"].isin(WESTERN_EUROPE)]
    others = others.assign(**{GROUP_COLUMN: comparison})
    return pd.concat([france, others], ignore_index=True)


def describe_population(population_df, filters=None):
    if GROUP_COLUMN in population_df.columns:
        counts = population_df[GROUP_COLUMN].value_counts()
        groups = [GROUP_FRANCE] + [g for g in counts.index if g != GROUP_FRANCE]
        sizes = " vs ".join(f"{g}: {int(counts.get(g, 0))}" for g in groups)
        description = f"working developers (employees and independents), {sizes}"
    else:
        description = f"working developers in {COUNTRY} (employees and independents)"
    if filters:
        description += " — " + ", ".join(filters)
    return Population(YEAR, description, len(population_df))


def question_count(df, column):
    return int(df[column].notna().sum())


def apply_filters(df, filters):
    result = df
    for column, values in filters.items():
        if values:
            result = result[result[column].isin(values)]
    return result
