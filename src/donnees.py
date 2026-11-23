import urllib.request

import pandas as pd

from src.constantes import (
    DOSSIER_DONNEES,
    FICHIER_RESULTATS,
    FICHIER_SCHEMA,
    URL_RESULTATS,
    URL_SCHEMA,
)


def _telecharger(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, destination)


def telecharger_si_absent():
    if not FICHIER_RESULTATS.exists():
        _telecharger(URL_RESULTATS, FICHIER_RESULTATS)
    if not FICHIER_SCHEMA.exists():
        _telecharger(URL_SCHEMA, FICHIER_SCHEMA)
    return DOSSIER_DONNEES


def lire_resultats():
    return pd.read_csv(FICHIER_RESULTATS, low_memory=False)


def lire_schema():
    return pd.read_csv(FICHIER_SCHEMA)
