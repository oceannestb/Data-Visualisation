import pandas as pd

from src.analyses_axis2 import multi_select_share, share_by_group


def make_frame():
    return pd.DataFrame(
        {
            "group": ["France"] * 40 + ["World"] * 40 + ["Small"] * 5,
            "LearnAI": ["Yes"] * 10 + ["No"] * 30 + ["Yes"] * 20 + ["No"] * 20 + ["Yes"] * 5,
        }
    )


def test_share_is_computed_on_respondents():
    out = share_by_group(make_frame(), "LearnAI")
    row = out[(out["group"] == "France") & (out["LearnAI"] == "Yes")].iloc[0]
    assert row["share"] == 25.0
    assert row["n"] == 40


def test_groups_under_30_are_hidden():
    out = share_by_group(make_frame(), "LearnAI")
    assert "Small" not in set(out["group"])


def test_multi_select_counts_each_respondent_once_per_option():
    df = pd.DataFrame(
        {"group": ["France"] * 30, "LearnAIHow": ["A;B"] * 15 + ["A"] * 15}
    )
    out = multi_select_share(df, "LearnAIHow")
    shares = out.set_index("LearnAIHow")["share"]
    assert shares["A"] == 100.0
    assert shares["B"] == 50.0
    