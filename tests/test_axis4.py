import pandas as pd

from src.analyses_axis4 import avoidance_by_segment, avoidance_share, reason_gap, reasons_among_avoiders

NO = "I do not avoid using AI at work or school"
ENV = "Environmental concerns"
PRIV = "Issues with privacy or security"


def _frame(n=60):
    rows = []
    for group, reason in [("France", ENV), ("Rest of the world", PRIV)]:
        for i in range(n):
            rows.append(
                {
                    "Group": group,
                    "AIAvoid": NO if i % 3 == 0 else reason,
                    "Age": "25-34 years old" if i % 2 else "45-54 years old",
                    "OrgSize": "20 to 99 employees",
                    "ICorPM": "People manager" if i % 5 == 0 else "Individual contributor",
                    "WorkExp": str(i % 30),
                }
            )
    return pd.DataFrame(rows)


def test_avoidance_share():
    result = avoidance_share(_frame()).set_index("Group")
    assert round(result.loc["France", "share"]) == 67
    assert result["reliable"].all()


def test_reasons_exclude_non_avoiders_and_sum_to_100():
    result = reasons_among_avoiders(_frame())
    assert "I do not avoid using AI at work or school" not in set(result["Reason"])
    totals = result.groupby("Group")["share"].sum()
    assert all(abs(t - 100) < 1e-9 for t in totals)


def test_reason_gap_sign():
    gap = reason_gap(_frame()).set_index("Reason")
    assert gap.loc["Environmental concerns", "gap"] == 100
    assert gap.loc["Privacy or security", "gap"] == -100


def test_small_segments_flagged():
    result = avoidance_by_segment(_frame(n=20), "Role")
    assert not result["reliable"].any()
