import pandas as pd

from src import analyses_dashboard as board


def _frame(n=60):
    rows = []
    for group, avoid in [("France", "Moral or ethical concerns"), ("Rest of the world", "I do not avoid using AI at work or school")]:
        for i in range(n):
            rows.append(
                {
                    "Group": group,
                    "AISelect": "General-purpose AI chat tools" if i % 2 else "I don’t use AI tools",
                    "AIAvoid": avoid,
                    "LearnAI": "No" if i % 3 == 0 else "Yes, on my own",
                    "AISentiment": "Very favorable",
                    "AITrust": "I trust it when I can easily verify the output",
                    "AITry": "We use a few approved tools or models",
                }
            )
    return pd.DataFrame(rows)


def test_indicator_table_gap_and_reliability():
    table = board.indicator_table(_frame())
    assert table["reliable"].all()
    assert (table["gap"] == table["france"] - table["other"]).all()


def test_indicator_table_flags_small_groups():
    assert not board.indicator_table(_frame(n=10))["reliable"].any()


def test_lever_table_values():
    levers = board.lever_table(_frame()).set_index("lever")
    assert abs(levers.loc["Not trained on AI last year", "france"] - 100 / 3) < 1e-9
    assert levers.loc["Company uses approved tools", "france"] == 100.0


def test_top_reasons_excludes_non_avoiders():
    reasons, _ = board.top_reasons(_frame())
    assert list(reasons["AIAvoid"]) == ["Moral or ethical concerns"]
