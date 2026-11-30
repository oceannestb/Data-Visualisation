# Axis sheets

Each axis = one page in `pages/`, one branch `axis-N`, one owner. Reuse `show_comparison` (`src/ui/charts.py`) and put new analysis functions in `src/analyses_axisN.py` (no Streamlit inside).

| Axis | Page | Main column(s) | Question | Watch out |
|---|---|---|---|---|
| 1 | `1_Organization.py` | AITry, OrgSize | How do companies organize AI tools (approved tools, free choice)? | Cross with company size only with coarse groups |
| 2 | `2_Training.py` | LearnAI, LearnAIHow | Are French developers less trained on AI? | LearnAIHow is multi-select |
| 3 | `3_Delegation.py` | AIWork* (5 statuses), AIToolCount, 2025 AITool* | Which tasks do they delegate to AI? | Multi-select, separated by ";"; only AI users were asked; statuses overlap (current use and expect more); AIToolCount has absurd values (kept 0–30); 2025 only through `docs/HARMONISATION_2025.md` |
| 4 | `4_Barriers.py` | AIAvoid | Why do they avoid AI (declared reasons)? | Declared reasons, not causes |
| 5 | `5_Attitude_and_Trust.py` | AISentiment, AITrust | Attitude and trust level | AISelect uses a curly apostrophe: "I don’t use AI tools" |

Common rules: show n under every figure, hide groups under 30, say "declared reasons" not "causes".
