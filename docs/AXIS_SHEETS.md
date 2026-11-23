# Axis sheets

Reference population: working developers in France (employees and independents), 2026 survey, **661 respondents**. The counts below are those of this population, before filters.

## Common rules

1. Under each chart, call `population_caption(df, response_count, filter_labels)`.
2. No calculation in pages: functions go in `src/analyses_axisN.py` (no Streamlit); the page only calls and displays.
3. Percentages are computed on respondents to the question, never on the 661.
4. Under 30 responses: hide the result or display `small_sample_alert`.
5. Never write "French developers think…": write "among the survey respondents…".
6. One commit = one idea, message in the imperative. Branch `axis-N`, pull request to `main`, reviewed by another member.
7. Every cleaning or grouping choice is written in `ARCHITECTURE.md` (section "Business rules").

Template for an axis function:

```python
from src.analyses import distribution

def distribution_by_group(df, group_column, value_column):
    base = df[[group_column, value_column]].dropna()
    return distribution(base, value_column)
```

Template for a page: load the population, apply `common_filters`, call the axis function, plot with Plotly, display `population_caption`.

---

## Axis 1 — Work settings (Mateo, branch `axis-1`)

**Question for Numeum:** what work setting do developers have, and for which profiles?

| Column | Responses | Role |
|---|---|---|
| `WorkSetting` | 660 | central variable (5 options) |
| `Age` | 661 | cross-tab |
| `OrgSize` | 660 | cross-tab |
| `Industry` | 654 | cross-tab (23 options) |
| `ICorPM` | 656 | cross-tab |
| `Role` | 661 | cross-tab (36 options) |

**Analyses to do**
- Distribution of work settings, with a choice of "5 options" or "3 groups" (in person, hybrid, remote).
- By company size.
- By industry (keep industries with 30 or more responses, the rest as "Other").
- By role and age.

**Pitfalls**
- English labels: use `WORK_SETTING_LABELS` in `src/constants.py`.
- `Industry` and `Role` have too many options: group them and document it.
- `OrgSize` contains "I don't know" (4): exclude it.
- `Age`: "Under 18" (2), "65+" (2) and "Prefer not to say" (1) are too small, group or hide them.

---

## Axis 2 — Satisfaction (Océanne, branch `axis-2`)

**Question for Numeum:** what makes satisfaction vary, and what makes work easier or harder?

| Column | Responses | Role |
|---|---|---|
| `JobSat` | 659 | scale from 0 to 10 (mean 6.9, median 7) |
| `JobEase` | 658 | factor that makes work easier (single choice) |
| `JobDifficulty` | 656 | factor that makes work harder (single choice) |
| `JobSatComplacent` | 311 | cause of routine (conditional question) |
| `WorkSetting`, `OrgSize`, `ICorPM` | 656 to 660 | cross-tabs |

**Analyses to do**
- Distribution of `JobSat` (not only the mean).
- Satisfaction by work setting, company size and contributor or manager status.
- Top factors that make work easier and harder, then the link with satisfaction.

**Pitfalls**
- `JobEase`: the most frequent answer is "Nothing has made my job easier" (160), which is a result to show, not to remove.
- `JobDifficulty`: "Not enough time…" and "Unclear priorities…" are tied (112 each).
- `JobSatComplacent` has only 311 responses because the question is conditional: state the population.
- Correlation is not causation: phrase it as "respondents who… have an average satisfaction of…".

---

## Axis 3 — Compensation (Blandine, branch `axis-3`)

**Question for Numeum:** how does reported compensation vary by profile?

| Column | Responses | Role |
|---|---|---|
| `ConvertedCompYearly` | 533 (523 valid) | annual compensation in USD |
| `WorkExp` | 656 | professional experience (median 12 years) |
| `Role` | 661 | cross-tab |
| `OrgSize` | 660 | cross-tab |
| `WorkSetting` | 660 | cross-tab |
| `Employment` | 661 | 473 employees, 60 independents with compensation |

**Analyses to do**
- Distribution and quartiles (25%, 50%, 75%).
- Median by experience bracket (0-2, 3-5, 6-10, 11-20, over 20 years).
- Median by role, company size and work setting, with `median_by_group`.

**Pitfalls**
- Always the median, not the mean.
- 10 out-of-bounds values (10,000 to 400,000 USD) are already removed by `valid_compensation`.
- Independents (60) do not report a comparable salary: offer a "status" filter, with employees by default.
- Amounts are in USD converted by Stack Overflow: say so, without converting to euros with an invented rate.
- Each cross-tab lowers the counts: respect the threshold of 30.
- These figures are volunteers' declarations, not market salaries.

---

## Axis 4 — Backgrounds and profiles (Martin, branch `axis-4`)

**Question for Numeum:** who are the working developers (education, experience, role)?

| Column | Responses | Role |
|---|---|---|
| `Education` | 660 | degree level (Master's: 419) |
| `WorkExp` | 656 | years of professional experience |
| `YearsCode` | 658 | years of coding practice (including studies) |
| `ICorPM` | 656 | 342 contributors, 185 seniors, 103 mixed, 26 managers |
| `Role` | 661 | 36 options |
| `Age` | 661 | cross-tab |

**Analyses to do**
- Typical profile: age, experience, degree.
- Distribution of roles (top 10, the rest as "Other").
- Contributor or manager status by experience.
- Degree level by age.

**Pitfalls**
- `WorkExp` (professional experience) is not `YearsCode` (coding practice, including studies): name each axis carefully.
- "People manager" has only 26 responses: merge it with "Both…" (129 in total) and say so.
- 36 roles: group them and document the grouping.
- Highly educated population (Master's: 419 out of 660): state it clearly to avoid generalising.

---

## Axis 5 — AI at work (Gab, branch `axis-5`)

**Question for Numeum:** how do developers use AI at work, and how do they position themselves toward it?

| Column | Responses | Role |
|---|---|---|
| `AISelect` | 535 | AI usage (multiple choices separated by `;`) |
| `AIUse` | 490 | usage in the organisation |
| `AISentiment` | 416 | attitude |
| `AITrust` | 412 | trust |
| `AIComplex` | 412 | quality on complex tasks |
| `AIToolCount` | 358 | number of tools per week |
| `AIFreq_*` | about 335 | usage frequency (users only) |
| `AICost` | 30 | to avoid |

**Analyses to do**
- Share of AI users and types of tools used.
- Attitude and trust by age and experience.
- Link between AI usage and satisfaction (`JobSat`).

**Pitfalls**
- `AISelect`: split the values on `;` before counting.
- 3 respondents tick "I don't use AI tools" together with another usage: choose a rule and write it down.
- `AIFreq_*` only concern users: state this population.
- `AICost`: too few responses (30).
- Percentage of users computed on respondents to `AISelect` (535), not on 661.
