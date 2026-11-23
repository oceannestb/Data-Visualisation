import pandas as pd

from src.constantes import (
    LIBELLES_MODE_TRAVAIL,
    REMUNERATION_MAX_USD,
    REMUNERATION_MIN_USD,
    SEUIL_EFFECTIF_MIN,
)


def repartition(df, colonne, ordre=None, libelles=None):
    serie = df[colonne].dropna()
    comptes = serie.value_counts()
    if ordre is not None:
        comptes = comptes.reindex([o for o in ordre if o in comptes.index])
    resultat = comptes.rename_axis(colonne).reset_index(name="effectif")
    total = int(resultat["effectif"].sum())
    resultat["part"] = resultat["effectif"] / total * 100 if total else 0.0
    if libelles:
        resultat[colonne] = resultat[colonne].map(libelles).fillna(resultat[colonne])
    return resultat


def repartition_mode_travail(df):
    return repartition(df, "WorkSetting", libelles=LIBELLES_MODE_TRAVAIL)


def part_teletravail_ou_hybride(df):
    serie = df["WorkSetting"].dropna()
    if serie.empty:
        return None
    return float((serie != "In-person").mean() * 100)


def remuneration_valide(df):
    serie = df["ConvertedCompYearly"]
    masque = serie.between(REMUNERATION_MIN_USD, REMUNERATION_MAX_USD)
    return df.loc[masque]


def mediane_remuneration(df):
    valide = remuneration_valide(df)
    if len(valide) < SEUIL_EFFECTIF_MIN:
        return None
    return float(valide["ConvertedCompYearly"].median())


def satisfaction_moyenne(df):
    serie = df["JobSat"].dropna()
    if len(serie) < SEUIL_EFFECTIF_MIN:
        return None
    return float(serie.mean())


def mediane_par_groupe(df, colonne_groupe, colonne_valeur, ordre=None):
    base = df[[colonne_groupe, colonne_valeur]].dropna()
    if colonne_valeur == "ConvertedCompYearly":
        base = remuneration_valide(base)
    agrege = (
        base.groupby(colonne_groupe)[colonne_valeur]
        .agg(mediane="median", effectif="count")
        .reset_index()
    )
    agrege["fiable"] = agrege["effectif"] >= SEUIL_EFFECTIF_MIN
    if ordre is not None:
        agrege[colonne_groupe] = pd.Categorical(agrege[colonne_groupe], categories=ordre, ordered=True)
        agrege = agrege.sort_values(colonne_groupe)
    return agrege
