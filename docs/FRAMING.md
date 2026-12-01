# Framing (frozen decisions)

- **Source:** Stack Overflow Developer Survey 2026 (volunteer respondents, not representative).
- **Population:** working developers (Employment = employed or independent). France = 661 respondents.
- **Problem:** Why are developers in France more reluctant about AI than their international peers, and what should be done to roll out coding assistants?
- **Sponsor:** head of engineering of a Paris scale-up (~200 developers) deciding how to roll out AI coding assistants.
- **Main message:** French developers are more reluctant; address the declared reasons and the training gap before the rollout. Trust in AI output is the same as abroad and approved tools are only slightly less frequent in France.
- **Comparison:** France vs "Rest of the world" or "Rest of Western Europe" (15 countries, France excluded: Germany, United Kingdom, Netherlands, Italy, Spain, Sweden, Switzerland, Belgium, Austria, Ireland, Denmark, Portugal, Norway, Finland, Luxembourg; list in `src/constants.py`). Neighbours with a similar labour market, used to check that the gap with the world is not due to a very different context. Selector in the sidebar. 2025 comparison only as an option in axis 3 (current use of AI per task), with the harmonisation written in `docs/HARMONISATION_2025.md`.
- **Rules:** shares are computed on respondents to each question; groups under 30 responses are hidden; reasons are declared reasons, not causes; apply filters one at a time because cells get small.
- **Verified gaps (working population):** not-avoid-AI 26% FR vs 45% rest of world / 41% W. Europe; AI use 77% vs 86% W. Europe; environmental reason 19% vs 8% / 10%; trust is similar (~49%).
