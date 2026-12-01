# French developers and AI coding assistants

Streamlit app on the Stack Overflow Developer Survey 2026 (course "Data vizu").

**Problem:** Why are developers in France more reluctant about AI than their international peers, and what should be done to roll out coding assistants?
**Sponsor:** head of engineering of a Paris scale-up deciding how to roll out AI coding assistants.
**Population:** working developers (employed or independent), France vs rest of the world or the rest of Western Europe. Survey respondents are volunteers: results are not representative.

## Run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py
python -m streamlit run app.py
```

The data is downloaded into `data/` and never committed. The 2025 file (optional, axis 3 "2025 vs 2026" view) is downloaded the first time that view is opened.

## Pages

| Page | Axis |
|---|---|
| `app.py` | Navigation (entry point) |
| `dashboard.py` | Dashboard, one message |
| `1_Organization` | Organization of AI tools |
| `2_Training` | Training |
| `3_Delegation` | Delegation of tasks |
| `4_Barriers` | Barriers |
| `5_Attitude_and_Trust` | Attitude and trust |

Start with `docs/START_HERE.md`.

Tests: `python -m pytest tests`. See `ARCHITECTURE.md`, `docs/FRAMING.md`, `docs/AXIS_SHEETS.md`, `docs/WORK_PLAN.md`.
