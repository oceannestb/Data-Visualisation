# =====================================================================
# FICHIER : src/data_2025.py
# =====================================================================
# Gère le fichier du sondage 2025, utilisé seulement par la vue "2025 vs 2026".
# Le fichier (environ 140 Mo) n'est jamais mis sur GitHub : il est téléchargé
# dans le dossier data/ la première fois qu'on en a besoin.

import urllib.request

import pandas as pd

from src.constants import DATA_DIR

# Où ranger le fichier sur l'ordinateur, et où le télécharger (archive officielle Stack Overflow).
YEAR_2025 = 2025
RESULTS_2025_FILE = DATA_DIR / "survey_results_2025.csv"
RESULTS_2025_URL = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2025/results.csv"


# Télécharge le fichier SEULEMENT s'il n'existe pas déjà (exists).
# mkdir crée le dossier data/ s'il manque. urlretrieve fait le téléchargement.
def download_2025_if_missing():
    if not RESULTS_2025_FILE.exists():
        RESULTS_2025_FILE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(RESULTS_2025_URL, RESULTS_2025_FILE)
    return RESULTS_2025_FILE


# Lit le fichier CSV avec pandas et renvoie le tableau des réponses 2025.
# low_memory=False évite des avertissements sur les colonnes de types mélangés.
def read_results_2025():
    return pd.read_csv(RESULTS_2025_FILE, low_memory=False)
