import streamlit as st

from src.constantes import ORDRE_TAILLE_ENTREPRISE, ORDRE_TRANCHES_AGE
from src.population import appliquer_filtres


def _options(df, colonne, ordre=None):
    valeurs = df[colonne].dropna().unique().tolist()
    if ordre:
        return [o for o in ordre if o in valeurs]
    return sorted(valeurs)


def filtres_communs(df, prefixe):
    st.sidebar.header("Filtres")
    cle_age = f"{prefixe}_age"
    cle_taille = f"{prefixe}_taille"
    age = st.sidebar.multiselect(
        "Tranche d'âge", _options(df, "Age", ORDRE_TRANCHES_AGE), key=cle_age
    )
    taille = st.sidebar.multiselect(
        "Taille de l'entreprise",
        _options(df, "OrgSize", ORDRE_TAILLE_ENTREPRISE),
        key=cle_taille,
    )
    filtres = {"Age": age, "OrgSize": taille}
    libelles = []
    if age:
        libelles.append("âge : " + ", ".join(age))
    if taille:
        libelles.append("taille : " + ", ".join(taille))
    return appliquer_filtres(df, filtres), libelles
