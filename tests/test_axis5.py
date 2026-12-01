import pandas as pd

from src.analyses_axis5 import favorable_share_by_segment, trust_by_attitude


def _frame(n=80):
    rows = []
    for group in ["France", "Rest of the world"]:
        for i in range(n):
            rows.append(
                {
                    "Group": group,
                    "Age": "25-34 years old" if i % 2 else "45-54 years old",
                    "OrgSize": "20 to 99 employees",
                    "AISentiment": "Very favorable" if i % 4 == 0 else "Very unfavorable",
                    "AITrust": "I trust it when I can easily verify the output" if i % 2 else "I do not trust it for most work tasks",
                }
            )
    return pd.DataFrame(rows)


def test_favorable_share_by_segment():
    result = favorable_share_by_segment(_frame(), "Age")
    assert set(result["segment"]) == {"Under 35", "35 and over"}
    assert result["reliable"].all()
    assert result["share"].between(0, 100).all()


def test_small_cells_flagged():
    result = favorable_share_by_segment(_frame(n=10), "Company size")
    assert not result["reliable"].any()


def test_trust_by_attitude_groups():
    result = trust_by_attitude(_frame())
    assert set(result["attitude"]) == {"Favorable", "Unfavorable"}


def test_group_rates_and_gap():
    from src.analyses_axis5 import (
        SENTIMENT_ORDER,
        category_gap,
        favorable_by_group,
        group_value,
        no_trust_by_group,
        trusting_by_group,
        unfavorable_by_group,
    )

    frame = _frame()
    favorable = favorable_by_group(frame)
    assert group_value(favorable, "France") == 25.0
    assert group_value(unfavorable_by_group(frame), "France") == 75.0
    assert group_value(trusting_by_group(frame), "Rest of the world") == 50.0
    assert group_value(no_trust_by_group(frame), "Rest of the world") == 50.0
    gap = category_gap(frame, "AISentiment", SENTIMENT_ORDER)
    assert set(gap["category"]) == {"Very favorable", "Very unfavorable"}
    assert (gap["gap"].abs() < 1e-9).all()


def test_category_gap_empty_without_both_groups():
    from src.analyses_axis5 import SENTIMENT_ORDER, category_gap

    frame = _frame()
    assert category_gap(frame[frame["Group"] == "France"], "AISentiment", SENTIMENT_ORDER).empty
