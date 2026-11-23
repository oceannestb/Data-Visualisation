import plotly.express as px
import streamlit as st

from src import analyses
from src.constantes import ORDRE_TRANCHES_AGE
from src.population import effectif_question
from src.ui.affichage import avertissement_echantillon, legende_population
from src.ui.chargement import charger_population_travail
from src.ui.filtres import filtres_communs

st.set_page_config(page_title="Développeurs en France — Numeum", layout="wide")

df_base = charger_population_travail()
df, libelles_filtres = filtres_communs(df_base, "accueil")

st.title("Attirer et retenir les développeurs en France")
st.markdown(
    "**Message pour Numeum :** à partir de la Stack Overflow Developer Survey 2026, "
    "ce tableau de bord éclaire ce qui compte pour les développeurs en activité en France : "
    "mode de travail, satisfaction, rémunération et parcours."
)
avertissement_echantillon()
legende_population(df, filtres=libelles_filtres)

if len(df) == 0:
    st.warning("Aucun répondant avec ces filtres.")
    st.stop()

col1, col2, col3 = st.columns(3)

part_flex = analyses.part_teletravail_ou_hybride(df)
col1.metric(
    "Part hors présentiel exclusif",
    f"{part_flex:.0f} %" if part_flex is not None else "n/d",
)
col1.caption(f"{effectif_question(df, 'WorkSetting')} réponses · 2026")

satisfaction = analyses.satisfaction_moyenne(df)
col2.metric(
    "Satisfaction moyenne (sur 10)",
    f"{satisfaction:.1f}" if satisfaction is not None else "n/d",
)
col2.caption(f"{effectif_question(df, 'JobSat')} réponses · 2026")

mediane = analyses.mediane_remuneration(df)
col3.metric(
    "Rémunération annuelle médiane (USD)",
    f"{mediane:,.0f}".replace(",", " ") if mediane is not None else "n/d",
)
col3.caption(f"{len(analyses.remuneration_valide(df))} réponses valides · 2026")

gauche, droite = st.columns(2)

with gauche:
    st.subheader("Mode de travail")
    rep = analyses.repartition_mode_travail(df)
    fig = px.bar(rep, x="part", y="WorkSetting", orientation="h", labels={"part": "% des répondants", "WorkSetting": ""})
    st.plotly_chart(fig, width="stretch")
    legende_population(df, effectif_question(df, "WorkSetting"), libelles_filtres)

with droite:
    st.subheader("Rémunération médiane par tranche d'âge")
    groupes = analyses.mediane_par_groupe(df, "Age", "ConvertedCompYearly", ORDRE_TRANCHES_AGE)
    groupes = groupes[groupes["fiable"]]
    fig = px.bar(groupes, x="Age", y="mediane", labels={"mediane": "USD / an", "Age": ""})
    st.plotly_chart(fig, width="stretch")
    legende_population(df, int(groupes["effectif"].sum()), libelles_filtres)
    st.caption("Tranches avec moins de 30 réponses masquées.")
