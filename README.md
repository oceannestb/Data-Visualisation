# French developers and AI coding assistants

Streamlit app on the Stack Overflow Developer Survey 2026 (course "Data vizu").

**Problem:** Why are developers in France more reluctant about AI than their international peers, and what should be done to roll out coding assistants?
**Sponsor:** head of engineering of a Paris scale-up (about 200 developers) deciding how to roll out AI coding assistants.
**Population:** working developers (employed or independent), France vs rest of the world or the rest of Western Europe. Survey respondents are volunteers: results are not representative.

## Run from a fresh clone

Requirements: Python 3.10 or newer (tested with 3.13) and Git.

Windows (PowerShell):

```
git clone https://github.com/oceannestb/Data-Visualisation.git
cd Data-Visualisation
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py
python -m streamlit run app.py
```

macOS or Linux:

```
git clone https://github.com/oceannestb/Data-Visualisation.git
cd Data-Visualisation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_data.py
python -m streamlit run app.py
```

The app opens at http://localhost:8501.

The data is never committed: `scripts/download_data.py` downloads the 2026 survey (about 120 MB) into `data/`. The app also downloads it by itself on first start if the folder is empty. The 2025 file (about 140 MB, optional "2025 vs 2026" view of axis 3) is downloaded the first time that view is opened.

## Tests and notebooks

```
python -m pytest tests
```

The exploration notebooks are in `notebooks/`: `exploration.ipynb` (dashboard and axes 1, 2, 4, 5) and `axis3_delegation.ipynb` (axis 3). To open them: `pip install jupyter`, then `jupyter notebook notebooks`.

## Pages

| Page | Axis |
|---|---|
| `app.py` | Navigation (entry point) |
| `dashboard.py` | Dashboard, one message and a plan in three steps |
| `1_Organization` | Organization of AI tools |
| `2_Training` | Training |
| `3_Delegation` | Delegation of tasks |
| `4_Barriers` | Barriers |
| `5_Attitude_and_Trust` | Attitude and trust |

## Documentation

- `docs/START_HERE.md`: read first (project in 30 seconds, who does what, rules).
- `ARCHITECTURE.md`: technical architecture (data flow, cache, files).
- `docs/FRAMING.md`: frozen decisions and verified figures.
- `docs/AXIS_SHEETS.md`: one sheet per axis.
- `docs/HARMONISATION_2025.md`: how 2025 answers are aligned with 2026.
- `docs/WORK_PLAN.md`: work plan.
