# Framing (frozen decisions)

- **Source:** Stack Overflow Developer Survey 2026 (volunteer respondents, not representative).
- **Population:** working developers (Employment = employed or independent). France = 661 respondents.
- **Problem:** Why are developers in France more reluctant about AI than their international peers, and what should be done to roll out coding assistants?
- **Sponsor:** head of engineering of a Paris scale-up (~200 developers) deciding how to roll out AI coding assistants.
- **Main message:** French developers are more reluctant about AI than their peers abroad, yet they trust its output as much when it is easy to verify. The gap comes with less AI training and a different mix of declared reasons. Plan in three steps, to be tested with a pilot team: train first, make the tooling official (small gap, cheap step), then answer the concerns that stand out in France. These steps are hypotheses: the survey measures attitudes, not the effect of actions.
- **Comparison:** France vs "Rest of the world" or "Rest of Western Europe" (15 countries, France excluded: Germany, United Kingdom, Netherlands, Italy, Spain, Sweden, Switzerland, Belgium, Austria, Ireland, Denmark, Portugal, Norway, Finland, Luxembourg; list in `src/constants.py`). Neighbours with a similar labour market, used to check that the gap with the world is not due to a very different context. Selector in the sidebar. 2025 comparison only as an option in axis 3 (current use of AI per task), with the harmonisation written in `docs/HARMONISATION_2025.md`.
- **Rules:** shares are computed on respondents to each question; groups under 30 responses are hidden; reasons are declared reasons, not causes; apply filters one at a time because cells get small.
- **Verified gaps (working population, France vs rest of the world / rest of Western Europe):**
  - Use AI tools at work: 78% vs 87% / 86%.
  - Do not avoid AI: 26% vs 45% / 41%.
  - Trained on AI last year: 74% vs 84% / 80% (no training: 26.5% vs 16.4% / 20.3%).
  - Favorable attitude: 56% vs 64% / 61%.
  - Trust when output is easy to verify: 49% vs 49% / 49% (dashboard definition); trust in the first two answers of the question: 54% vs 55% for the rest of the world (axis 5 definition).
  - Company has approved tools: 49% vs 52% / 53%.
  - Reasons among those who avoid AI (n = 341 in France): environmental 27% vs 15% / 18%; privacy or security 15% vs 25% / 25%; losing skills or being replaced 30% vs 30% / 29%; moral or ethical 26% vs 26% / 25%.
  - Figures come from `analyses_dashboard.py` and `analyses_axis4.py`, run on the working population; they are recomputed in `notebooks/exploration.ipynb`.
