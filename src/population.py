from dataclasses import dataclass

import pandas as pd

from src.constantes import ANNEE, PAYS, STATUTS_ACTIFS


@dataclass(frozen=True)
class Population:
    annee: int
    description: str
    effectif: int


def population_travail(df):
    masque = (df["Country"] == PAYS) & (df["Employment"].isin(STATUTS_ACTIFS))
    return df.loc[masque].copy()


def decrire_population(df_population, filtres=None):
    description = f"développeurs en activité en {PAYS} (salariés et indépendants)"
    if filtres:
        description += " — " + ", ".join(filtres)
    return Population(ANNEE, description, len(df_population))


def effectif_question(df, colonne):
    return int(df[colonne].notna().sum())


def appliquer_filtres(df, filtres):
    resultat = df
    for colonne, valeurs in filtres.items():
        if valeurs:
            resultat = resultat[resultat[colonne].isin(valeurs)]
    return resultat
