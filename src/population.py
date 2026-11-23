from dataclasses import dataclass

import pandas as pd

from src.constants import ACTIVE_STATUSES, COUNTRY, YEAR


@dataclass(frozen=True)
class Population:
    year: int
    description: str
    size: int


def working_population(df):
    mask = (df["Country"] == COUNTRY) & (df["Employment"].isin(ACTIVE_STATUSES))
    return df.loc[mask].copy()


def describe_population(population_df, filters=None):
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
