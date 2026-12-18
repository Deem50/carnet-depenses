"""Page « Ajouter » : le formulaire d'une nouvelle dépense."""

from datetime import date

import streamlit as st

from affichage import euros
from carnet import CATEGORIES, LIBELLE_MAX, MONTANT_MAX, ErreurCarnet
from interface.composants import st_entete, st_tableau_depenses
from interface.etat import carnet_actuel, enregistrer


def afficher_formulaire(carnet):
    """Le formulaire. La vérification des valeurs est faite par le Carnet (carnet.py) :
    une erreur affiche son message, qui dit quoi corriger."""
    # Le numéro du formulaire change après un ajout réussi : c'est ce qui vide les champs.
    if "numero_formulaire" not in st.session_state:
        st.session_state["numero_formulaire"] = 0
    numero = st.session_state["numero_formulaire"]

    with st.form(f"formulaire_ajout_{numero}"):
        libelle = st.text_input("Libellé", placeholder="Ex. Courses du samedi", max_chars=LIBELLE_MAX)
        gauche, droite = st.columns(2)
        categorie = gauche.selectbox("Catégorie", CATEGORIES)
        montant = droite.number_input("Montant (€)", min_value=0.0, max_value=float(MONTANT_MAX), step=0.50,
                                     format="%.2f")
        jour = st.date_input("Date", value=date.today(), format="DD/MM/YYYY")
        envoye = st.form_submit_button("Ajouter au carnet", type="primary", width="stretch",
                                       icon=":material/add:")

    if envoye:
        try:
            depense = carnet.ajouter(libelle, categorie, montant, jour.isoformat())
        except ErreurCarnet as erreur:
            st.error(str(erreur), icon=":material/error:")
            return
        st.session_state["numero_formulaire"] = numero + 1
        enregistrer(f"« {depense.libelle} » ajoutée : {euros(depense.montant)}.")
        st.rerun()


def afficher_ajouter():
    carnet = carnet_actuel()
    st_entete("Ajouter une dépense", "Libellé, catégorie, montant et date. "
                                     "La dépense est enregistrée tout de suite.")
    gauche, droite = st.columns([3, 2])
    with gauche:
        afficher_formulaire(carnet)
    with droite:
        with st.container(border=True):
            st.subheader(":green[:material/history:] Derniers ajouts")
            derniers = carnet.depenses[-5:]
            derniers.reverse()          # le plus récent en premier
            if len(derniers) == 0:
                st.caption("Rien pour l'instant.")
            else:
                st_tableau_depenses(derniers)
