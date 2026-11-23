import plotly.express as px
import streamlit as st

from src import analyses
from src.population import effectif_question
from src.ui.affichage import avertissement_echantillon, legende_population
from src.ui.chargement import charger_population_travail
from src.ui.filtres import filtres_communs

st.set_page_config(page_title="IA au travail", layout="wide")

df, libelles_filtres = filtres_communs(charger_population_travail(), "axe5")

st.title("Axe 5 — IA dans le travail")
st.caption("Responsable : à compléter")
avertissement_echantillon()
legende_population(df, effectif_question(df, "AISelect"), libelles_filtres)

rep = analyses.repartition(df, "AISelect")
fig = px.bar(rep, x="part", y="AISelect", orientation="h")
st.plotly_chart(fig, width="stretch")

st.info("À développer : sentiment, confiance et usages de l'IA selon le métier et l'expérience.")
