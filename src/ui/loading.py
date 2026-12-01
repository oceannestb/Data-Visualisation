# =====================================================================
# FICHIER : src/ui/loading.py
# =====================================================================
# Fichier commun de l'équipe qui charge les données pour les pages.
# Ma contribution : les 2 dernières fonctions (données 2025).
# @st.cache_data = Streamlit garde le résultat en mémoire : la 1re fois on
# calcule, les fois suivantes on réutilise le résultat (beaucoup plus rapide).

import streamlit as st

from src.data import download_if_missing, read_results
from src.data_2025 import download_2025_if_missing, read_results_2025
from src.population import comparison_frame, working_population


# Fonctions de l'équipe : charger les données 2026 et construire la population.
@st.cache_data(show_spinner="Loading 2026 data…")
def load_results():
    download_if_missing()
    return read_results()


@st.cache_data(show_spinner=False)
def load_working_population():
    return working_population(load_results())


@st.cache_data(show_spinner=False)
def load_comparison_frame(comparison):
    return comparison_frame(load_results(), comparison)


# --- MES AJOUTS ---
# load_results_2025 : télécharge (si besoin) puis lit le fichier 2025, une seule fois.
# Le message "Loading 2025 data..." s'affiche pendant le chargement.
@st.cache_data(show_spinner="Loading 2025 data (first time: about 140 MB to download)…")
def load_results_2025():
    download_2025_if_missing()
    return read_results_2025()


@st.cache_data(show_spinner=False)
# load_comparison_frame_2025 : même traitement qu'en 2026 (comparison_frame) :
# seulement les personnes qui travaillent, avec la colonne Group = France ou comparaison.
def load_comparison_frame_2025(comparison):
    return comparison_frame(load_results_2025(), comparison)
