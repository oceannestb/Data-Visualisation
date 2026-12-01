# =====================================================================
# FICHIER : src/analyses_axis3.py
# =====================================================================
# C'est la "cuisine" de l'axe 3 : TOUS les calculs sont ici.
# Il n'y a aucun affichage (pas de Streamlit) : chaque fonction reçoit un
# tableau pandas (un DataFrame, = un tableau de réponses au sondage, une
# ligne par personne) et renvoie un petit tableau de résultats.
# La page pages/3_Delegation.py appelle ces fonctions puis dessine.
# Avantage : on peut tester les calculs (tests/test_axis3.py) sans lancer l'appli.

# --- Les bibliothèques utilisées ---
# math : pour la racine carrée (sqrt) dans la marge d'erreur.
# pandas (pd) : pour manipuler les tableaux de données.
import math

import pandas as pd

# On réutilise des outils communs à l'équipe :
# - ai_usage : dit si une personne utilise l'IA (True), ne l'utilise pas (False) ou si on ne sait pas (None).
# - GROUP_COLUMN = "Group" : la colonne qui dit si la personne est "France" ou dans le groupe de comparaison.
# - GROUP_FRANCE = "France".
# - MIN_SAMPLE_SIZE = 30 : en dessous de 30 réponses, un groupe est jugé pas fiable et masqué.
from src.analyses import ai_usage
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE

# === 1. LES RÉGLAGES DE DÉPART ===
#
# La question du sondage sur les tâches est une "matrice" : pour chaque tâche,
# la personne choisit une ou plusieurs réponses. Dans le fichier, il y a UNE
# colonne par réponse, et chaque case contient la liste des tâches cochées.
# Ce dictionnaire relie le nom lisible de la réponse (à gauche) à la colonne
# du fichier (à droite). Les 5 réponses possibles :
#   j'utilise déjà l'IA / j'en attends plus / j'en attends moins /
#   je refuse et ne compte pas l'utiliser / ce n'est pas dans mon travail.
STATUS_COLUMNS = {
    "Currently use AI for it": "AIWorkCurrentlyUse",
    "Expect to use AI more": "AIWorkExpectMore",
    "Expect to use AI less": "AIWorkExpectLess",
    "Do not use AI and do not plan to": "AIWorkDoNotPlanToUse",
    "Not part of my workflow": "AIWorkNotInWorkflow",
}

# Deux raccourcis pour les réponses qu'on utilise le plus souvent :
# CURRENT = "j'utilise déjà l'IA", REFUSE = "je refuse".
CURRENT = "Currently use AI for it"
REFUSE = "Do not use AI and do not plan to"

# Les 19 tâches du questionnaire 2026.
# Pour chaque tâche (texte exact du sondage, à gauche) on donne :
#   - un nom court pour les graphiques,
#   - une famille (Writing code, Code quality, Knowledge, Design and planning,
#     Operations, Communication) pour pouvoir filtrer dans la page.
TASKS = {
    "Generating code in a familiar area": ("Code in a familiar area", "Writing code"),
    "Generating code in an unfamiliar area": ("Code in an unfamiliar area", "Writing code"),
    "Debugging, troubleshooting, or refactoring code": ("Debugging, refactoring", "Writing code"),
    "Writing or improving tests": ("Tests", "Code quality"),
    "Reviewing code, pull requests, or design decisions": ("Code review", "Code quality"),
    "Finding or fixing security issues": ("Security issues", "Code quality"),
    "Writing documentation, comments, or knowledge base content": ("Documentation", "Knowledge"),
    "Answering straightforward technical questions": ("Simple technical questions", "Knowledge"),
    "Answering complex or ambiguous technical questions": ("Complex technical questions", "Knowledge"),
    "Understanding or onboarding to a new codebase": ("Onboarding to a codebase", "Knowledge"),
    "Searching, summarizing, or interpreting internal knowledge": ("Internal knowledge search", "Knowledge"),
    "Architecture or technical design exploration": ("Architecture, design", "Design and planning"),
    "Product, UX, or visual design": ("Product, UX design", "Design and planning"),
    "Writing tickets, requirements, plans, or project updates": ("Tickets, plans", "Design and planning"),
    "Analyzing data, logs, metrics, or query results": ("Data, logs analysis", "Operations"),
    "Creating or configuring development/test environments": ("Dev/test environments", "Operations"),
    "Deploying, operating, or troubleshooting production systems": ("Production, deployment", "Operations"),
    "Writing emails, messages, summaries, or other communication": ("Emails, messages", "Communication"),
    "Generating visual, audio, or multimedia elements": ("Multimedia content", "Communication"),
}

# Trois listes fabriquées automatiquement à partir de TASKS :
# - FAMILIES : la liste des familles, sans doublon, dans l'ordre (pour le filtre de la page).
# - TASK_LABELS : tâche -> nom court.
# - TASK_FAMILY : tâche -> famille.
FAMILIES = list(dict.fromkeys(family for _, family in TASKS.values()))
TASK_LABELS = {task: label for task, (label, _) in TASKS.items()}
TASK_FAMILY = {task: family for task, (_, family) in TASKS.items()}

# Nombre d'outils d'IA par semaine : au-delà de 30, la réponse est jugée
# absurde (le fichier contient des valeurs jusqu'à 10^15) et elle est retirée.
# TOOL_COUNT_BANDS : les tranches pour le graphique (0, 1, 2, 3, 4-5, 6 ou plus).
# Chaque tranche = (minimum, maximum, nom affiché).
# BREADTH_BANDS : les tranches pour le NOMBRE DE TÂCHES confiées à l'IA
# (aucune, 1-3, 4-7, 8-12, 13 ou plus).
TOOL_COUNT_MAX = 30
TOOL_COUNT_BANDS = [(0, 0, "0"), (1, 1, "1"), (2, 2, "2"), (3, 3, "3"), (4, 5, "4-5"), (6, TOOL_COUNT_MAX, "6 or more")]
BREADTH_BANDS = [(0, 0, "None"), (1, 3, "1-3 tasks"), (4, 7, "4-7 tasks"), (8, 12, "8-12 tasks"), (13, len(TASKS), "13 or more")]

# 1,96 : le coefficient de la loi normale qui correspond à 95 % de confiance.
# Il sert dans la marge d'erreur.
Z_95 = 1.96


# === 2. LES PETITS OUTILS ===
#
# split_tasks : découpe une case du fichier en liste de tâches.
# Entrée : un texte du type "Writing or improving tests;Generating code in a familiar area"
# Sortie : ["Writing or improving tests", "Generating code in a familiar area"]
# Si la case est vide (NaN), on renvoie une liste vide.
def split_tasks(value):
    if pd.isna(value):
        return []
    # On coupe au niveau des ";", on enlève les espaces autour (strip)
    # et on ignore les morceaux vides.
    return [task.strip() for task in value.split(";") if task.strip()]


# matrix_respondents : repère les personnes qui ont répondu à la question sur les tâches.
# Entrée : le tableau des réponses.
# Sortie : une colonne de Vrai/Faux, une valeur par personne.
# Vrai = au moins une des 5 colonnes de réponse est remplie (notna = "pas vide").
def matrix_respondents(df):
    return df[list(STATUS_COLUMNS.values())].notna().any(axis=1)


# non_users : repère les personnes qui ont dit "je n'utilise pas d'outils d'IA"
# (colonne AISelect). Sortie : Vrai/Faux pour chaque personne.
def non_users(df):
    return df["AISelect"].map(ai_usage).eq(False)


# delegation_base : choisit LA BASE DE CALCUL, c'est-à-dire les personnes
# sur lesquelles on calcule les pourcentages. C'est le choix le plus important de l'axe.
# - Par défaut : seulement ceux qui ont répondu à la question sur les tâches.
#   Cette question n'a été posée qu'aux utilisateurs d'IA (vérifié dans le notebook).
# - Si include_non_users=True (case cochée dans la page) : on ajoute aussi les
#   non-utilisateurs, qui comptent alors comme "ne délèguent rien".
# Sortie : le tableau réduit à ces personnes.
def delegation_base(df, include_non_users=False):
    mask = matrix_respondents(df)
    if include_non_users:
        # Le signe | veut dire "OU" : on garde une personne si elle a répondu
        # OU si c'est une non-utilisatrice.
        mask = mask | non_users(df)
    return df.loc[mask]


# _task_counts (outil interne, le _ veut dire "pas utilisé ailleurs") :
# compte, pour chaque groupe et chaque tâche, combien de personnes l'ont cochée.
# Entrées : la base, la colonne de réponse à lire, la liste des tâches à garder.
# Sortie : un nombre par couple (groupe, tâche).
def _task_counts(base, column, tasks):
    # Étape 1 : on découpe chaque case en liste (split_tasks), puis "explode"
    # crée UNE LIGNE PAR TÂCHE. Une personne qui a coché 3 tâches devient 3 lignes.
    exploded = base[[GROUP_COLUMN, column]].assign(task=base[column].map(split_tasks)).explode("task")
    # Étape 2 : on garde seulement les tâches demandées (par exemple une seule famille).
    exploded = exploded[exploded["task"].isin(tasks)]
    # Étape 3 : on regroupe par (groupe, tâche) et on compte les lignes (size).
    return exploded.groupby([GROUP_COLUMN, "task"]).size()


# === 3. LE CALCUL PRINCIPAL : LES POURCENTAGES PAR TÂCHE ===
#
# task_shares : pour une réponse donnée (par défaut "j'utilise déjà l'IA"),
# calcule le POURCENTAGE de personnes qui donnent cette réponse, pour chaque
# tâche et chaque groupe (France / comparaison).
# Entrées :
#   df : les réponses (déjà filtrées par âge, taille d'entreprise...)
#   status : la réponse étudiée (une des 5)
#   include_non_users : ajouter ou non les non-utilisateurs à la base
#   families : les familles de tâches à garder (vide = toutes)
# Sortie : un tableau avec une ligne par (groupe, tâche) et les colonnes
#   count (nombre de personnes), base (taille du groupe), share (pourcentage),
#   reliable (groupe d'au moins 30 ?), label (nom court), family.
# Utilisée par les vues 1 et 2 de la page.
def task_shares(df, status=CURRENT, include_non_users=False, families=None):
    # Étape 1 : on prend la base de calcul (voir delegation_base).
    base = delegation_base(df, include_non_users)
    # Étape 2 : la liste des tâches à afficher (toutes, ou seulement les familles choisies).
    tasks = [t for t in TASKS if not families or TASK_FAMILY[t] in families]
    # Étape 3 : la taille de chaque groupe (ex. France 359, reste du monde 10 352).
    # C'est le dénominateur des pourcentages.
    sizes = base[GROUP_COLUMN].value_counts()
    # Étape 4 : on prépare TOUTES les combinaisons (groupe, tâche), puis on compte.
    # reindex(..., fill_value=0) : une tâche que personne n'a cochée apparaît
    # avec 0 au lieu de disparaître du tableau.
    index = pd.MultiIndex.from_product([sizes.index, tasks], names=[GROUP_COLUMN, "task"])
    counts = _task_counts(base, STATUS_COLUMNS[status], tasks).reindex(index, fill_value=0)
    # Étape 5 : on transforme le résultat en tableau et on ajoute les colonnes utiles.
    result = counts.rename("count").reset_index()
    result["base"] = result[GROUP_COLUMN].map(sizes).astype(int)
    # LE POURCENTAGE : nombre de personnes qui ont coché la tâche / taille du groupe x 100.
    # On divise par la taille du groupe, pas par le nombre total de coches :
    # une personne peut cocher plusieurs tâches, donc les barres ne font pas 100 % au total.
    result["share"] = result["count"] / result["base"] * 100
    # Fiable seulement si le groupe a au moins 30 personnes. Sinon la page le masque.
    result["reliable"] = result["base"] >= MIN_SAMPLE_SIZE
    result["label"] = result["task"].map(TASK_LABELS)
    result["family"] = result["task"].map(TASK_FAMILY)
    return result


# === 4. LA MARGE D'ERREUR ET L'ÉCART ===
#
# margin_of_error : marge d'erreur à 95 % d'UN pourcentage.
# Formule : 1,96 x racine( p x (1 - p) / n ), puis x 100 pour l'avoir en points.
#   share : le pourcentage (ex. 39.3), n : la taille du groupe.
# Si n vaut 0, on renvoie "nan" (pas un nombre) pour éviter une division par zéro.
def margin_of_error(share, n):
    p = share / 100
    return Z_95 * math.sqrt(p * (1 - p) / n) * 100 if n else float("nan")


# task_gaps : calcule l'ÉCART France moins groupe de comparaison pour chaque tâche,
# sa marge d'erreur, et dit si l'écart est "net".
# Entrée : le tableau rendu par task_shares.
# Sortie : une ligne par tâche avec france, other (comparaison), gap (écart en points),
#   margin (marge d'erreur de l'écart), clear (Vrai si l'écart dépasse la marge).
# Utilisée par la vue 2 ("Gap France vs comparison").
def task_gaps(shares):
    # Étape 1 : on ne garde que les groupes fiables (au moins 30 personnes).
    reliable = shares[shares["reliable"]]
    groups = reliable[GROUP_COLUMN].unique().tolist()
    others = [g for g in groups if g != GROUP_FRANCE]
    # Si la France ou le groupe de comparaison manque (trop peu de réponses
    # avec les filtres choisis), on renvoie un tableau vide : la page affichera un avertissement.
    if GROUP_FRANCE not in groups or not others:
        return pd.DataFrame(columns=["task", "label", "family", "france", "other", "gap", "margin", "clear"])
    # Étape 2 : on sépare les lignes France et les lignes du groupe de comparaison,
    # indexées par tâche pour pouvoir les mettre côte à côte.
    other = others[0]
    france = reliable[reliable[GROUP_COLUMN] == GROUP_FRANCE].set_index("task")
    rest = reliable[reliable[GROUP_COLUMN] == other].set_index("task")
    # Étape 3 : un tableau avec, pour chaque tâche, le % France, le % comparaison
    # et la taille des deux groupes.
    result = pd.DataFrame(
        {
            "label": france["label"],
            "family": france["family"],
            "france": france["share"],
            "other": rest["share"],
            "n_france": france["base"],
            "n_other": rest["base"],
        }
    )
    # Étape 4 : L'ÉCART = % France - % comparaison, en points.
    # Négatif = les Français le font moins. Ex. 39,3 - 47,3 = -8 points.
    result["gap"] = result["france"] - result["other"]
    # Étape 5 : LA MARGE D'ERREUR DE L'ÉCART (95 %).
    # Formule : 1,96 x racine( pF(1-pF)/nF + pA(1-pA)/nA ) x 100
    #   f, nf : % et taille du groupe France ; o, no : % et taille du groupe de comparaison.
    # On additionne l'incertitude des deux pourcentages (on divise par 100 pour passer de % à proportion).
    # Ex. recherche interne : 1,96 x racine(0,393x0,607/359 + 0,473x0,527/10352) x 100 = environ 5,1 points.
    # zip(...) parcourt les 4 colonnes en même temps, une tâche à la fois.
    result["margin"] = [
        Z_95 * math.sqrt(f / 100 * (1 - f / 100) / nf + o / 100 * (1 - o / 100) / no) * 100
        for f, o, nf, no in zip(result["france"], result["other"], result["n_france"], result["n_other"])
    ]
    # Étape 6 : l'écart est "net" si sa valeur absolue (sans le signe) dépasse la marge.
    # Net -> barre bleue dans la page. Sinon -> barre grise (peut être dû au hasard).
    result["clear"] = result["gap"].abs() > result["margin"]
    result["comparison"] = other
    # On trie du plus grand écart négatif au plus grand écart positif.
    return result.reset_index().sort_values("gap").reset_index(drop=True)


# === 5. LE ZOOM SUR UNE TÂCHE ===
#
# task_status_profile : pour UNE tâche choisie, donne le % de chacune des
# 5 réponses, dans chaque groupe. Utilisée par la vue 3 ("Zoom on one task").
# Sortie : une ligne par (groupe, réponse) avec count, base, share, reliable.
# Attention : une même personne peut répondre "j'utilise" ET "j'en attends plus",
# donc les 5 pourcentages ne font pas 100 %.
def task_status_profile(df, task):
    base = delegation_base(df)
    sizes = base[GROUP_COLUMN].value_counts()
    rows = []
    # On fait une boucle sur les 5 réponses possibles.
    for status, column in STATUS_COLUMNS.items():
        # Pour chaque personne : Vrai si la tâche figure dans sa case pour cette réponse.
        # Puis on additionne les Vrai par groupe (un Vrai compte 1).
        chosen = base[column].map(lambda value: task in split_tasks(value))
        counts = chosen.groupby(base[GROUP_COLUMN]).sum()
        # On ajoute une ligne par groupe dans la liste "rows" (qui deviendra le tableau final).
        for group, size in sizes.items():
            rows.append(
                {
                    GROUP_COLUMN: group,
                    "status": status,
                    "count": int(counts.get(group, 0)),
                    "base": int(size),
                    "share": counts.get(group, 0) / size * 100,
                    "reliable": size >= MIN_SAMPLE_SIZE,
                }
            )
    return pd.DataFrame(rows)


# === 6. LES TRANCHES (nombre de tâches, nombre d'outils) ===
#
# _band : trouve la tranche d'une valeur.
# Ex. avec BREADTH_BANDS, 5 tâches -> "4-7 tasks". Aucune tranche -> None.
def _band(value, bands):
    for low, high, label in bands:
        if low <= value <= high:
            return label
    return None


# _band_shares : outil commun aux vues "nombre de tâches" et "nombre d'outils".
# Range chaque personne dans sa tranche puis calcule le % de personnes par
# tranche et par groupe. Même logique que task_shares (count, base, share, reliable).
# dropna() retire les personnes sans tranche (valeur manquante).
def _band_shares(values, groups, bands):
    frame = pd.DataFrame({GROUP_COLUMN: groups, "band": values.map(lambda v: _band(v, bands))}).dropna()
    order = [label for _, _, label in bands]
    sizes = frame[GROUP_COLUMN].value_counts()
    index = pd.MultiIndex.from_product([sizes.index, order], names=[GROUP_COLUMN, "band"])
    counts = frame.groupby([GROUP_COLUMN, "band"]).size().reindex(index, fill_value=0)
    result = counts.rename("count").reset_index()
    result["base"] = result[GROUP_COLUMN].map(sizes).astype(int)
    result["share"] = result["count"] / result["base"] * 100
    result["reliable"] = result["base"] >= MIN_SAMPLE_SIZE
    return result


# delegation_breadth : combien de tâches chaque personne confie DÉJÀ à l'IA,
# rangé en tranches. Utilisée par la vue 4 (graphique de gauche).
# On compte les tâches de la colonne "j'utilise déjà" qui font partie des 19 tâches connues.
def delegation_breadth(df, include_non_users=False):
    base = delegation_base(df, include_non_users)
    breadth = base[STATUS_COLUMNS[CURRENT]].map(lambda v: len([t for t in split_tasks(v) if t in TASKS]))
    return _band_shares(breadth, base[GROUP_COLUMN], BREADTH_BANDS)


# breadth_medians : la MÉDIANE du nombre de tâches déléguées, par groupe
# (la valeur du milieu : la moitié des gens en délègue moins, l'autre moitié plus).
# Dans le notebook : France 7, reste du monde 8. Affichée sous le graphique de la vue 4.
def breadth_medians(df, include_non_users=False):
    base = delegation_base(df, include_non_users)
    breadth = base[STATUS_COLUMNS[CURRENT]].map(lambda v: len([t for t in split_tasks(v) if t in TASKS]))
    result = breadth.groupby(base[GROUP_COLUMN]).agg(median="median", answers="count").reset_index()
    result["reliable"] = result["answers"] >= MIN_SAMPLE_SIZE
    return result


# valid_tool_count : NETTOYAGE. Garde seulement les réponses entre 0 et 30 outils.
# between(0, 30) retire aussi les cases vides.
def valid_tool_count(df):
    return df.loc[df["AIToolCount"].between(0, TOOL_COUNT_MAX)]


# tool_count_bands : le % de personnes par tranche de nombre d'outils d'IA
# par semaine, après nettoyage. Utilisée par la vue 4 (graphique de droite).
def tool_count_bands(df):
    valid = valid_tool_count(df)
    return _band_shares(valid["AIToolCount"], valid[GROUP_COLUMN], TOOL_COUNT_BANDS)


# === 7. LA COMPARAISON 2025 / 2026 (vue 5) ===
#
# En 2025 la question était différente : les réponses "j'utilise" étaient
# coupées en deux colonnes ("partiellement IA" et "surtout IA").
# On les réunit : quelqu'un "utilise l'IA" en 2025 s'il a coché l'une OU l'autre.
# MATRIX_2025_COLUMNS : toutes les colonnes de la question 2025 (pour savoir qui a répondu).
CURRENT_2025_COLUMNS = ["AIToolCurrently partially AI", "AIToolCurrently mostly AI"]
MATRIX_2025_COLUMNS = CURRENT_2025_COLUMNS + [
    "AIToolPlan to partially use AI",
    "AIToolPlan to mostly use AI",
    "AIToolDon't plan to use AI for this task",
]
# En 2025, la question AISelect commence par "Yes" pour les utilisateurs d'IA.
# On s'en sert pour garder seulement les utilisateurs, comme en 2026.
AI_USERS_2025_PREFIX = "Yes"

# Les 9 tâches communes aux deux années. Pour chacune :
#   (liste des tâches 2026 qui la composent, liste des tâches 2025 qui la composent).
# Ex. "Writing code" = 2 tâches en 2026 (code connu / code inconnu) mais 1 seule en 2025.
# Les règles complètes sont écrites dans docs/HARMONISATION_2025.md.
HARMONISED_TASKS = {
    "Writing code": (
        ["Generating code in a familiar area", "Generating code in an unfamiliar area"],
        ["Writing code"],
    ),
    "Debugging": (["Debugging, troubleshooting, or refactoring code"], ["Debugging or fixing code"]),
    "Testing": (["Writing or improving tests"], ["Testing code"]),
    "Documentation": (
        ["Writing documentation, comments, or knowledge base content"],
        ["Documenting code", "Creating or maintaining documentation"],
    ),
    "Learning a codebase": (["Understanding or onboarding to a new codebase"], ["Learning about a codebase"]),
    "Searching for answers": (
        ["Answering straightforward technical questions", "Answering complex or ambiguous technical questions"],
        ["Search for answers"],
    ),
    "Code review": (["Reviewing code, pull requests, or design decisions"], ["Committing and reviewing code"]),
    "Deployment and monitoring": (
        ["Deploying, operating, or troubleshooting production systems"],
        ["Deployment and monitoring"],
    ),
    "Project planning": (
        ["Writing tickets, requirements, plans, or project updates"],
        ["Project planning"],
    ),
}


# _harmonised_flags : pour chaque personne et chaque tâche commune,
# Vrai si la personne a coché AU MOINS UNE des tâches qui la composent.
# year_index : 0 = lire la liste 2026, 1 = lire la liste 2025.
# "wanted & tasks" = les tâches en commun entre ce qu'on cherche et ce que la personne a coché ;
# bool(...) = Vrai s'il y en a au moins une. Une personne n'est donc comptée qu'une fois.
def _harmonised_flags(tasks_per_row, year_index):
    return pd.DataFrame(
        {
            name: tasks_per_row.map(lambda tasks, wanted=set(sources[year_index]): bool(wanted & tasks))
            for name, sources in HARMONISED_TASKS.items()
        }
    )


# _current_tasks_2026 : la base 2026 (répondants à la question) et, pour
# chacun, l'ensemble (set) des tâches pour lesquelles il utilise déjà l'IA.
def _current_tasks_2026(df):
    base = df.loc[matrix_respondents(df)]
    return base, base[STATUS_COLUMNS[CURRENT]].map(lambda v: set(split_tasks(v)))


# _current_tasks_2025 : même chose pour 2025, avec 2 conditions pour la base :
#   - avoir répondu à la question sur les tâches (answered),
#   - ET être utilisateur d'IA (AISelect commence par "Yes") -> même population qu'en 2026.
# Puis on réunit les tâches des 2 colonnes "partiellement IA" et "surtout IA".
def _current_tasks_2025(df):
    answered = df[MATRIX_2025_COLUMNS].notna().any(axis=1)
    users = df["AISelect"].fillna("").str.startswith(AI_USERS_2025_PREFIX)
    base = df.loc[answered & users]
    tasks = base[CURRENT_2025_COLUMNS].apply(lambda row: set().union(*(set(split_tasks(v)) for v in row)), axis=1)
    return base, tasks


# harmonised_current_use : le % d'utilisateurs d'IA qui utilisent déjà l'IA
# pour chacune des 9 tâches communes, par groupe, pour UNE année (2025 ou 2026).
# Sortie : une ligne par (groupe, tâche) avec count, base, share, reliable, year.
def harmonised_current_use(df, year):
    base, tasks = _current_tasks_2026(df) if year == 2026 else _current_tasks_2025(df)
    # On fabrique les Vrai/Faux par tâche commune, on ajoute la colonne Group,
    # puis on additionne les Vrai par groupe (sum) et on divise par la taille du groupe.
    flags = _harmonised_flags(tasks, 0 if year == 2026 else 1)
    flags[GROUP_COLUMN] = base[GROUP_COLUMN].values
    sizes = flags[GROUP_COLUMN].value_counts()
    counts = flags.groupby(GROUP_COLUMN)[list(HARMONISED_TASKS)].sum()
    result = counts.stack().rename("count").reset_index().rename(columns={"level_1": "task"})
    result["base"] = result[GROUP_COLUMN].map(sizes).astype(int)
    result["share"] = result["count"] / result["base"] * 100
    result["reliable"] = result["base"] >= MIN_SAMPLE_SIZE
    result["year"] = year
    return result


# harmonised_comparison : calcule 2025 et 2026 et colle les deux tableaux
# l'un sous l'autre (pd.concat) pour pouvoir les dessiner ensemble.
def harmonised_comparison(df_2026, df_2025):
    return pd.concat(
        [harmonised_current_use(df_2025, 2025), harmonised_current_use(df_2026, 2026)], ignore_index=True
    )
