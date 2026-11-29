# Project guide for Claude

Streamlit app on the Stack Overflow Developer Survey 2026: why French developers are more reluctant about AI than their international peers. Read `docs/START_HERE.md`, `ARCHITECTURE.md`, `docs/AXIS_SHEETS.md` first.

- Code and comments in English, no comments in code.
- Pure analysis in `src/` (no Streamlit), display in `src/ui/` and `pages/`.
- Every figure shows population, year and n (`population_caption`); hide groups under 30 responses.
- One branch per axis (`axis-N`), pull request to `main`, never force-push, never commit `data/`.
- Explain changes simply: the owner must defend the code orally.
