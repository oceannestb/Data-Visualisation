import urllib.request

import pandas as pd

from src.constants import (
    DATA_DIR,
    RESULTS_FILE,
    RESULTS_URL,
    SCHEMA_FILE,
    SCHEMA_URL,
)


def _download(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, destination)


def download_if_missing():
    if not RESULTS_FILE.exists():
        _download(RESULTS_URL, RESULTS_FILE)
    if not SCHEMA_FILE.exists():
        _download(SCHEMA_URL, SCHEMA_FILE)
    return DATA_DIR


def read_results():
    return pd.read_csv(RESULTS_FILE, low_memory=False)


def read_schema():
    return pd.read_csv(SCHEMA_FILE)
