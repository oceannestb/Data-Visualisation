import pandas as pd

from src.analyses import mediane_remuneration, part_teletravail_ou_hybride
from src.population import population_travail


def _echantillon():
    return pd.DataFrame(
        {
            "Country": ["France", "France", "France", "Germany"],
            "Employment": ["Employed", "Student", "Independent contractor, freelancer, or self-employed", "Employed"],
            "WorkSetting": ["Remote", "In-person", "In-person", "Remote"],
            "ConvertedCompYearly": [50000.0, 60000.0, 70000.0, 80000.0],
        }
    )


def test_population_travail_filtre_pays_et_statut():
    resultat = population_travail(_echantillon())
    assert len(resultat) == 2
    assert set(resultat["Country"]) == {"France"}


def test_part_teletravail():
    resultat = population_travail(_echantillon())
    assert part_teletravail_ou_hybride(resultat) == 50.0


def test_mediane_masquee_si_effectif_trop_faible():
    assert mediane_remuneration(population_travail(_echantillon())) is None
