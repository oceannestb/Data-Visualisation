# Developers in France: attracting and retaining talent (Stack Overflow Developer Survey 2026)

Streamlit analysis app for **Numeum**, the French digital industry trade association.
Data Visualisation final project, team of 5: Gabriel, Mateo, Oceanne, Blandine, Martin.

## Dashboard message

What matters to working developers in France: work setting, satisfaction, compensation, career paths and AI.

## Population and limits

- Reference population: working developers (employees and independents) who report France as their country, 2026 survey, **661 respondents**.
- Respondents are volunteers who answered an online survey: no displayed share represents the share of all developers.
- Each figure states its population: who, which year, how many respondents. Below 30 responses, the result is hidden or flagged.
- 2025 data is not used: there is no comparison across years, so no harmonisation to document.

## Analysis axes and owners

| Axis | Page | Owner | Branch |
|---|---|---|---|
| 1. Work settings | `pages/1_Work_Settings.py` | Mateo | `axis-1` |
| 2. Satisfaction | `pages/2_Satisfaction.py` | Océanne | `axis-2` |
| 3. Compensation | `pages/3_Compensation.py` | Blandine | `axis-3` |
| 4. Backgrounds and profiles | `pages/4_Backgrounds_and_Profiles.py` | Martin | `axis-4` |
| 5. AI at work | `pages/5_AI_at_Work.py` | Gabriel | `axis-5` |

The details of each axis (columns, analyses, pitfalls) are in [docs/AXIS_SHEETS.md](docs/AXIS_SHEETS.md).

## Run the app from a fresh clone

```bash
git clone https://github.com/oceannestb/Data-Visualisation.git
cd Data-Visualisation
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_data.py
streamlit run app.py
```

On Windows, activate the environment with `.venv\Scripts\activate`.

The download fetches about 120 MB from the official Stack Overflow repository. The data is never versioned (`data/` is ignored by Git). If the file is missing, the app downloads it on first launch.

## Tests

```bash
python -m pytest tests
```

## Structure

See [ARCHITECTURE.md](ARCHITECTURE.md), [docs/WORK_PLAN.md](docs/WORK_PLAN.md) and [docs/AXIS_SHEETS.md](docs/AXIS_SHEETS.md).
