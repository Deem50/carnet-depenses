"""
etat.py — Le carnet pendant que l'application tourne.

Streamlit relance tout le script à chaque clic. Pour ne pas relire le fichier à chaque fois,
le carnet est gardé dans st.session_state (la mémoire de l'onglet), et sauvegardé sur le
disque après CHAQUE modification.
"""

import streamlit as st

from carnet import Carnet


def carnet_actuel():
    """Le carnet en mémoire, chargé une seule fois depuis le JSON au démarrage."""
    if "carnet" not in st.session_state:
        mon_carnet = Carnet()
        mon_carnet.charger()
        st.session_state["carnet"] = mon_carnet
    return st.session_state["carnet"]


def enregistrer(texte_succes=None):
    """À appeler après chaque modification. Renvoie True si l'écriture a réussi."""
    try:
        carnet_actuel().sauvegarder()
    except OSError as erreur:
        st.session_state["erreur_ecriture"] = (
            f"La modification n'a pas pu être enregistrée sur le disque ({erreur.strerror}). "
            "Vérifiez que le dossier donnees/ n'est pas ouvert dans un autre programme.")
        return False
    st.session_state.pop("erreur_ecriture", None)
    if texte_succes:
        message(texte_succes)
    return True


def message(texte):
    """Garde un message pour l'afficher après le rechargement de la page."""
    st.session_state["flash"] = texte


def afficher_messages_en_attente():
    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"))
    if "erreur_ecriture" in st.session_state:
        st.error(st.session_state["erreur_ecriture"])
