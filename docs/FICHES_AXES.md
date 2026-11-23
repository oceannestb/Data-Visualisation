# Fiches d'axe

Population de référence : développeurs en activité en France (salariés et indépendants), enquête 2026, **661 répondants**. Les effectifs ci-dessous sont ceux de cette population, avant filtres.

## Règles communes

1. Sous chaque graphique, appeler `legende_population(df, effectif_reponses, libelles_filtres)`.
2. Aucun calcul dans les pages : les fonctions vont dans `src/analyses_axeN.py` (sans Streamlit), la page ne fait qu'appeler et afficher.
3. Pourcentages calculés sur les répondants à la question, jamais sur les 661.
4. Sous 30 réponses : masquer le résultat ou afficher `alerte_petit_effectif`.
5. Jamais « les développeurs français pensent… » : écrire « parmi les répondants de l'enquête… ».
6. Un commit = une idée, message au présent. Branche `axe-N`, pull request vers `main`, relue par un autre membre.
7. Chaque choix de nettoyage ou de regroupement est écrit dans `ARCHITECTURE.md` (section « Règles métier »).

Gabarit d'une fonction d'axe :

```python
from src.analyses import repartition

def repartition_par_tranche(df, colonne_groupe, colonne_valeur):
    base = df[[colonne_groupe, colonne_valeur]].dropna()
    return repartition(base, colonne_valeur)
```

Gabarit d'une page : charger la population, appliquer `filtres_communs`, appeler la fonction d'axe, tracer avec Plotly, afficher `legende_population`.

---

## Axe 1 — Modalités de travail (Mateo, branche `axe-1`)

**Question pour Numeum :** quel mode de travail les développeurs ont-ils, et selon quels profils ?

| Colonne | Réponses | Rôle |
|---|---|---|
| `WorkSetting` | 660 | variable centrale (5 modalités) |
| `Age` | 661 | croisement |
| `OrgSize` | 660 | croisement |
| `Industry` | 654 | croisement (23 modalités) |
| `ICorPM` | 656 | croisement |
| `Role` | 661 | croisement (36 modalités) |

**Analyses à faire**
- Répartition des modes de travail, avec un choix « 5 modalités » ou « 3 groupes » (présentiel, hybride, télétravail).
- Selon la taille d'entreprise.
- Selon le secteur (garder les secteurs à 30 réponses ou plus, le reste en « Autres »).
- Selon le rôle et l'âge.

**Pièges**
- Libellés anglais : utiliser `LIBELLES_MODE_TRAVAIL` dans `src/constantes.py`.
- `Industry` et `Role` ont trop de modalités : regrouper et le documenter.
- `OrgSize` contient « I don't know » (4) : l'exclure.
- `Age` : « Under 18 » (2), « 65+ » (2) et « Prefer not to say » (1) sont trop petits, les regrouper ou les masquer.

---

## Axe 2 — Satisfaction (Océanne, branche `axe-2`)

**Question pour Numeum :** qu'est-ce qui fait varier la satisfaction, et qu'est-ce qui facilite ou complique le travail ?

| Colonne | Réponses | Rôle |
|---|---|---|
| `JobSat` | 659 | échelle de 0 à 10 (moyenne 6,9, médiane 7) |
| `JobEase` | 658 | facteur qui facilite (choix unique) |
| `JobDifficulty` | 656 | facteur qui complique (choix unique) |
| `JobSatComplacent` | 311 | cause de la routine (question conditionnelle) |
| `WorkSetting`, `OrgSize`, `ICorPM` | 656 à 660 | croisements |

**Analyses à faire**
- Distribution de `JobSat` (pas seulement la moyenne).
- Satisfaction selon le mode de travail, la taille d'entreprise et le statut contributeur ou manager.
- Top des facteurs qui facilitent et qui compliquent, puis lien avec la satisfaction.

**Pièges**
- `JobEase` : la réponse la plus fréquente est « Nothing has made my job easier » (160), c'est un résultat à montrer, pas à retirer.
- `JobDifficulty` : « Not enough time… » et « Unclear priorities… » sont à égalité (112 chacun).
- `JobSatComplacent` n'a que 311 réponses car la question est conditionnelle : écrire la population.
- Corrélation n'est pas causalité : formuler en « les répondants qui… ont une satisfaction moyenne de… ».

---

## Axe 3 — Rémunération (Blandine, branche `axe-3`)

**Question pour Numeum :** comment la rémunération déclarée varie-t-elle selon le profil ?

| Colonne | Réponses | Rôle |
|---|---|---|
| `ConvertedCompYearly` | 533 (523 valides) | rémunération annuelle en USD |
| `WorkExp` | 656 | expérience professionnelle (médiane 12 ans) |
| `Role` | 661 | croisement |
| `OrgSize` | 660 | croisement |
| `WorkSetting` | 660 | croisement |
| `Employment` | 661 | 473 salariés, 60 indépendants avec rémunération |

**Analyses à faire**
- Distribution et quartiles (25 %, 50 %, 75 %).
- Médiane par tranche d'expérience (0-2, 3-5, 6-10, 11-20, plus de 20 ans).
- Médiane par rôle, taille d'entreprise et mode de travail, avec `mediane_par_groupe`.

**Pièges**
- Toujours la médiane, pas la moyenne.
- 10 valeurs hors bornes (10 000 à 400 000 USD) sont déjà écartées par `remuneration_valide`.
- Les indépendants (60) ne déclarent pas un salaire comparable : proposer un filtre « statut », avec salariés par défaut.
- Les montants sont en USD convertis par Stack Overflow : le dire, sans convertir en euros avec un taux inventé.
- Chaque croisement fait tomber les effectifs : tenir compte du seuil de 30.
- Ces chiffres sont des déclarations de volontaires, pas des salaires du marché.

---

## Axe 4 — Parcours et profils (Martin, branche `axe-4`)

**Question pour Numeum :** qui sont les développeurs en activité (formation, expérience, rôle) ?

| Colonne | Réponses | Rôle |
|---|---|---|
| `Education` | 660 | niveau de diplôme (Master : 419) |
| `WorkExp` | 656 | années d'expérience professionnelle |
| `YearsCode` | 658 | années de pratique du code (études comprises) |
| `ICorPM` | 656 | 342 contributeurs, 185 seniors, 103 mixte, 26 managers |
| `Role` | 661 | 36 modalités |
| `Age` | 661 | croisement |

**Analyses à faire**
- Profil type : âge, expérience, diplôme.
- Répartition des rôles (10 premiers, le reste en « Autres »).
- Statut contributeur ou manager selon l'expérience.
- Niveau de diplôme selon l'âge.

**Pièges**
- `WorkExp` (expérience professionnelle) n'est pas `YearsCode` (pratique du code, études comprises) : bien nommer chaque axe.
- « People manager » n'a que 26 réponses : fusionner avec « Both… » (129 au total) et l'écrire.
- 36 rôles : regrouper et documenter le regroupement.
- Population très diplômée (Master : 419 sur 660) : à dire clairement pour ne pas généraliser.

---

## Axe 5 — IA au travail (Gab, branche `axe-5`)

**Question pour Numeum :** comment les développeurs utilisent-ils l'IA au travail, et comment s'y positionnent-ils ?

| Colonne | Réponses | Rôle |
|---|---|---|
| `AISelect` | 535 | usage de l'IA (choix multiples séparés par `;`) |
| `AIUse` | 490 | usage dans l'organisation |
| `AISentiment` | 416 | attitude |
| `AITrust` | 412 | confiance |
| `AIComplex` | 412 | qualité sur les tâches complexes |
| `AIToolCount` | 358 | nombre d'outils par semaine |
| `AIFreq_*` | environ 335 | fréquence d'usage (utilisateurs seulement) |
| `AICost` | 30 | à éviter |

**Analyses à faire**
- Part d'utilisateurs de l'IA et types d'outils utilisés.
- Attitude et confiance selon l'âge et l'expérience.
- Lien entre usage de l'IA et satisfaction (`JobSat`).

**Pièges**
- `AISelect` : découper les valeurs sur `;` avant de compter.
- 3 répondants cochent « I don't use AI tools » avec un autre usage : choisir une règle et l'écrire.
- Les `AIFreq_*` ne concernent que les utilisateurs : écrire cette population.
- `AICost` : trop peu de réponses (30).
- Pourcentage d'utilisateurs calculé sur les répondants à `AISelect` (535), pas sur 661.
