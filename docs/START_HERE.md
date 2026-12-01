# Start here (read this first, 5 minutes)

## The project in 30 seconds
- **Course:** Data vizu. Defence on **Wednesday 2 December 2026**: 5 min demo + 15 min questions. Everyone must be able to explain the whole app, and the teacher may ask for a live change.
- **Data:** Stack Overflow Developer Survey 2026 (volunteers, not representative).
- **Question:** Why are developers in France more reluctant about AI than their international peers, and what should be done to roll out coding assistants?
- **Client:** head of engineering of a Paris scale-up (~200 developers).
- **Message of the dashboard:** French developers are more reluctant but trust the output as much when it is easy to verify; train first, make the tooling official, then answer the concerns that stand out in France (a plan to test, not a proven effect).
- **Method:** every chart compares **France** with the **rest of the world** (or the rest of Western Europe, chosen in the sidebar).

## Who does what
| Axis | Owner | Branch | Page | Main question |
|---|---|---|---|---|
| 1 Organization | Mateo | `axis-1` | `pages/1_Organization.py` | How do companies organize AI tools? |
| 2 Training | Oceanne | `axis-2` | `pages/2_Training.py` | Are French developers less trained on AI? |
| 3 Delegation | Blandine | `axis-3` | `pages/3_Delegation.py` | Which tasks do they give to AI? |
| 4 Barriers | Martin | `axis-4` | `pages/4_Barriers.py` | Why do they avoid AI (declared reasons)? |
| 5 Attitude and trust | Gabriel | `axis-5` | `pages/5_Attitude_and_Trust.py` | Attitude and trust level |

Details per axis (columns, pitfalls): `docs/AXIS_SHEETS.md`. Axis 5 is the finished example: copy its structure.

## Your steps
1. `git checkout main` then `git pull`.
2. Create your branch: `git checkout -b axis-N` (if it already exists: `git checkout axis-N` then `git merge main`).
3. Run the app (see README) and open your page.
4. Improve your page: add filters, a second view, and one sentence of reading under each chart ("what it tells the client").
5. Put calculations in `src/analyses_axisN.py` (no Streamlit inside), the display in your page. Add 2 or 3 tests in `tests/test_axisN.py`.
6. `python -m pytest tests` must pass.
7. Commit often with clear messages, push, open a pull request to `main`. Gabriel merges.

## Rules the grading checks
- Under every figure: population, year, number of respondents (`population_caption`). Already done by `show_comparison`.
- Groups under 30 responses are hidden. Never show a percentage without its n.
- Say "declared reasons", never "causes".
- Do not commit data (`data/` is ignored). Do not force-push. One person per file where possible.
- Everyone's Git history is graded individually: commit your own work yourself.

## Using Claude on your axis
Paste this to your Claude:
> We work on the repo oceannestb/Data-Visualisation. Read docs/START_HERE.md, ARCHITECTURE.md and docs/AXIS_SHEETS.md. I own axis N. Improve my page on branch axis-N following the rules, then explain what you changed so I can defend it orally.

## Before Wednesday
- Know the full flow: CSV → `src/data.py` → cached loaders (`src/ui/loading.py`) → `comparison_frame` → analyses → page. Cache: `@st.cache_data`; filters kept in `st.session_state` through widget keys.
- Be ready for a live change request (new filter, new chart, different threshold).
