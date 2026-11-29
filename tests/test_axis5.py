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
