# Architecture technique

## Principe

L'analyse est séparée de l'interface. Le dossier `src/` (hors `src/ui/`) ne contient aucun appel à Streamlit : il se teste seul. Seuls `app.py`, `pages/` et `src/ui/` utilisent Streamlit.

## Flux de données

```
survey_results_public.csv (GitHub, Git LFS, non versionné)
        │  src/donnees.py : telecharger_si_absent(), lire_resultats()
        ▼
DataFrame brut (30 903 lignes, 212 colonnes)       ← @st.cache_data (src/ui/chargement.py)
        │  src/population.py : population_travail()
        ▼
Population de référence : France, salariés et indépendants (661)   ← @st.cache_data
        │  src/ui/filtres.py : filtres_communs() → population.appliquer_filtres()
        ▼
Sous-population filtrée
        │  src/analyses.py : repartition(), mediane_par_groupe(), ...
        ▼
Tableaux de résultats → graphiques Plotly dans app.py et pages/
        │  src/ui/affichage.py : legende_population()
        ▼
Légende « Population · Année · n répondants » sous chaque figure
```

## Fonctionnalités et fichiers

| Fonctionnalité | Fichier | Fonctions |
|---|---|---|
| Téléchargement et lecture des CSV | `src/donnees.py` | `telecharger_si_absent`, `lire_resultats`, `lire_schema` |
| Définition de la population | `src/population.py` | `population_travail`, `decrire_population`, `effectif_question`, `appliquer_filtres` |
| Calculs réutilisables | `src/analyses.py` | `repartition`, `part_teletravail_ou_hybride`, `remuneration_valide`, `mediane_remuneration`, `satisfaction_moyenne`, `mediane_par_groupe` |
| Constantes et règles métier | `src/constantes.py` | seuils, libellés, ordres, bornes de rémunération |
| Cache | `src/ui/chargement.py` | `charger_resultats`, `charger_population_travail` |
| Affichage de la population | `src/ui/affichage.py` | `legende_population`, `avertissement_echantillon`, `alerte_petit_effectif` |
| Filtres et session | `src/ui/filtres.py` | `filtres_communs` |
| Tableau de bord principal | `app.py` | message, trois indicateurs, deux graphiques |
| Axe 1 à 5 | `pages/1_…` à `pages/5_…` | une page par membre |

## Cache et session

- **Mis en cache (`@st.cache_data`)** : lecture du CSV complet, population de référence (France, actifs).
- **Gardé en session (`st.session_state`)** : valeurs des filtres de la barre latérale, une clé par page (`accueil_age`, `axe1_taille`, …) pour que chaque axe garde ses propres choix.
- **Jamais en cache** : résultats filtrés et agrégats, recalculés à chaque interaction (le volume est de quelques centaines de lignes).

## Règles métier

- **Population** : pays = France, `Employment` ∈ {Employed, Independent contractor, freelancer, or self-employed}.
- **Rémunération** : `ConvertedCompYearly` conservée entre 10 000 et 400 000 USD (valeurs aberrantes écartées, bornes dans `constantes.py`).
- **Seuil de fiabilité** : 30 réponses minimum pour afficher une médiane ou une moyenne.
- **Part (%)** : toujours calculée sur les répondants à la question, jamais sur toute la population.

## Conventions

- Une branche par axe (`axe-1` à `axe-5`), fusionnée dans `main` par pull request.
- Une page = un axe = un membre ; les calculs ajoutés vont dans `src/analyses.py` ou un module dédié `src/analyses_axeN.py`, jamais dans la page.
- Chaque graphique est suivi de `legende_population(...)`.
