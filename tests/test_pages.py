from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["app.py", "dashboard.py"] + [f"pages/{p.name}" for p in sorted((ROOT / "pages").glob("*.py"))]
DATA = ROOT / "data" / "survey_results_public.csv"


@pytest.mark.skipif(not DATA.exists(), reason="survey data not downloaded")
@pytest.mark.parametrize("page", PAGES)
def test_page_runs_without_error(page):
    app = AppTest.from_file(str(ROOT / page), default_timeout=120).run()
    assert not app.exception
