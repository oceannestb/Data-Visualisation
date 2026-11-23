import pandas as pd

from src.analyses import median_compensation, remote_or_hybrid_share
from src.population import working_population


def _sample():
    return pd.DataFrame(
        {
            "Country": ["France", "France", "France", "Germany"],
            "Employment": ["Employed", "Student", "Independent contractor, freelancer, or self-employed", "Employed"],
            "WorkSetting": ["Remote", "In-person", "In-person", "Remote"],
            "ConvertedCompYearly": [50000.0, 60000.0, 70000.0, 80000.0],
        }
    )


def test_working_population_filters_country_and_status():
    result = working_population(_sample())
    assert len(result) == 2
    assert set(result["Country"]) == {"France"}


def test_remote_share():
    result = working_population(_sample())
    assert remote_or_hybrid_share(result) == 50.0


def test_median_hidden_when_sample_too_small():
    assert median_compensation(working_population(_sample())) is None
