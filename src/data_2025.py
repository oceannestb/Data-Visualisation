import urllib.request

import pandas as pd

from src.constants import DATA_DIR

YEAR_2025 = 2025
RESULTS_2025_FILE = DATA_DIR / "survey_results_2025.csv"
RESULTS_2025_URL = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2025/results.csv"


def download_2025_if_missing():
    if not RESULTS_2025_FILE.exists():
        RESULTS_2025_FILE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(RESULTS_2025_URL, RESULTS_2025_FILE)
    return RESULTS_2025_FILE


def read_results_2025():
    return pd.read_csv(RESULTS_2025_FILE, low_memory=False)
