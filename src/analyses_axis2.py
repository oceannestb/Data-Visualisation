import pandas as pd

MIN_N = 30


def share_by_group(df, column, group_col="group", min_n=MIN_N):
    data = df[[group_col, column]].dropna()
    sizes = data.groupby(group_col).size().rename("n").reset_index()
    counts = (
        data.groupby([group_col, column]).size().rename("count").reset_index()
    )
    out = counts.merge(sizes, on=group_col)
    out["share"] = out["count"] / out["n"] * 100
    return out[out["n"] >= min_n].reset_index(drop=True)


def multi_select_share(df, column, group_col="group", sep=";", min_n=MIN_N):
    data = df[[group_col, column]].dropna()
    sizes = data.groupby(group_col).size().rename("n").reset_index()
    exploded = data.assign(**{column: data[column].str.split(sep)}).explode(column)
    exploded[column] = exploded[column].str.strip()
    counts = (
        exploded.groupby([group_col, column]).size().rename("count").reset_index()
    )
    out = counts.merge(sizes, on=group_col)
    out["share"] = out["count"] / out["n"] * 100
    return out[out["n"] >= min_n].reset_index(drop=True)

def top_option_per_group(shares, option_col, group_col="group"):
    idx = shares.groupby(group_col)["share"].idxmax()
    return shares.loc[idx].reset_index(drop=True)