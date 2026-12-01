import streamlit as st

from src.constants import AGE_GROUP_ORDER, COMPANY_SIZE_ORDER, COMPARISON_OPTIONS
from src.population import apply_filters


def _options(df, column, order=None):
    values = df[column].dropna().unique().tolist()
    if order:
        return [o for o in order if o in values]
    return sorted(values)


def comparison_selector(prefix):
    return st.sidebar.selectbox(
        "Compare France with",
        COMPARISON_OPTIONS,
        key=f"{prefix}_comparison",
        help="Rest of the world: all other countries. Rest of Western Europe: 15 countries, France excluded.",
    )


def common_filters(df, prefix):
    st.sidebar.header("Filters")
    age_key = f"{prefix}_age"
    size_key = f"{prefix}_size"
    age = st.sidebar.multiselect(
        "Age group", _options(df, "Age", AGE_GROUP_ORDER), key=age_key
    )
    size = st.sidebar.multiselect(
        "Company size",
        _options(df, "OrgSize", COMPANY_SIZE_ORDER),
        key=size_key,
    )
    filters = {"Age": age, "OrgSize": size}
    labels = []
    if age:
        labels.append("age: " + ", ".join(age))
    if size:
        labels.append("size: " + ", ".join(size))
    return apply_filters(df, filters), labels
