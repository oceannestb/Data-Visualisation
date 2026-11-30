import pandas as pd

from src.analyses_axis1 import (
    APPROACH_LABELS,
    approved_share,
    approved_share_by_size,
    favorable_share_by_mode,
    with_approach,
)


def _frame(n=80):
    rows = []
    for group in ["France", "Rest of the world"]:
        for i in range(n):
            rows.append(
                {
                    "Group": group,
                    "OrgSize": "20 to 99 employees" if i % 2 else "1,000 to 4,999 employees",
                    "AITry": "We mostly use one approved tool or model" if i % 2 else "Different teams choose their own tools or models",
                    "AISentiment": "Very favorable" if i % 4 == 0 else "Neutral",
                }
            )
    return pd.DataFrame(rows)


def test_every_answer_has_a_label_and_mode():
    result = with_approach(pd.DataFrame({"AITry": list(APPROACH_LABELS)}))
    assert result["Approach"].notna().all()
    assert result["Mode"].notna().all()


def test_approved_share_by_size():
    result = approved_share_by_size(_frame())
    assert set(result["size"]) == {"Small (under 100)", "Large (1,000 and over)"}
    assert result["share"].isin([0, 100]).all()
    assert result["reliable"].all()


def test_small_cells_flagged_and_hidden():
    assert not favorable_share_by_mode(_frame(n=10))["reliable"].any()
    assert approved_share(_frame(n=10)).empty
