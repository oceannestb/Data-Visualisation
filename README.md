# Développeurs en France : attirer et retenir (Stack Overflow Developer Survey 2026)

Application Streamlit d'analyse pour **Numeum**, le syndicat professionnel du numérique français.
Projet final Data vizu, groupe de 5 : Gabriel, Mateo, Oceanne, Blandine, Martin.

## Message du tableau de bord

Ce qui compte pour les développeurs en activité en France : mode de travail, satisfaction, rémunération, parcours et IA.

## Population et limites

- Population de référence : développeurs en activité (salariés et indépendants) déclarant la France comme pays, enquête 2026, **661 répondants**.
- Les répondants sont des volontaires ayant répondu à une enquête en ligne : aucune part affichée ne représente la part de l'ensemble des développeurs.
- Chaque figure indique sa population : qui, quelle année, combien de répondants. Sous 30 réponses, le résultat est masqué ou signalé.
- Les données 2025 ne sont pas utilisées : aucune comparaison entre années, donc pas de harmonisation à documenter.

## Lancer l'application depuis un clone neuf

```bash
git clone <url-du-depot>
cd <nom-du-depot>
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/telecharger_donnees.py
streamlit run app.py
```

Sous Windows, activer l'environnement avec `.venv\Scripts\activate`.

Le téléchargement récupère environ 120 Mo depuis le dépôt officiel de Stack Overflow. Les données ne sont jamais versionnées (`data/` est ignoré par Git). Si le fichier est absent, l'application le télécharge au premier lancement.

## Tests

```bash
python -m pytest tests
```

## Structure

Voir [ARCHITECTURE.md](ARCHITECTURE.md) et [docs/PLAN_TRAVAIL.md](docs/PLAN_TRAVAIL.md).
