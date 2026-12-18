"""Page « Vue d'ensemble » : le tableau de bord du mois en cours."""

from datetime import date, timedelta

import streamlit as st

from affichage import euros, nom_court_du_mois, nom_du_mois, nom_du_mois_seul
from carnet import ErreurCarnet, mois_precedent
from interface.composants import st_barres_par_categorie, st_entete, st_repartition, st_tableau_depenses
from interface.etat import carnet_actuel, enregistrer
from interface.exemples import creer_exemples
from interface.reglages import HAUTEUR_CARTE, NOMBRE_DERNIERES



def calculer_periode(carnet, periode):
    """Le carnet limité au mois en cours, à l'année en cours, ou entier."""
    aujourdhui = date.today().isoformat()
    if periode == "Ce mois":
        return carnet.filtrer(date_debut=aujourdhui[:7] + "-01", date_fin=aujourdhui[:7] + "-31")
    if periode == "Cette année":
        return carnet.filtrer(date_debut=aujourdhui[:4] + "-01-01", date_fin=aujourdhui[:4] + "-12-31")
    return carnet


# ----------------------------------------------------------------------------
# Les blocs de la page
# ----------------------------------------------------------------------------

def afficher_carnet_vide(carnet):
    with st.container(border=True):
        st.subheader("Le carnet est vide")
        st.write("Ajoutez une première dépense dans la page **Ajouter**, ou chargez "
                 "quelques exemples pour découvrir l'application avec des données.")
        if st.button("Charger des exemples", type="primary", icon=":material/auto_awesome:"):
            creer_exemples(carnet)
            enregistrer("Exemples ajoutés.")
            st.rerun()


def afficher_indicateurs(carnet, mois):
    """Les quatre chiffres clés du haut de page."""
    ce_mois = carnet.depense_du_mois(mois)
    mois_avant = carnet.depense_du_mois(mois_precedent(mois))
    variation = None
    if mois_avant > 0:
        variation = f"{(ce_mois - mois_avant) / mois_avant * 100:+.1f} % vs {nom_du_mois_seul(mois_precedent(mois))}"

    # La mini-courbe sous le premier chiffre : le total de chaque mois
    totaux_mensuels = list(carnet.total_par_mois().values())

    colonnes = st.columns(4)
    # delta_color="inverse" : dépenser PLUS s'affiche en rouge, dépenser MOINS en vert.
    # height=HAUTEUR_CARTE : les quatre cartes ont la même hauteur, avec ou sans mini-courbe.
    colonnes[0].metric(f"Dépensé en {nom_du_mois_seul(mois)}", euros(ce_mois),
                       delta=variation, delta_color="inverse", border=True, height=HAUTEUR_CARTE,
                       chart_data=totaux_mensuels, chart_type="area", icon=":material/payments:")

    reste = carnet.reste_du_budget(mois)
    if reste is None:
        colonnes[1].metric("Reste du budget", "Non défini", delta="fixez-le plus bas", delta_color="off",
                           delta_arrow="off", border=True, height=HAUTEUR_CARTE, icon=":material/savings:")
    else:
        colonnes[1].metric("Reste du budget", euros(reste), delta=f"sur {euros(carnet.budget)}",
                           delta_color="off", delta_arrow="off", border=True, height=HAUTEUR_CARTE,
                           icon=":material/savings:")

    colonnes[2].metric("Dépense moyenne", euros(carnet.calculer_moyenne()),
                       delta=f"sur {len(carnet)} dépenses", delta_color="off", delta_arrow="off",
                       border=True, height=HAUTEUR_CARTE, icon=":material/functions:")

    plus_grosse = carnet.plus_grosse_depense()
    colonnes[3].metric("Plus grosse dépense", euros(plus_grosse.montant), delta=plus_grosse.libelle,
                       delta_color="off", delta_arrow="off", border=True, height=HAUTEUR_CARTE,
                       icon=":material/trending_up:")


def afficher_evolution(carnet):
    with st.container(border=True):
        st.subheader(":blue[:material/bar_chart:] Évolution des dépenses")
        mode = st.segmented_control("Affichage", ["Par jour", "Par mois"], default="Par jour",
                                    required=True, label_visibility="collapsed")
        if mode == "Par jour":
            afficher_evolution_par_jour(carnet)
        else:
            afficher_evolution_par_mois(carnet)


def afficher_evolution_par_jour(carnet):
    """Les 30 jours qui finissent à la dernière dépense, une couleur par catégorie."""
    fin = date.fromisoformat(carnet.recentes(1)[0].date)
    debut = fin - timedelta(days=29)
    jours = []
    for ecart in range(29, -1, -1):
        jours.append((fin - timedelta(days=ecart)).strftime("%d/%m"))     # '17/12'
    lignes = []
    for depense in carnet.filtrer(date_debut=debut.isoformat(), date_fin=fin.isoformat()):
        jour = date.fromisoformat(depense.date).strftime("%d/%m")
        lignes.append({"Jour": jour, "Catégorie": depense.categorie, "Montant": depense.montant})
    st_barres_par_categorie(lignes, "Jour", jours)


def afficher_evolution_par_mois(carnet):
    """Une barre par mois, une couleur par catégorie."""
    mois_affiches = []
    lignes = []
    for depense in carnet:
        lignes.append({"Mois": nom_court_du_mois(depense.date[:7]), "Catégorie": depense.categorie,
                       "Montant": depense.montant})
    for mois in carnet.total_par_mois():                             # déjà trié par date
        mois_affiches.append(nom_court_du_mois(mois))
    st_barres_par_categorie(lignes, "Mois", mois_affiches)


def afficher_repartition(carnet):
    with st.container(border=True):
        st.subheader(":violet[:material/donut_large:] Répartition par catégorie")
        periode = st.segmented_control("Période", ["Ce mois", "Cette année", "Tout"],
                                       default="Cette année", required=True,
                                       label_visibility="collapsed")
        selection = calculer_periode(carnet, periode)
        if len(selection) == 0:
            st.caption("Aucune dépense sur cette période.")
        else:
            st_repartition(selection)
            st.caption(f"Total de la période : **{euros(selection.calculer_total())}**")


def afficher_budget(carnet, mois):
    with st.container(border=True):
        st.subheader(":orange[:material/savings:] Budget mensuel")
        ce_mois = carnet.depense_du_mois(mois)
        if carnet.budget > 0:
            part = ce_mois / carnet.budget
            st.progress(min(part, 1.0), text=f"{euros(ce_mois)} dépensés sur {euros(carnet.budget)} "
                                             f"({part * 100:.0f} %)")
            if part >= 1:
                st.warning(f"Budget dépassé de {euros(ce_mois - carnet.budget)}.", icon=":material/warning:")
        else:
            st.caption("Aucun budget défini pour l'instant.")

        with st.form("formulaire_budget", border=False):
            nouveau = st.number_input("Budget mensuel (€)", min_value=0.0, step=50.0,
                                      value=float(carnet.budget), format="%.2f")
            if st.form_submit_button("Enregistrer le budget", type="primary", width="stretch"):
                try:
                    carnet.definir_budget(nouveau)
                except ErreurCarnet as erreur:
                    st.error(str(erreur))
                    return
                enregistrer("Budget enregistré.")
                st.rerun()


# ----------------------------------------------------------------------------
# La page
# ----------------------------------------------------------------------------

def afficher_accueil():
    carnet = carnet_actuel()
    mois = date.today().isoformat()[:7]

    if len(carnet) == 0:
        st_entete(nom_du_mois(mois).capitalize(), "Aucune dépense enregistrée.")
        afficher_carnet_vide(carnet)
        return

    du_mois = carnet.filtrer(date_debut=mois + "-01", date_fin=mois + "-31")
    st_entete(nom_du_mois(mois).capitalize(),
              f"{len(du_mois)} dépense(s) ce mois-ci · {euros(carnet.calculer_total())} au total dans le carnet")

    afficher_indicateurs(carnet, mois)

    gauche, droite = st.columns([3, 2])
    with gauche:
        afficher_evolution(carnet)
    with droite:
        afficher_repartition(carnet)

    gauche, droite = st.columns([3, 2])
    with gauche:
        with st.container(border=True):
            st.subheader(":green[:material/receipt_long:] Dernières dépenses")
            st_tableau_depenses(carnet.recentes(NOMBRE_DERNIERES))
    with droite:
        afficher_budget(carnet, mois)
