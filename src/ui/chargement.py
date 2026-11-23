import streamlit as st

from src.donnees import lire_resultats, telecharger_si_absent
from src.population import population_travail


@st.cache_data(show_spinner="Chargement des données 2026…")
def charger_resultats():
    telecharger_si_absent()
    return lire_resultats()


@st.cache_data(show_spinner=False)
def charger_population_travail():
    return population_travail(charger_resultats())
