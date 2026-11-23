import plotly.express as px
import streamlit as st

from src import analyses
from src.population import effectif_question
from src.ui.affichage import avertissement_echantillon, legende_population
from src.ui.chargement import charger_population_travail
from src.ui.filtres import filtres_communs

st.set_page_config(page_title="Parcours et profils", layout="wide")

df, libelles_filtres = filtres_communs(charger_population_travail(), "axe4")

st.title("Axe 4 — Parcours et profils")
st.caption("Responsable : à compléter")
avertissement_echantillon()
legende_population(df, effectif_question(df, "Role"), libelles_filtres)

rep = analyses.repartition(df, "Role").head(10)
fig = px.bar(rep, x="part", y="Role", orientation="h")
st.plotly_chart(fig, width="stretch")

st.info("À développer : formation, années d'expérience, contributeur individuel ou manager.")
