import pandas as pd

from src.analyses import ai_usage, headline_indicators, median_compensation, share_by_group
from src.constants import COMPARISON_EUROPE, COMPARISON_WORLD, GROUP_COLUMN
from src.population import comparison_frame, working_population


def _sample():
    return pd.DataFrame(
        {
            "Country": ["France", "France", "France", "Germany", "India"],
            "Employment": ["Employed", "Student", "Independent contractor, freelancer, or self-employed", "Employed", "Employed"],
            "AISelect": ["AI coding assistants or coding agents", "x", "I don’t use AI tools", "General-purpose AI chat tools", "General-purpose AI chat tools"],
            "AIAvoid": ["Moral or ethical concerns", None, "I do not avoid using AI at work or school", "Moral or ethical concerns", "Environmental concerns"],
            "LearnAI": ["No", None, "Yes, on my own", "No", "No"],
            "AISentiment": ["Very favorable", None, "Neutral", "Very favorable", "Neutral"],
            "AITrust": ["Not sure / I do not use AI tools", None, "I do not trust it for most work tasks", "I do not trust it for most work tasks", "I do not trust it for most work tasks"],
            "ConvertedCompYearly": [50000.0, 60000.0, 70000.0, 80000.0, 90000.0],
        }
    )


def test_working_population_filters_country_and_status():
    result = working_population(_sample())
    assert len(result) == 2
    assert set(result["Country"]) == {"France"}


def test_comparison_world_and_europe():
    world = comparison_frame(_sample(), COMPARISON_WORLD)
    europe = comparison_frame(_sample(), COMPARISON_EUROPE)
    assert set(world[GROUP_COLUMN]) == {"France", COMPARISON_WORLD}
    assert len(world) == 4
    assert len(europe) == 3


def test_median_hidden_when_sample_too_small():
    assert median_compensation(working_population(_sample())) is None


def test_ai_usage_flag():
    assert ai_usage("I don’t use AI tools") is False
    assert ai_usage("A;B") is True
    assert ai_usage("A;I don’t use AI tools") is None
    assert ai_usage(float("nan")) is None


def test_share_by_group_and_reliability():
    frame = comparison_frame(_sample(), COMPARISON_WORLD)
    result = share_by_group(frame, "AIAvoid")
    assert (result["reliable"] == False).all()
    assert abs(result.groupby(GROUP_COLUMN)["share"].sum() - 100).max() < 1e-9


def test_headline_indicators_shape():
    frame = comparison_frame(_sample(), COMPARISON_WORLD)
    result = headline_indicators(frame)
    assert set(result["indicator"]) >= {"Use AI tools at work", "Do not avoid AI"}
    assert set(result.columns) >= {"share", "answers", "reliable"}
