# Work plan (deadline: Wednesday, December 2, 2026)

## Framing

- Theme: Work
- Sponsor: Numeum
- Message: how can France attract and retain developers?

## Axes and owners

| Branch | Axis | Page | Main question | Owner |
|---|---|---|---|---|
| `axis-1` | Work settings | `pages/1_Work_Settings.py` | In person, hybrid or remote by age, company size, industry | Mateo |
| `axis-2` | Satisfaction | `pages/2_Satisfaction.py` | What makes satisfaction vary, and what makes work easier or harder | Océanne |
| `axis-3` | Compensation | `pages/3_Compensation.py` | Median by experience, role, company size, work setting | Blandine |
| `axis-4` | Backgrounds and profiles | `pages/4_Backgrounds_and_Profiles.py` | Education, experience, contributor or manager, roles | Martin |
| `axis-5` | AI at work | `pages/5_AI_at_Work.py` | AI usage, sentiment and trust by job | Gabriel |

## Schedule

| Days | Step | Who |
|---|---|---|
| Mon 23 – Tue 24 | Repository on GitHub, skeleton pushed to `main`, shared with the professor, everyone clones and runs the app | Gab, Oceanne |
| Tue 24 | Meeting: assign axes, dashboard mockup | Everyone |
| Wed 25 – Fri 27 | Exploration per axis in `notebooks/`, first version of each page | 1 per axis |
| Sat 28 – Mon 30 | Filters, views, population shown everywhere, pull requests | 1 per axis |
| Mon 30 – Tue Dec 1 | Merge into `main`, cross-review, README and architecture up to date, test from a fresh clone | Everyone |
| Tue Dec 1 | Presentation rehearsal: everyone explains the whole app | Everyone |
| Wed Dec 2 | Submission and presentation | Everyone |

Bonus: deploy on Streamlit Community Cloud, to attempt on Tuesday Dec 1 if everything is stable.

## Git rules

1. `main` is always runnable.
2. Work on your own `axis-N` branch, never directly on `main`.
3. Small commits, clear messages in the imperative ("Add role filter"), because the history is graded.
4. One pull request per axis, reviewed by at least one other member before merging.
5. Before each merge: `python -m pytest tests` and launch the app.

## Rigor reminders (grading scheme)

- Population displayed under each figure.
- No figure presented as "the share of all developers".
- Every member can explain the whole application, not only their axis.
