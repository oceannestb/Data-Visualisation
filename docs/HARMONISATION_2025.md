# Harmonisation 2025 ↔ 2026 (axis 3, delegation)

The only 2025 comparison of the app is the "2025 vs 2026" view of axis 3. It relies on the rules below, implemented in `src/analyses_axis3.py` (`HARMONISED_TASKS`, `harmonised_current_use`).

## Sources

| | 2025 | 2026 |
|---|---|---|
| File | `packages/archive/2025/results.csv` (downloaded on demand to `data/survey_results_2025.csv` by `src/data_2025.py`) | `survey_results_public.csv` |
| Question | `AITool`: "Which parts of your development workflow are you currently integrating into AI or using AI tools to accomplish or plan to use AI to accomplish over the next 3–5 years?" | `AIWork*`: "Which parts of your workflow are you currently integrating into AI or using AI agents to accomplish? Will they be more or less integrated over the next…" |
| Answer kept | "Currently partially AI" **or** "Currently mostly AI" | "Currently use AI or AI agents for this" |

The future-oriented answers are **not** compared: 2025 has "Don't plan to use AI for this task" while 2026 splits it into "Do not plan to" and "Not part of my workflow", and the horizons differ (3–5 years vs next year).

## Population

Same definition both years: `Employment` ∈ {Employed, Independent contractor, freelancer, or self-employed}, France vs rest of the world or the 15 Western European countries (`comparison_frame`, the country names are identical in both files). Age and company size filters use the same labels both years.

- **2026**: respondents to the workflow matrix. Only AI users were asked, so the base is AI users.
- **2025**: everyone was asked, including non-users. To match 2026, the base is restricted to respondents to the matrix whose `AISelect` starts with "Yes" (daily, weekly, monthly or infrequent users).

## Tasks

A respondent counts for a harmonised task if they chose **at least one** of its source tasks.

| Harmonised task | 2026 tasks | 2025 tasks |
|---|---|---|
| Writing code | Generating code in a familiar area; Generating code in an unfamiliar area | Writing code |
| Debugging | Debugging, troubleshooting, or refactoring code | Debugging or fixing code |
| Testing | Writing or improving tests | Testing code |
| Documentation | Writing documentation, comments, or knowledge base content | Documenting code; Creating or maintaining documentation |
| Learning a codebase | Understanding or onboarding to a new codebase | Learning about a codebase |
| Searching for answers | Answering straightforward technical questions; Answering complex or ambiguous technical questions | Search for answers |
| Code review | Reviewing code, pull requests, or design decisions | Committing and reviewing code |
| Deployment and monitoring | Deploying, operating, or troubleshooting production systems | Deployment and monitoring |
| Project planning | Writing tickets, requirements, plans, or project updates | Project planning |

Left out because they have no counterpart: 2025 "Learning new concepts or technologies", "Predictive analytics", "Generating content or synthetic data", "Other"; 2026 security, architecture, product/UX design, data and logs analysis, environments, internal knowledge search, communication, multimedia.

## How to read it

The wording, the task lists and the answer scale changed, so the **level** of a share is not strictly comparable from one year to the next (for example "Searching for answers" goes down because 2026 offers more specific knowledge tasks). The view therefore also shows the **gap France minus comparison group within each year**: a gap that keeps its sign in both years is a stable difference. Groups under 30 respondents are hidden, and both years are volunteer samples.
