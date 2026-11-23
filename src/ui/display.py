import streamlit as st

from src.constants import MIN_SAMPLE_SIZE, SAMPLE_WARNING
from src.population import describe_population


def population_caption(population_df, response_count=None, filters=None):
    population = describe_population(population_df, filters)
    text = f"Population: {population.description} · Year: {population.year} · {population.size} respondents"
    if response_count is not None:
        text += f" · {response_count} responses to this question"
    st.caption(text)


def sample_warning():
    st.info(SAMPLE_WARNING)


def small_sample_alert(count):
    if count < MIN_SAMPLE_SIZE:
        st.warning(
            f"Only {count} responses: unreliable result (threshold: {MIN_SAMPLE_SIZE})."
        )
        return True
    return False
