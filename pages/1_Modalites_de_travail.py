import plotly.express as px
import streamlit as st

from src import analyses
from src.constantes import ORDRE_TAILLE_ENTREPRISE
from src.population import effectif_question
from src.ui.affichage import avertissement_echantillon, legende_population
from src.ui.chargement import charger_population_travail
from src.ui.filtres import filtres_communs

st.set_page_config(page_title="Modalités de travail", layout="wide")

df, libelles_filtres = filtres_communs(charger_population_travail(), "axe1")

st.title("Axe 1 — Modalités de travail")
st.caption("Responsable : à compléter")
avertissement_echantillon()
legende_population(df, effectif_question(df, "WorkSetting"), libelles_filtres)

rep = analyses.repartition_mode_travail(df)
fig = px.bar(rep, x="part", y="WorkSetting", orientation="h")
st.plotly_chart(fig, width="stretch")

st.info("À développer : croisements avec l'âge, la taille d'entreprise et le secteur.")
