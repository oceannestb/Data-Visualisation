import plotly.express as px
import streamlit as st

from src import analyses
from src.ui.affichage import alerte_petit_effectif, avertissement_echantillon, legende_population
from src.ui.chargement import charger_population_travail
from src.ui.filtres import filtres_communs

st.set_page_config(page_title="Rémunération", layout="wide")

df, libelles_filtres = filtres_communs(charger_population_travail(), "axe3")

st.title("Axe 3 — Rémunération")
st.caption("Responsable : à compléter")
avertissement_echantillon()

valide = analyses.remuneration_valide(df)
legende_population(df, len(valide), libelles_filtres)

if not alerte_petit_effectif(len(valide)):
    fig = px.histogram(valide, x="ConvertedCompYearly", nbins=30, labels={"ConvertedCompYearly": "USD / an"})
    st.plotly_chart(fig, width="stretch")

st.info("À développer : médiane par expérience, rôle, taille d'entreprise et mode de travail.")
