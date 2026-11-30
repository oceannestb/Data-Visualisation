import pandas as pd
import pytest

from src.analyses_axis3 import (
    REFUSE,
    delegation_base,
    delegation_breadth,
    harmonised_current_use,
    task_gaps,
    task_shares,
    task_status_profile,
    tool_count_bands,
)

CODE = "Generating code in a familiar area"
TESTS = "Writing or improving tests"
EMAILS = "Writing emails, messages, summaries, or other communication"


def _frame(n=50):
    rows = []
    for group in ["France", "Rest of the world"]:
        for i in range(n):
            rows.append(
                {
                    "Group": group,
                    "AISelect": "AI coding assistants or coding agents",
                    "AIWorkCurrentlyUse": f"{CODE};{TESTS}" if i % 2 else CODE,
                    "AIWorkExpectMore": None,
                    "AIWorkExpectLess": None,
                    "AIWorkDoNotPlanToUse": EMAILS if group == "France" else None,
                    "AIWorkNotInWorkflow": None,
                    "AIToolCount": 2 if i % 2 else 1e15,
                }
            )
        rows.append({"Group": group, "AISelect": "I don’t use AI tools"})
        rows.append({"Group": group, "AISelect": None})
    return pd.DataFrame(rows)


def test_base_is_matrix_respondents_unless_non_users_included():
    df = _frame()
    assert len(delegation_base(df)) == 100
    assert len(delegation_base(df, include_non_users=True)) == 102


def test_shares_use_group_base_and_keep_zero_tasks():
    shares = task_shares(_frame()).set_index(["Group", "task"])
    assert shares.loc[("France", CODE), "share"] == pytest.approx(100)
    assert shares.loc[("France", TESTS), "share"] == pytest.approx(50)
    assert shares.loc[("France", EMAILS), "count"] == 0


def test_non_users_lower_the_share():
    shares = task_shares(_frame(), include_non_users=True).set_index(["Group", "task"])
    assert shares.loc[("France", CODE), "share"] == pytest.approx(50 / 51 * 100)


def test_gap_and_margin():
    gaps = task_gaps(task_shares(_frame(), status=REFUSE)).set_index("task")
    assert gaps.loc[EMAILS, "gap"] == pytest.approx(100)
    assert gaps.loc[EMAILS, "clear"]
    assert not gaps.loc[CODE, "clear"]


def test_small_groups_are_flagged():
    assert not task_shares(_frame(n=10))["reliable"].any()
    assert task_gaps(task_shares(_frame(n=10))).empty


def test_status_profile_and_breadth():
    profile = task_status_profile(_frame(), EMAILS).set_index(["Group", "status"])
    assert profile.loc[("France", REFUSE), "share"] == pytest.approx(100)
    breadth = delegation_breadth(_frame()).set_index(["Group", "band"])
    assert breadth.loc[("France", "1-3 tasks"), "share"] == pytest.approx(100)


def test_tool_count_drops_outliers():
    bands = tool_count_bands(_frame()).set_index(["Group", "band"])
    assert bands.loc[("France", "2"), "base"] == 25
    assert bands.loc[("France", "2"), "share"] == pytest.approx(100)


def _frame_2025(n=40):
    rows = []
    for group in ["France", "Rest of the world"]:
        for i in range(n):
            rows.append(
                {
                    "Group": group,
                    "AISelect": "Yes, I use AI tools daily",
                    "AIToolCurrently partially AI": "Documenting code" if i % 2 else None,
                    "AIToolCurrently mostly AI": "Creating or maintaining documentation;Testing code",
                    "AIToolPlan to partially use AI": None,
                    "AIToolPlan to mostly use AI": None,
                    "AIToolDon't plan to use AI for this task": "Writing code",
                }
            )
        rows.append({"Group": group, "AISelect": "No, and I don't plan to", "AIToolDon't plan to use AI for this task": "Writing code"})
    return pd.DataFrame(rows)


def test_harmonised_2025_counts_users_once_per_harmonised_task():
    result = harmonised_current_use(_frame_2025(), 2025).set_index(["Group", "task"])
    assert result.loc[("France", "Documentation"), "base"] == 40
    assert result.loc[("France", "Documentation"), "share"] == pytest.approx(100)
    assert result.loc[("France", "Writing code"), "share"] == 0


def test_harmonised_2026_merges_source_tasks():
    result = harmonised_current_use(_frame(), 2026).set_index(["Group", "task"])
    assert result.loc[("France", "Writing code"), "share"] == pytest.approx(100)
    assert result.loc[("France", "Testing"), "share"] == pytest.approx(50)
