# Technical architecture

## Principle

The analysis is separate from the interface. The `src/` folder (excluding `src/ui/`) contains no Streamlit calls: it can be tested on its own. Only `app.py`, `pages/` and `src/ui/` use Streamlit.

## Data flow

```
survey_results_public.csv (GitHub, Git LFS, not versioned)
        │  src/data.py: download_if_missing(), read_results()
        ▼
Raw DataFrame (30,903 rows, 212 columns)            ← @st.cache_data (src/ui/loading.py)
        │  src/population.py: working_population()
        ▼
Reference population: France, employees and independents (661)   ← @st.cache_data
        │  src/ui/filters.py: common_filters() → population.apply_filters()
        ▼
Filtered sub-population
        │  src/analyses.py: distribution(), median_by_group(), ...
        ▼
Result tables → Plotly charts in app.py and pages/
        │  src/ui/display.py: population_caption()
        ▼
Caption "Population · Year · n respondents" under each figure
```

## Features and files

| Feature | File | Functions |
|---|---|---|
| CSV download and reading | `src/data.py` | `download_if_missing`, `read_results`, `read_schema` |
| Population definition | `src/population.py` | `working_population`, `describe_population`, `question_count`, `apply_filters` |
| Reusable calculations | `src/analyses.py` | `distribution`, `remote_or_hybrid_share`, `valid_compensation`, `median_compensation`, `mean_satisfaction`, `median_by_group` |
| Constants and business rules | `src/constants.py` | thresholds, labels, orderings, compensation bounds |
| Cache | `src/ui/loading.py` | `load_results`, `load_working_population` |
| Population display | `src/ui/display.py` | `population_caption`, `sample_warning`, `small_sample_alert` |
| Filters and session | `src/ui/filters.py` | `common_filters` |
| Main dashboard | `app.py` | message, three indicators, two charts |
| Axes 1 to 5 | `pages/1_…` to `pages/5_…` | one page per member |

## Cache and session

- **Cached (`@st.cache_data`)**: reading the full CSV, the reference population (France, working).
- **Kept in session (`st.session_state`)**: sidebar filter values, one key per page (`home_age`, `axis1_size`, …) so that each axis keeps its own choices.
- **Never cached**: filtered results and aggregates, recomputed on every interaction (the volume is a few hundred rows).

## Business rules

- **Population**: country = France, `Employment` ∈ {Employed, Independent contractor, freelancer, or self-employed}.
- **Compensation**: `ConvertedCompYearly` kept between 10,000 and 400,000 USD (outliers removed, bounds in `constants.py`).
- **Reliability threshold**: at least 30 responses to display a median or a mean.
- **Share (%)**: always computed on respondents to the question, never on the whole population.

## Conventions

- One branch per axis (`axis-1` to `axis-5`), merged into `main` through a pull request.
- One page = one axis = one member; added calculations go in `src/analyses.py` or a dedicated `src/analyses_axisN.py` module, never in the page.
- Every chart is followed by `population_caption(...)`.
