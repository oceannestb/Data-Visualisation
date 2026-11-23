from pathlib import Path

ANNEE = 2026
PAYS = "France"

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DONNEES = RACINE / "data"
FICHIER_RESULTATS = DOSSIER_DONNEES / "survey_results_public.csv"
FICHIER_SCHEMA = DOSSIER_DONNEES / "survey_results_schema.csv"

URL_BASE = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2026"
URL_RESULTATS = f"{URL_BASE}/survey_results_public.csv"
URL_SCHEMA = f"{URL_BASE}/survey_results_schema.csv"

STATUTS_ACTIFS = [
    "Employed",
    "Independent contractor, freelancer, or self-employed",
]

REMUNERATION_MIN_USD = 10_000
REMUNERATION_MAX_USD = 400_000

SEUIL_EFFECTIF_MIN = 30

AVERTISSEMENT_ECHANTILLON = (
    "Répondants volontaires à une enquête en ligne : ces résultats ne représentent "
    "pas l'ensemble des développeurs."
)

ORDRE_TRANCHES_AGE = [
    "Under 18 years old",
    "18-24 years old",
    "25-34 years old",
    "35-44 years old",
    "45-54 years old",
    "55-64 years old",
    "65 years or older",
]

ORDRE_TAILLE_ENTREPRISE = [
    "Just me - I am a freelancer, sole proprietor, etc.",
    "Less than 20 employees",
    "20 to 99 employees",
    "100 to 499 employees",
    "500 to 999 employees",
    "1,000 to 4,999 employees",
    "5,000 to 9,999 employees",
    "10,000 or more employees",
]

LIBELLES_MODE_TRAVAIL = {
    "Remote": "Télétravail complet",
    "In-person": "Présentiel",
    "Hybrid (some remote, leans heavy to in-person)": "Hybride, plutôt présentiel",
    "Hybrid (some in-person, leans heavy to flexibility)": "Hybride, plutôt flexible",
    "Your choice (very flexible, you can come in when you want or just as needed)": "Libre choix",
}
