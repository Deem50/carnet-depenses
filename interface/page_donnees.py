"""Page « Données » : export CSV, import CSV, vider le carnet."""

from datetime import date

import streamlit as st

from carnet import ErreurCarnet, lire_csv
from interface.composants import st_entete, st_tableau_depenses
from interface.etat import carnet_actuel, enregistrer


def afficher_export(carnet):
    with st.container(border=True):
        st.subheader(":green[:material/download:] Exporter en CSV")
        st.caption("Séparateur « ; » : le fichier s'ouvre directement dans Excel en français.")
        if len(carnet) == 0:
            st.caption("Le carnet est vide : rien à exporter.")
            return
        try:
            chemin = carnet.exporter_csv()          # écrit aussi donnees/export_depenses.csv
            with open(chemin, "rb") as f:
                contenu = f.read()
        except OSError as erreur:
            st.error(f"Écriture impossible ({erreur.strerror}) : fermez le fichier s'il est ouvert dans Excel.")
            return
        # La date dans le nom du fichier : deux exports ne s'écrasent pas dans Téléchargements
        st.download_button("Télécharger le CSV", data=contenu, file_name=f"depenses_{date.today().isoformat()}.csv",
                           mime="text/csv", type="primary", width="stretch", icon=":material/download:")


def afficher_import(carnet):
    with st.container(border=True):
        st.subheader(":blue[:material/upload:] Importer un CSV")
        st.caption("Colonnes : date ; categorie ; libelle ; montant. Les lignes invalides sont ignorées.")
        fichier = st.file_uploader("Fichier CSV", type="csv", label_visibility="collapsed")
        if fichier is None:
            return
        try:
            depenses, ignorees = lire_csv(fichier.getvalue())
        except ErreurCarnet as erreur:
            st.error(str(erreur))
            return
        if len(depenses) == 0:
            st.error("Aucune dépense valide dans ce fichier. Vérifiez les colonnes et le séparateur « ; ».")
            return

        message = f"{len(depenses)} dépense(s) valide(s) trouvée(s)."
        if ignorees > 0:
            message = message + f" {ignorees} ligne(s) invalide(s) ignorée(s)."
        st.success(message)
        with st.expander("Aperçu avant l'import"):
            st_tableau_depenses(depenses)
        if st.button("Ajouter ces dépenses au carnet", type="primary", icon=":material/upload:"):
            carnet.depenses.extend(depenses)
            enregistrer(f"{len(depenses)} dépense(s) importée(s).")
            st.rerun()


@st.dialog("Vider le carnet ?", icon=":material/warning:")
def confirmer_vidage(carnet):
    """La fenêtre de confirmation avant de tout effacer."""
    st.write(f"Les **{len(carnet)} dépenses** du carnet seront supprimées. Cette action est définitive.")
    st.caption("Conseil : téléchargez d'abord le CSV pour en garder une copie.")
    gauche, droite = st.columns(2)
    if gauche.button("Annuler", width="stretch"):
        st.rerun()
    if droite.button("Tout effacer", type="primary", width="stretch", icon=":material/delete_forever:"):
        carnet.vider()
        enregistrer("Carnet vidé.")
        st.rerun()


def afficher_vider(carnet):
    with st.container(border=True):
        st.subheader(":red[:material/delete_forever:] Vider le carnet")
        st.caption("Supprime toutes les dépenses. Une confirmation vous sera demandée.")
        if st.button("Vider le carnet", disabled=len(carnet) == 0, icon=":material/delete_forever:"):
            confirmer_vidage(carnet)


def afficher_donnees():
    carnet = carnet_actuel()
    st_entete("Données", "Exporter vers Excel, importer un fichier, ou repartir de zéro.")
    gauche, droite = st.columns(2)
    with gauche:
        afficher_export(carnet)
    with droite:
        afficher_import(carnet)
    afficher_vider(carnet)
