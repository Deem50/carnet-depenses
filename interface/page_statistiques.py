"""Page « Statistiques » : chiffres clés, et une analyse par catégorie en cliquant sur le graphique."""

import streamlit as st

from affichage import euros
from interface.composants import st_entete, st_graphique_categories, st_repartition, st_tableau_depenses
from interface.etat import carnet_actuel
from interface.page_accueil import afficher_evolution_par_mois
from interface.reglages import HAUTEUR_CARTE, NOMBRE_PLUS_GROSSES


def afficher_chiffres_cles(carnet):
    totaux_mensuels = list(carnet.total_par_mois().values())
    colonnes = st.columns(4)
    colonnes[0].metric("Total", euros(carnet.calculer_total()), border=True, height=HAUTEUR_CARTE,
                       icon=":material/payments:")
    colonnes[1].metric("Nombre de dépenses", len(carnet), border=True, height=HAUTEUR_CARTE,
                       icon=":material/receipt_long:")
    colonnes[2].metric("Dépense moyenne", euros(carnet.calculer_moyenne()), border=True,
                       height=HAUTEUR_CARTE, icon=":material/functions:")
    colonnes[3].metric("Moyenne par mois", euros(carnet.calculer_total() / len(totaux_mensuels)),
                       border=True, height=HAUTEUR_CARTE, icon=":material/calendar_month:",
                       chart_data=totaux_mensuels, chart_type="area")


def afficher_detail(carnet, categorie):
    """La colonne de droite : la catégorie cliquée, ou les plus grosses dépenses du carnet."""
    with st.container(border=True):
        if categorie is None:
            st.subheader(f":orange[:material/trending_up:] Les {NOMBRE_PLUS_GROSSES} plus grosses dépenses")
            st.caption("Cliquez sur une barre du graphique pour analyser une catégorie.")
            st_tableau_depenses(carnet.plus_grosses(NOMBRE_PLUS_GROSSES))
            return

        selection = carnet.filtrer(categorie=categorie)
        part = selection.calculer_total() / carnet.calculer_total() * 100
        st.subheader(f":violet[:material/filter_alt:] {categorie}")
        st.caption("Cliquez à nouveau sur la barre, ou dans le vide, pour revenir à la vue générale.")
        gauche, milieu, droite = st.columns(3)
        gauche.metric("Total", euros(selection.calculer_total()))
        milieu.metric("Part du carnet", f"{part:.0f} %")
        droite.metric("Dépenses", len(selection))
        st_tableau_depenses(selection.recentes(len(selection)), hauteur=250)


def afficher_statistiques():
    carnet = carnet_actuel()
    st_entete("Statistiques", "Cliquez sur une catégorie du graphique pour voir son détail à droite.")
    if len(carnet) == 0:
        st.info("Pas encore de données à analyser.", icon=":material/info:")
        return

    afficher_chiffres_cles(carnet)

    gauche, droite = st.columns(2)
    with gauche:
        with st.container(border=True):
            st.subheader(":blue[:material/category:] Par catégorie")
            categorie = st_graphique_categories(carnet, cle="graphique_categories")
            st_repartition(carnet)
    with droite:
        afficher_detail(carnet, categorie)

    with st.container(border=True):
        st.subheader(":green[:material/calendar_month:] Mois par mois")
        afficher_evolution_par_mois(carnet, cle="statistiques_mois")
