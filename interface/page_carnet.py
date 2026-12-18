"""Page « Carnet » : toutes les dépenses, à rechercher, filtrer, modifier et supprimer."""

import streamlit as st

from affichage import euros, nom_du_mois
from carnet import CATEGORIES, LIBELLE_MAX, MONTANT_MAX, ErreurCarnet
from interface.composants import preparer_lignes, st_entete
from interface.etat import carnet_actuel, enregistrer

TOUTES = "Toutes"
TOUS_LES_MOIS = "Tous les mois"

# Les colonnes du tableau modifiable. N° ne se modifie pas : c'est lui qui retrouve la dépense.
COLONNES_EDITEUR = {
    "N°": st.column_config.NumberColumn("N°", width="small", disabled=True),
    "Date": st.column_config.DateColumn("Date", format="DD/MM/YYYY", width="small", required=True),
    "Catégorie": st.column_config.SelectboxColumn("Catégorie", options=CATEGORIES, width="small", required=True),
    "Libellé": st.column_config.TextColumn("Libellé", required=True, max_chars=LIBELLE_MAX),
    "Montant": st.column_config.NumberColumn("Montant", format="%.2f €", min_value=0.01, max_value=MONTANT_MAX,
                                             width="small",
                                             required=True),
    "Supprimer": st.column_config.CheckboxColumn("Supprimer", width="small"),
}


def nommer_periode(choix):
    """Ce qu'affiche la liste « Période » : '2026-10' -> 'octobre 2026'."""
    if choix == TOUS_LES_MOIS:
        return choix
    return nom_du_mois(choix)


def lister_mois(carnet):
    """Les mois où il y a des dépenses, du plus récent au plus ancien."""
    mois = []
    for depense in carnet:
        if depense.date[:7] not in mois:
            mois.append(depense.date[:7])
    mois.sort(reverse=True)
    return mois


def afficher_filtres(carnet):
    """Affiche les filtres et renvoie le carnet filtré."""
    with st.container(border=True):
        col1, col2, col3 = st.columns([2, 1, 1])
        texte = col1.text_input("Rechercher", placeholder="Un mot du libellé", icon=":material/search:")
        categorie = col2.selectbox("Catégorie", [TOUTES] + CATEGORIES)
        mois = col3.selectbox("Période", [TOUS_LES_MOIS] + lister_mois(carnet), format_func=nommer_periode)

    if categorie == TOUTES:
        categorie = None
    debut = None
    fin = None
    if mois != TOUS_LES_MOIS:
        debut = mois + "-01"
        fin = mois + "-31"
    return carnet.filtrer(categorie, texte, debut, fin)


def preparer_lignes_modifiables(carnet, selection):
    """Une ligne par dépense, avec le numéro du carnet COMPLET et une case « Supprimer »."""
    lignes = preparer_lignes(carnet.numerotees(selection), pastille=False)
    for ligne in lignes:
        ligne["Supprimer"] = False
    return lignes


def comparer(avant, apres):
    """Compare les lignes avant et après modification.
    Renvoie (lignes modifiées, numéros à supprimer)."""
    modifiees = []
    a_supprimer = []
    for i in range(len(avant)):
        ligne = apres[i]
        if ligne["Supprimer"]:
            a_supprimer.append(ligne["N°"])
            continue
        for colonne in ["Date", "Catégorie", "Libellé", "Montant"]:
            if str(ligne[colonne]) != str(avant[i][colonne]):
                modifiees.append(ligne)
                break
    return modifiees, a_supprimer


def appliquer(carnet, modifiees, a_supprimer):
    """Enregistre les modifications, puis les suppressions. Renvoie la liste des erreurs."""
    erreurs = []
    for ligne in modifiees:
        try:
            carnet.modifier(ligne["N°"], ligne["Libellé"], ligne["Catégorie"], ligne["Montant"],
                            str(ligne["Date"])[:10])
        except ErreurCarnet as erreur:
            erreurs.append(f"Dépense n°{ligne['N°']} : {erreur}")
    # On supprime en partant du plus grand numéro : les numéros plus petits ne bougent pas.
    a_supprimer.sort(reverse=True)
    for numero in a_supprimer:
        carnet.supprimer(numero)
    return erreurs


def terminer(carnet, modifiees, a_supprimer):
    erreurs = appliquer(carnet, modifiees, a_supprimer)
    st.session_state["version_tableau"] = st.session_state.get("version_tableau", 0) + 1
    if len(erreurs) > 0:
        st.session_state["erreurs_modification"] = erreurs
    enregistrer(f"{len(modifiees) - len(erreurs)} dépense(s) modifiée(s), {len(a_supprimer)} supprimée(s).")
    st.rerun()


@st.dialog("Confirmer la suppression", icon=":material/delete:")
def confirmer(carnet, modifiees, a_supprimer, lignes):
    """La fenêtre qui s'ouvre avant toute suppression."""
    st.write(f"Vous allez supprimer **{len(a_supprimer)} dépense(s)** :")
    for ligne in lignes:
        if ligne["N°"] in a_supprimer:
            st.write(f"- n°{ligne['N°']} · {ligne['Libellé']} · {euros(ligne['Montant'])}")
    st.caption("Cette action est définitive.")
    gauche, droite = st.columns(2)
    if gauche.button("Annuler", width="stretch"):
        st.rerun()
    if droite.button("Supprimer", type="primary", width="stretch", icon=":material/delete:"):
        terminer(carnet, modifiees, a_supprimer)


def afficher_tableau(carnet, selection):
    lignes = preparer_lignes_modifiables(carnet, selection)
    version = st.session_state.get("version_tableau", 0)
    with st.container(border=True):
        st.subheader(f":blue[:material/edit_note:] {len(selection)} dépense(s)")
        st.caption(f"Total {euros(selection.calculer_total())} · moyenne {euros(selection.calculer_moyenne())}. "
                   "Double-cliquez sur une case pour la modifier, cochez « Supprimer » pour retirer une "
                   "dépense, puis enregistrez.")
        apres = st.data_editor(lignes, column_config=COLONNES_EDITEUR, hide_index=True,
                               key=f"tableau_{version}")      # nouvelle clé = tableau remis à zéro
        modifiees, a_supprimer = comparer(lignes, apres)

        if len(modifiees) == 0 and len(a_supprimer) == 0:
            st.button("Enregistrer les modifications", disabled=True, icon=":material/save:")
        elif st.button(f"Enregistrer ({len(modifiees)} modification(s), {len(a_supprimer)} suppression(s))",
                       type="primary", icon=":material/save:"):
            if len(a_supprimer) > 0:
                confirmer(carnet, modifiees, a_supprimer, lignes)
            else:
                terminer(carnet, modifiees, a_supprimer)


def afficher_carnet():
    carnet = carnet_actuel()
    st_entete("Carnet", f"{len(carnet)} dépense(s) · {euros(carnet.calculer_total())} au total")
    if "erreurs_modification" in st.session_state:
        for erreur in st.session_state.pop("erreurs_modification"):
            st.error(erreur, icon=":material/error:")
    if len(carnet) == 0:
        st.info("Le carnet est vide. Ajoutez une dépense pour commencer.", icon=":material/info:")
        return

    selection = afficher_filtres(carnet)
    if len(selection) == 0:
        st.info("Aucune dépense ne correspond à ces filtres.", icon=":material/filter_alt_off:")
        return
    afficher_tableau(carnet, selection)
