# =====================================================================
# FICHIER : tests/test_axis3.py
# =====================================================================
# Les tests automatiques de l'axe 3 (lancés avec : python -m pytest tests).
# Principe : on fabrique un PETIT tableau inventé dont on connaît la bonne
# réponse à l'avance, on lance mes fonctions dessus, et "assert" vérifie
# que le résultat est bien celui attendu. Si un calcul est faux, le test échoue.
# pytest.approx : compare deux nombres à virgule en tolérant les arrondis.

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

# Trois tâches utilisées dans les tests (raccourcis pour ne pas réécrire le texte).
CODE = "Generating code in a familiar area"
TESTS = "Writing or improving tests"
EMAILS = "Writing emails, messages, summaries, or other communication"


# _frame : fabrique le faux tableau 2026. Pour CHAQUE groupe (France et reste du monde) :
# - n utilisateurs d'IA (50 par défaut) :
#   * tous utilisent l'IA pour le CODE ; une personne sur deux (i impair) aussi pour les TESTS ;
#   * en France seulement, tous refusent l'IA pour les EMAILS ;
#   * nombre d'outils : 2 pour une personne sur deux, 10^15 (valeur absurde) pour l'autre moitié.
# - 1 non-utilisateur ("I don't use AI tools") ;
# - 1 personne qui n'a rien répondu.
# Donc on sait d'avance : CODE = 100 %, TESTS = 50 %, EMAILS refusés = 100 % en France, 0 % ailleurs.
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


# Test 1 : la base = les 100 répondants à la question (50 + 50).
# Avec l'option non-utilisateurs : 102 (on ajoute les 2 non-utilisateurs,
# mais PAS les 2 personnes qui n'ont rien répondu).
def test_base_is_matrix_respondents_unless_non_users_included():
    df = _frame()
    assert len(delegation_base(df)) == 100
    assert len(delegation_base(df, include_non_users=True)) == 102


# Test 2 : CODE = 100 %, TESTS = 50 %, et une tâche que personne n'utilise
# (EMAILS) reste dans le tableau avec 0 au lieu de disparaître.
def test_shares_use_group_base_and_keep_zero_tasks():
    shares = task_shares(_frame()).set_index(["Group", "task"])
    assert shares.loc[("France", CODE), "share"] == pytest.approx(100)
    assert shares.loc[("France", TESTS), "share"] == pytest.approx(50)
    assert shares.loc[("France", EMAILS), "count"] == 0


# Test 3 : en ajoutant 1 non-utilisateur à 50 personnes, CODE passe à 50/51 x 100 = 98 %.
def test_non_users_lower_the_share():
    shares = task_shares(_frame(), include_non_users=True).set_index(["Group", "task"])
    assert shares.loc[("France", CODE), "share"] == pytest.approx(50 / 51 * 100)


# Test 4 : sur "je refuse", l'écart EMAILS = 100 - 0 = 100 points, et il est net (clear).
# Pour CODE, personne ne refuse nulle part : écart 0, donc PAS net.
def test_gap_and_margin():
    gaps = task_gaps(task_shares(_frame(), status=REFUSE)).set_index("task")
    assert gaps.loc[EMAILS, "gap"] == pytest.approx(100)
    assert gaps.loc[EMAILS, "clear"]
    assert not gaps.loc[CODE, "clear"]


# Test 5 : avec seulement 10 personnes par groupe (moins de 30), tout est marqué
# non fiable, et task_gaps rend un tableau vide.
def test_small_groups_are_flagged():
    assert not task_shares(_frame(n=10))["reliable"].any()
    assert task_gaps(task_shares(_frame(n=10))).empty


# Test 6 : zoom sur EMAILS -> 100 % de refus en France.
# Nombre de tâches : chaque personne délègue 1 ou 2 tâches -> 100 % dans la tranche "1-3 tasks".
def test_status_profile_and_breadth():
    profile = task_status_profile(_frame(), EMAILS).set_index(["Group", "status"])
    assert profile.loc[("France", REFUSE), "share"] == pytest.approx(100)
    breadth = delegation_breadth(_frame()).set_index(["Group", "band"])
    assert breadth.loc[("France", "1-3 tasks"), "share"] == pytest.approx(100)


# Test 7 : les 25 réponses absurdes (10^15) sont retirées : il reste 25 personnes
# en France, et 100 % d'entre elles sont dans la tranche "2" outils.
def test_tool_count_drops_outliers():
    bands = tool_count_bands(_frame()).set_index(["Group", "band"])
    assert bands.loc[("France", "2"), "base"] == 25
    assert bands.loc[("France", "2"), "share"] == pytest.approx(100)


# _frame_2025 : faux tableau 2025. Par groupe, 40 utilisateurs d'IA :
# - une personne sur deux coche "Documenting code" en "partiellement IA",
# - TOUS cochent "Creating or maintaining documentation" et "Testing code" en "surtout IA",
# - tous refusent l'IA pour "Writing code".
# + 1 non-utilisateur ("No, and I don't plan to") qui doit être EXCLU de la base.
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


# Test 8 : base = 40 (le non-utilisateur est exclu). "Documentation" = 100 % :
# certaines personnes ont coché les 2 tâches de documentation, mais elles ne
# sont comptées QU'UNE fois (sinon on dépasserait 100 %). "Writing code" = 0 % (refusé).
def test_harmonised_2025_counts_users_once_per_harmonised_task():
    result = harmonised_current_use(_frame_2025(), 2025).set_index(["Group", "task"])
    assert result.loc[("France", "Documentation"), "base"] == 40
    assert result.loc[("France", "Documentation"), "share"] == pytest.approx(100)
    assert result.loc[("France", "Writing code"), "share"] == 0


# Test 9 : en 2026, "Writing code" regroupe 2 tâches -> 100 %. "Testing" -> 50 %.
def test_harmonised_2026_merges_source_tasks():
    result = harmonised_current_use(_frame(), 2026).set_index(["Group", "task"])
    assert result.loc[("France", "Writing code"), "share"] == pytest.approx(100)
    assert result.loc[("France", "Testing"), "share"] == pytest.approx(50)
