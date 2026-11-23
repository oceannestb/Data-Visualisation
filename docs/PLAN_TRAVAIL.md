# Plan de travail (échéance : mercredi 2 décembre 2026)

## Cadrage

- Thème : Travail
- Sponsor : Numeum
- Message : comment attirer et retenir les développeurs en France ?

## Axes et responsables

| Branche | Axe | Page | Question principale | Responsable |
|---|---|---|---|---|
| `axe-1` | Modalités de travail | `pages/1_Modalites_de_travail.py` | Présentiel, hybride ou remote selon l'âge, la taille d'entreprise, le secteur | à attribuer |
| `axe-2` | Satisfaction | `pages/2_Satisfaction.py` | Qu'est-ce qui fait varier la satisfaction, et ce qui facilite ou complique le travail | à attribuer |
| `axe-3` | Rémunération | `pages/3_Remuneration.py` | Médiane selon l'expérience, le rôle, la taille d'entreprise, le mode de travail | à attribuer |
| `axe-4` | Parcours et profils | `pages/4_Parcours_et_profils.py` | Formation, expérience, contributeur ou manager, rôles | à attribuer |
| `axe-5` | IA au travail | `pages/5_IA_au_travail.py` | Usage, sentiment et confiance envers l'IA selon le métier | à attribuer |

## Calendrier

| Jours | Étape | Qui |
|---|---|---|
| Lun 23 – Mar 24 | Dépôt sur GitHub, squelette poussé sur `main`, partage avec le prof, tout le monde clone et lance l'app | Gab, Oceanne |
| Mar 24 | Réunion : attribution des axes, mockup du tableau de bord | Tous |
| Mer 25 – Ven 27 | Exploration par axe dans `notebooks/`, première version de chaque page | 1 par axe |
| Sam 28 – Lun 30 | Filtres, vues, population affichée partout, pull requests | 1 par axe |
| Lun 30 – Mar 1er | Fusion dans `main`, relecture croisée, README et architecture à jour, test depuis un clone neuf | Tous |
| Mar 1er | Répétition de la soutenance : chacun explique toute l'app | Tous |
| Mer 2 | Rendu et soutenance | Tous |

Bonus : déploiement sur Streamlit Community Cloud, à tenter mardi 1er si tout est stable.

## Règles Git

1. `main` est toujours exécutable.
2. On travaille sur sa branche `axe-N`, jamais directement sur `main`.
3. Commits petits, messages clairs au présent (« Ajoute le filtre par rôle »), car l'historique est noté.
4. Une pull request par axe, relue par au moins un autre membre avant la fusion.
5. Avant chaque fusion : `python -m pytest tests` et lancement de l'app.

## Rappels de rigueur (barème)

- Population affichée sous chaque figure.
- Aucun chiffre présenté comme « la part de tous les développeurs ».
- Chaque membre sait expliquer toute l'application, pas seulement son axe.
