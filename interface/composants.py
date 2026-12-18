"""
composants.py — Les morceaux d'interface réutilisés par plusieurs pages.

Convention de la formation : une fonction qui DESSINE quelque chose commence par st_,
pour la distinguer des fonctions de Streamlit et des fonctions qui ne font que calculer.
Uniquement des composants de Streamlit : pas de HTML, pas de CSS.
"""

from datetime import date

import altair as alt
import streamlit as st

from carnet import CATEGORIES
from interface.reglages import lister_couleurs

# Comment chaque colonne des tableaux s'affiche. La catégorie apparaît comme une pastille
# de couleur (la même couleur que dans les graphiques).
COLONNES_TABLEAU = {
    "N°": st.column_config.NumberColumn("N°", width="small"),
    "Date": st.column_config.DateColumn("Date", format="DD/MM/YYYY", width="small"),
    "Catégorie": st.column_config.MultiselectColumn("Catégorie", options=CATEGORIES,
                                                    color=lister_couleurs(), width="small"),
    "Libellé": st.column_config.TextColumn("Libellé"),
    "Montant": st.column_config.NumberColumn("Montant", format="%.2f €", width="small"),
}


def st_entete(titre, sous_titre):
    """Le titre de la page et une ligne d'explication en dessous."""
    st.title(titre)
    st.caption(sous_titre)


# ----------------------------------------------------------------------------
# Tableaux de dépenses
# ----------------------------------------------------------------------------

def preparer_lignes(numerotees, pastille=True):
    """[(numéro, dépense), ...] -> une liste de dictionnaires, une ligne par dépense.
    pastille=True : la catégorie est mise dans une liste, ce qui l'affiche en pastille de couleur.
    pastille=False : la catégorie reste un texte (pour le tableau modifiable)."""
    lignes = []
    for numero, depense in numerotees:
        categorie = depense.categorie
        if pastille:
            categorie = [depense.categorie]
        lignes.append({
            "N°": numero,
            "Date": date.fromisoformat(depense.date),
            "Catégorie": categorie,
            "Libellé": depense.libelle,
            "Montant": depense.montant,
        })
    return lignes


def st_tableau_depenses(depenses, hauteur="auto"):
    """Un tableau simple, en lecture seule (on peut trier en cliquant sur une colonne)."""
    numerotees = []
    for i, depense in enumerate(depenses, start=1):
        numerotees.append((i, depense))
    st.dataframe(preparer_lignes(numerotees), column_order=["Date", "Catégorie", "Libellé", "Montant"],
                 column_config=COLONNES_TABLEAU, hide_index=True, height=hauteur)


def st_repartition(carnet):
    """La répartition par catégorie : pastille, montant, et part du total en barre."""
    lignes = []
    for categorie, (somme, part) in carnet.repartition_en_pourcentage().items():
        lignes.append({"Catégorie": [categorie], "Montant": somme, "Part": part})
    st.dataframe(lignes, hide_index=True, column_config={
        "Catégorie": COLONNES_TABLEAU["Catégorie"],
        "Montant": st.column_config.NumberColumn("Montant", format="%.2f €"),
        "Part": st.column_config.ProgressColumn("Part du total", format="%.0f %%",
                                                min_value=0, max_value=100),
    })


# ----------------------------------------------------------------------------
# Graphique par catégorie, sur lequel on peut cliquer (le filtrage croisé de la formation)
# ----------------------------------------------------------------------------

def st_graphique_categories(carnet, cle):
    """Barres horizontales, une couleur par catégorie.
    Cliquer sur une barre la sélectionne : renvoie la catégorie choisie, ou None."""
    donnees = []
    for categorie, somme in carnet.par_categorie().items():
        donnees.append({"Catégorie": categorie, "Montant": round(somme, 2)})

    choix = alt.selection_point(fields=["Catégorie"], name="choix")
    graphique = (
        alt.Chart(alt.Data(values=donnees))
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X("Montant:Q", title="Montant (€)"),
            y=alt.Y("Catégorie:N", sort="-x", title=None),
            color=alt.Color("Catégorie:N", legend=None,
                            scale=alt.Scale(domain=CATEGORIES, range=lister_couleurs())),
            opacity=alt.condition(choix, alt.value(1), alt.value(0.3)),   # les autres pâlissent
            tooltip=["Catégorie:N", alt.Tooltip("Montant:Q", format=".2f")],
        )
        .add_params(choix)
        .properties(height=230)
    )
    evenement = st.altair_chart(graphique, on_select="rerun", key=cle)

    selection = evenement.selection.get("choix", [])
    if len(selection) == 0:
        return None
    return selection[0].get("Catégorie")


def st_barres_par_categorie(lignes, axe, ordre, hauteur=300):
    """Barres empilées : une barre par jour (ou par mois), découpée par catégorie, en couleur.
    lignes : [{axe: 'oct. 26', 'Catégorie': 'Courses', 'Montant': 12.5}, ...]
    ordre  : toutes les valeurs de l'axe, dans l'ordre (les jours sans dépense restent visibles)."""
    graphique = (
        alt.Chart(alt.Data(values=lignes))
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X(f"{axe}:N", sort=ordre, scale=alt.Scale(domain=ordre), title=None),
            y=alt.Y("sum(Montant):Q", title="€"),
            color=alt.Color("Catégorie:N", title=None, legend=alt.Legend(orient="bottom"),
                            scale=alt.Scale(domain=CATEGORIES, range=lister_couleurs())),
            tooltip=[f"{axe}:N", "Catégorie:N", alt.Tooltip("sum(Montant):Q", title="Montant", format=".2f")],
        )
        .properties(height=hauteur)
    )
    st.altair_chart(graphique)
