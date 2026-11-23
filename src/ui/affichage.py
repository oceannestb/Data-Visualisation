import streamlit as st

from src.constantes import AVERTISSEMENT_ECHANTILLON, SEUIL_EFFECTIF_MIN
from src.population import decrire_population


def legende_population(df_population, effectif_reponses=None, filtres=None):
    population = decrire_population(df_population, filtres)
    texte = f"Population : {population.description} · Année : {population.annee} · {population.effectif} répondants"
    if effectif_reponses is not None:
        texte += f" · {effectif_reponses} réponses à cette question"
    st.caption(texte)


def avertissement_echantillon():
    st.info(AVERTISSEMENT_ECHANTILLON)


def alerte_petit_effectif(effectif):
    if effectif < SEUIL_EFFECTIF_MIN:
        st.warning(
            f"Seulement {effectif} réponses : résultat peu fiable (seuil : {SEUIL_EFFECTIF_MIN})."
        )
        return True
    return False
