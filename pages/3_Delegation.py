# =====================================================================
# FICHIER : pages/3_Delegation.py
# =====================================================================
# C'est la "vitrine" de l'axe 3 : la page Streamlit "Delegation".
# Elle ne calcule presque rien elle-même : elle lit les filtres choisis,
# appelle les fonctions de src/analyses_axis3.py, puis dessine les
# graphiques avec Plotly (px.bar = graphique en barres).
#
# Streamlit relance ce script de haut en bas à CHAQUE clic de l'utilisateur.
# C'est pour ça que les données sont mises en cache (sinon ce serait lent).

# --- Imports ---
# plotly.express (px) : dessine les graphiques interactifs.
# streamlit (st) : fabrique la page web (titres, filtres, boutons).
# axis3 : MES fonctions de calcul (src/analyses_axis3.py).
# Le reste vient des fichiers communs de l'équipe : constantes, filtres,
# légendes "Population... n = ..." et chargement des données.
import plotly.express as px
import streamlit as st

from src import analyses_axis3 as axis3
from src.constants import GROUP_COLUMN, GROUP_FRANCE, MIN_SAMPLE_SIZE
from src.population import apply_filters
from src.ui.charts import group_order
from src.ui.display import population_caption, sample_warning
from src.ui.filters import common_filters, comparison_selector
from src.ui.loading import load_comparison_frame, load_comparison_frame_2025

# === 1. MISE EN PLACE DE LA PAGE ===
# Titre de l'onglet du navigateur et mise en page large.
st.set_page_config(page_title="Axis 3 — Delegation", layout="wide")

# Barre de gauche : on choisit le groupe de comparaison
# ("Rest of the world" ou "Western Europe").
comparison = comparison_selector("3")
# Chargement des données 2026 (mises en cache) : seulement les personnes
# qui travaillent, avec une colonne Group = "France" ou le groupe de comparaison.
base_df = load_comparison_frame(comparison)
# Filtres communs à toute l'appli (âge, taille d'entreprise).
# df = les données filtrées ; filter_labels = le texte des filtres pour les légendes.
# "axis3" sert de préfixe aux clés : les choix sont gardés dans st.session_state
# quand on change de page.
df, filter_labels = common_filters(base_df, "axis3")

# === 2. MES DEUX OPTIONS À MOI (barre de gauche) ===
# - Task families : n'afficher que certaines familles de tâches.
# - Count non-users... : ajouter les non-utilisateurs d'IA à la base,
#   comptés comme "ne délèguent rien" (fait baisser tous les %).
st.sidebar.header("Axis 3 options")
families = st.sidebar.multiselect("Task families", axis3.FAMILIES, key="axis3_families")
include_non_users = st.sidebar.checkbox(
    "Count non-users of AI as delegating nothing",
    key="axis3_non_users",
    help="By default the base is the AI users who answered the workflow question (only they were asked).",
)

# On complète la liste des filtres actifs, pour l'écrire sous les graphiques
# (règle de l'équipe : toujours dire sur qui porte le chiffre).
labels = list(filter_labels)
if families:
    labels.append("tasks: " + ", ".join(families))
if include_non_users:
    labels.append("non-users counted as delegating nothing")
# Le nom de la base de calcul, écrit sous chaque graphique.
base_label = "AI users and non-users" if include_non_users else "AI users who answered the workflow question"

# === 3. HAUT DE PAGE ===
# Le titre, puis la conclusion de l'axe en une phrase.
st.title("Axis 3 — Delegation: which tasks do developers hand over to AI?")
st.markdown(
    "French AI users delegate code writing, debugging and tests as much as their peers. "
    "They lag behind on knowledge tasks (internal search, onboarding, simple questions) "
    "and refuse AI more often for the future."
)
# Encadré bleu : "échantillon de volontaires, pas représentatif".
# Puis la taille de la population étudiée.
sample_warning()
population_caption(df, filters=labels)

# Si les filtres ne laissent personne, on prévient et on arrête la page (st.stop).
if len(df) == 0:
    st.warning("No respondents with these filters.")
    st.stop()


# === 4. TROIS PETITES FONCTIONS D'AFFICHAGE ===
# responses : le nombre total de personnes dans la base, en ne comptant que
# les groupes fiables (une seule fois par groupe : drop_duplicates).
def responses(table):
    return int(table[table["reliable"]].drop_duplicates(GROUP_COLUMN)["base"].sum())


# hidden_note : si un groupe a moins de 30 réponses, écrit sous le graphique
# "Hidden (fewer than 30 responses): ..." pour dire qu'il a été masqué.
def hidden_note(table):
    hidden = table.loc[~table["reliable"], GROUP_COLUMN].unique().tolist()
    if hidden:
        st.caption(f"Hidden (fewer than {MIN_SAMPLE_SIZE} responses): {', '.join(hidden)}.")


# group_sizes : fabrique le texte "France: n = 359 · Rest of the world: n = 10352".
def group_sizes(table):
    sizes = table.drop_duplicates(GROUP_COLUMN).set_index(GROUP_COLUMN)["base"]
    return " · ".join(f"{group}: n = {int(sizes[group])}" for group in group_order(df) if group in sizes)


# === 5. LE CHOIX DE LA VUE ===
# Boutons radio horizontaux pour choisir l'une des 5 vues.
# Selon le choix, un seul des blocs if / elif / else ci-dessous s'exécute.
view = st.radio(
    "View",
    ["Tasks by status", "Gap France vs comparison", "Zoom on one task", "Breadth and number of tools", "2025 vs 2026"],
    horizontal=True,
    key="axis3_view",
)

# ----------------------------------------------------------------
# VUE 1 : TÂCHES PAR RÉPONSE
# % de répondants qui donnent la réponse choisie, pour chaque tâche,
# France et comparaison côte à côte.
# ----------------------------------------------------------------
if view == "Tasks by status":
    status = st.selectbox("Answer", list(axis3.STATUS_COLUMNS), key="axis3_status")
    # Le calcul (voir task_shares), puis on ne garde que les groupes fiables (>= 30).
    shares = axis3.task_shares(df, status, include_non_users, families)
    shown = shares[shares["reliable"]]
    st.subheader(f"Share of respondents per task: “{status}”")
    # Rien de fiable à montrer -> message d'avertissement au lieu du graphique.
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        # Ordre des barres : de la tâche la plus fréquente en France à la moins fréquente.
        # (Si la France est masquée, on trie selon le plus grand % des autres groupes.)
        order = (
            shown[shown[GROUP_COLUMN] == GROUP_FRANCE].sort_values("share", ascending=False)["label"].tolist()
            or shown.groupby("label")["share"].max().sort_values(ascending=False).index.tolist()
        )
        # Barres HORIZONTALES groupées (orientation="h", barmode="group") :
        # x = le %, y = la tâche, couleur = le groupe.
        # Horizontal car les noms de tâches sont longs.
        # hover_data : ce qui s'affiche quand on survole une barre (famille, nombre, n).
        # La hauteur grandit avec le nombre de tâches affichées.
        fig = px.bar(
            shown,
            x="share",
            y="label",
            color=GROUP_COLUMN,
            orientation="h",
            barmode="group",
            hover_data={"family": True, "count": True, "base": True},
            category_orders={"label": order[::-1], GROUP_COLUMN: group_order(df)},
            labels={"share": f"% of {base_label.lower()}", "label": "", GROUP_COLUMN: "", "base": "n"},
            height=max(400, 28 * len(order) + 120),
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        # Sous le graphique : population, année, n, base exacte, et rappel que
        # les barres ne s'additionnent pas à 100 % (plusieurs tâches possibles).
        population_caption(df, responses(shares), labels)
        st.caption(f"Base: {base_label} ({group_sizes(shown)}). A respondent can choose several tasks: bars do not add up to 100%.")
        hidden_note(shares)
        # Phrase "Reading" : on lit à voix haute la tâche la plus fréquente en France.
        france = shown[shown[GROUP_COLUMN] == GROUP_FRANCE].sort_values("share", ascending=False)
        if not france.empty:
            top = france.iloc[0]
            st.markdown(
                f"**Reading:** in France, the task most often answered “{status}” is "
                f"*{top['label']}* ({top['share']:.0f}% of n = {int(top['base'])})."
            )

# ----------------------------------------------------------------
# VUE 2 : L'ÉCART FRANCE MOINS COMPARAISON (la vue la plus importante)
# Pour chaque tâche : écart en points + marge d'erreur à 95 %.
# ----------------------------------------------------------------
elif view == "Gap France vs comparison":
    status = st.selectbox("Answer", list(axis3.STATUS_COLUMNS), key="axis3_gap_status")
    # D'abord les % (task_shares), puis l'écart et la marge (task_gaps).
    gaps = axis3.task_gaps(axis3.task_shares(df, status, include_non_users, families))
    st.subheader(f"Gap France minus {comparison} in points: “{status}”")
    if gaps.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        # On traduit clear (Vrai/Faux) en texte pour la légende :
        # "Beyond the margin of error" (net) ou "Within the margin of error".
        gaps = gaps.assign(
            difference=gaps["clear"].map({True: "Beyond the margin of error", False: "Within the margin of error"})
        )
        fig = px.bar(
            gaps,
            x="gap",
            y="label",
            color="difference",
            orientation="h",
            # error_x : dessine le petit trait noir de la marge d'erreur autour de chaque barre.
            error_x="margin",
            hover_data={"france": ":.1f", "other": ":.1f", "margin": ":.1f", "family": True},
            category_orders={
                "label": gaps["label"].tolist(),
                "difference": ["Beyond the margin of error", "Within the margin of error"],
            },
            # Couleurs : bleu si l'écart est net, gris s'il peut être dû au hasard.
            color_discrete_map={"Beyond the margin of error": "#1f77b4", "Within the margin of error": "#c7c7c7"},
            labels={"gap": "Points (France minus comparison)", "label": "", "difference": ""},
            height=max(400, 28 * len(gaps) + 120),
        )
        # Ligne verticale grise au zéro : à gauche la France fait moins, à droite plus.
        fig.add_vline(x=0, line_color="grey")
        fig.update_yaxes(automargin=True)
        st.plotly_chart(fig, width="stretch")
        n_france = int(gaps["n_france"].iloc[0])
        n_other = int(gaps["n_other"].iloc[0])
        population_caption(df, n_france + n_other, labels)
        st.caption(
            f"Base: {base_label} (France: n = {n_france} · {comparison}: n = {n_other}). "
            "Black lines: 95% margin of error of the gap. Grey bars: the gap could be due to chance."
        )
        # Phrase "Reading" : on cite le plus grand écart net négatif et le plus grand
        # écart net positif (le tableau est trié par écart, donc premier et dernier).
        clear = gaps[gaps["clear"]]
        if clear.empty:
            st.markdown("**Reading:** no gap is larger than the margin of error with these filters.")
        else:
            low = clear.iloc[0]
            high = clear.iloc[-1]
            parts = []
            if low["gap"] < 0:
                parts.append(f"less often for *{low['label']}* ({low['france']:.0f}% vs {low['other']:.0f}%)")
            if high["gap"] > 0:
                parts.append(f"more often for *{high['label']}* ({high['france']:.0f}% vs {high['other']:.0f}%)")
            st.markdown(f"**Reading:** French respondents answer “{status}” " + " and ".join(parts) + ".")

# ----------------------------------------------------------------
# VUE 3 : ZOOM SUR UNE TÂCHE
# On choisit une tâche et on voit la répartition entre les 5 réponses.
# ----------------------------------------------------------------
elif view == "Zoom on one task":
    tasks = [t for t in axis3.TASKS if not families or axis3.TASK_FAMILY[t] in families]
    task = st.selectbox("Task", tasks, format_func=axis3.TASK_LABELS.get, key="axis3_task")
    # Le calcul (voir task_status_profile). Les 5 % ne font pas 100 %
    # car on peut cocher "j'utilise" et "j'en attends plus" pour la même tâche.
    profile = axis3.task_status_profile(df, task)
    shown = profile[profile["reliable"]]
    st.subheader(f"How respondents position themselves on “{axis3.TASK_LABELS[task]}”")
    st.caption(f"Full wording: {task}")
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
    else:
        fig = px.bar(
            shown,
            x="share",
            y="status",
            color=GROUP_COLUMN,
            orientation="h",
            barmode="group",
            text=shown["share"].map(lambda v: f"{v:.0f}%"),
            category_orders={"status": list(axis3.STATUS_COLUMNS)[::-1], GROUP_COLUMN: group_order(df)},
            labels={"share": "% of AI users who answered the workflow question", "status": "", GROUP_COLUMN: ""},
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        st.plotly_chart(fig, width="stretch")
        population_caption(df, responses(profile), filter_labels)
        st.caption(
            f"Base: AI users who answered the workflow question ({group_sizes(shown)}). "
            "“Currently use” and “expect more” can both be chosen for the same task."
        )
        hidden_note(profile)
        # pivot : on remet le tableau avec une colonne par groupe pour écrire la phrase
        # "Reading" (% qui utilisent déjà, % qui refusent, en France et ailleurs).
        table = shown.pivot(index="status", columns=GROUP_COLUMN, values="share")
        if GROUP_FRANCE in table.columns and table.shape[1] > 1:
            other = [g for g in table.columns if g != GROUP_FRANCE][0]
            st.markdown(
                f"**Reading:** in France, {table.loc[axis3.CURRENT, GROUP_FRANCE]:.0f}% already use AI for this task "
                f"({table.loc[axis3.CURRENT, other]:.0f}% for {other}) and "
                f"{table.loc[axis3.REFUSE, GROUP_FRANCE]:.0f}% refuse it ({table.loc[axis3.REFUSE, other]:.0f}%)."
            )

# ----------------------------------------------------------------
# VUE 5 : 2025 CONTRE 2026 (optionnelle)
# Usage actuel sur les 9 tâches communes aux deux questionnaires.
# ----------------------------------------------------------------
elif view == "2025 vs 2026":
    st.subheader("Tasks currently done with AI, 2025 vs 2026 (harmonised tasks)")
    st.caption(
        "Only the 9 tasks that exist in both questionnaires, merged as described in docs/HARMONISATION_2025.md. "
        "Base each year: working developers who use AI and answered the workflow question. "
        "The task and family filters and the non-user option do not apply here."
    )
    # Chargement des données 2025 (140 Mo téléchargés la 1re fois, puis en cache)
    # et application des MÊMES filtres d'âge et de taille qu'en 2026.
    df_2025 = apply_filters(
        load_comparison_frame_2025(comparison),
        {"Age": st.session_state.get("axis3_age", []), "OrgSize": st.session_state.get("axis3_size", [])},
    )
    # Le calcul 2025 + 2026 (voir harmonised_comparison).
    years = axis3.harmonised_comparison(df, df_2025)
    shown = years[years["reliable"]]
    if shown.empty:
        st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group and year).")
    else:
        shown = shown.assign(year=shown["year"].astype(str))
        order = list(axis3.HARMONISED_TASKS)
        fig = px.bar(
            shown,
            x="share",
            y="task",
            color="year",
            # facet_col : un petit graphique par groupe (France à gauche, comparaison à droite),
            # avec 2025 en bleu clair et 2026 en bleu foncé.
            facet_col=GROUP_COLUMN,
            orientation="h",
            barmode="group",
            category_orders={"task": order[::-1], "year": ["2026", "2025"], GROUP_COLUMN: group_order(df)},
            color_discrete_map={"2025": "#9ecae1", "2026": "#08519c"},
            labels={"share": "% of AI users", "task": "", "year": "Year", GROUP_COLUMN: ""},
            height=480,
        )
        fig.update_yaxes(autorange="reversed", automargin=True)
        # Nettoie les titres des petits graphiques ("Group=France" devient "France").
        fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
        st.plotly_chart(fig, width="stretch")
        sizes = shown.drop_duplicates([GROUP_COLUMN, "year"])
        # Légende avec la population et le n de chaque groupe pour CHAQUE année.
        years_caption = (
            "Population: working developers (employees and independents) who use AI · Years: 2025 and 2026 · "
            + " · ".join(f"{r[GROUP_COLUMN]} {r['year']}: n = {int(r['base'])}" for _, r in sizes.iterrows())
            + (" — " + ", ".join(filter_labels) if filter_labels else "")
        )
        st.caption(years_caption)
        hidden = years.loc[~years["reliable"], [GROUP_COLUMN, "year"]].drop_duplicates()
        if len(hidden):
            st.caption("Hidden (fewer than 30 responses): " + ", ".join(f"{g} {y}" for g, y in hidden.itertuples(index=False)) + ".")
        # Deuxième graphique : l'écart France moins comparaison, chaque année.
        # C'est lui qu'il faut lire, car les niveaux changent avec les nouvelles questions.
        # Un écart qui garde son signe deux ans de suite est une différence stable.
        pivot = shown.pivot_table(index=["task", "year"], columns=GROUP_COLUMN, values="share")
        if GROUP_FRANCE in pivot.columns and pivot.shape[1] > 1:
            other = [g for g in pivot.columns if g != GROUP_FRANCE][0]
            gaps = (pivot[GROUP_FRANCE] - pivot[other]).rename("gap").reset_index()
            st.subheader(f"Gap France minus {other}, in points, each year")
            fig = px.bar(
                gaps,
                x="gap",
                y="task",
                color="year",
                orientation="h",
                barmode="group",
                category_orders={"task": order[::-1], "year": ["2026", "2025"]},
                color_discrete_map={"2025": "#9ecae1", "2026": "#08519c"},
                labels={"gap": "Points (France minus comparison)", "task": "", "year": "Year"},
                height=480,
            )
            fig.add_vline(x=0, line_color="grey")
            fig.update_yaxes(autorange="reversed", automargin=True)
            st.plotly_chart(fig, width="stretch")
            st.caption(years_caption)
            st.markdown(
                "**Reading:** the wording and task lists changed between the two surveys, so compare the "
                "**gap** between France and the comparison group each year rather than the levels. "
                "A gap that keeps its sign in both years is a stable difference, not a one-year artefact."
            )

else:
    # ----------------------------------------------------------------
    # VUE 4 : NOMBRE DE TÂCHES ET NOMBRE D'OUTILS (bloc "else")
    # Deux graphiques côte à côte (deux colonnes : left et right).
    # ----------------------------------------------------------------
    left, right = st.columns(2)
    with left:
        # À gauche : nombre de tâches déjà confiées à l'IA, par tranche (delegation_breadth).
        breadth = axis3.delegation_breadth(df, include_non_users)
        shown = breadth[breadth["reliable"]]
        st.subheader("Number of tasks currently delegated to AI")
        if shown.empty:
            st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
        else:
            fig = px.bar(
                shown,
                x="band",
                y="share",
                color=GROUP_COLUMN,
                barmode="group",
                category_orders={"band": [b[2] for b in axis3.BREADTH_BANDS], GROUP_COLUMN: group_order(df)},
                labels={"share": "% of respondents", "band": f"Tasks out of {len(axis3.TASKS)}", GROUP_COLUMN: ""},
            )
            st.plotly_chart(fig, width="stretch")
            population_caption(df, responses(breadth), labels)
            # Sous le graphique : la médiane du nombre de tâches par groupe.
            medians = axis3.breadth_medians(df, include_non_users)
            medians = medians[medians["reliable"]]
            st.caption(
                f"Base: {base_label}. Median number of tasks: "
                + " · ".join(f"{r[GROUP_COLUMN]}: {r['median']:.0f} (n = {int(r['answers'])})" for _, r in medians.iterrows())
                + ". The task-family filter does not apply here."
            )
            hidden_note(breadth)
    with right:
        # À droite : nombre d'outils d'IA par semaine, par tranche, après avoir
        # retiré les réponses absurdes (plus de 30 outils).
        tools = axis3.tool_count_bands(df)
        shown = tools[tools["reliable"]]
        st.subheader("Number of distinct AI tools used in a typical week")
        if shown.empty:
            st.warning(f"Not enough responses (threshold: {MIN_SAMPLE_SIZE} per group).")
        else:
            fig = px.bar(
                shown,
                x="band",
                y="share",
                color=GROUP_COLUMN,
                barmode="group",
                category_orders={"band": [b[2] for b in axis3.TOOL_COUNT_BANDS], GROUP_COLUMN: group_order(df)},
                labels={"share": "% of respondents to the question", "band": "AI tools per week", GROUP_COLUMN: ""},
            )
            # Force l'axe x à être du texte ("0", "1", "4-5"...) et pas des nombres.
            fig.update_xaxes(type="category")
            st.plotly_chart(fig, width="stretch")
            population_caption(df, responses(tools), filter_labels)
            st.caption(
                f"Base: respondents to the question ({group_sizes(shown)}). "
                f"Answers above {axis3.TOOL_COUNT_MAX} tools removed as implausible."
            )
            hidden_note(tools)
            # Phrase "Reading" : % de personnes qui utilisent au plus 1 outil (tranches "0" + "1").
            one_tool = shown[shown["band"].isin(["0", "1"])].groupby(GROUP_COLUMN)["share"].sum()
            if GROUP_FRANCE in one_tool and len(one_tool) > 1:
                other = [g for g in one_tool.index if g != GROUP_FRANCE][0]
                st.markdown(
                    f"**Reading:** {one_tool[GROUP_FRANCE]:.0f}% of French respondents use at most one AI tool "
                    f"per week, vs {one_tool[other]:.0f}% for {other}. Fewer tools also means fewer tasks covered: "
                    "see axis 1 for how companies choose and approve tools."
                )

# === 6. BAS DE PAGE : la recommandation pour le responsable technique ===
st.divider()
st.markdown(
    "**For the head of engineering:** start the roll-out with the tasks French developers already accept "
    "(code, debugging, tests, documentation), then work on the knowledge tasks where they lag behind "
    "(internal search, onboarding) with approved tools connected to internal sources."
)
