import plotly.express as px
import streamlit as st

from src import analyses
from src.population import effectif_question
from src.ui.affichage import avertissement_echantillon, legende_population
from src.ui.chargement import charger_population_travail
from src.ui.filtres import filtres_communs

st.set_page_config(page_title="Satisfaction", layout="wide")

df, libelles_filtres = filtres_communs(charger_population_travail(), "axe2")

st.title("Axe 2 — Satisfaction au travail")
st.caption("Responsable : à compléter")
avertissement_echantillon()
legende_population(df, effectif_question(df, "JobSat"), libelles_filtres)

rep = analyses.repartition(df, "JobSat")
fig = px.bar(rep.sort_values("JobSat"), x="JobSat", y="part", labels={"part": "% des répondants"})
st.plotly_chart(fig, width="stretch")

st.info("À développer : facteurs qui facilitent ou compliquent le travail (JobEase, JobDifficulty).")
