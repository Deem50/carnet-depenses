"""
filtre.py — Le filtre partagé entre les graphiques d'une page (le « filtrage croisé »).

Quand on clique sur un graphique ou sur une ligne de tableau, ce clic devient LE filtre de la page,
et tous les autres blocs s'y adaptent. Le filtre est un dictionnaire :
    {"categorie": "Courses" ou None, "debut": "2026-12-05" ou None, "fin": ... , "description": "Courses · 05/12"}

Brancher un nouveau graphique : il suffit qu'il appelle prendre_en_compte() avec le filtre
correspondant au clic, puis qu'il lise lire_filtre() pour s'adapter. Rien d'autre à modifier.
"""

import streamlit as st

CLE_FILTRE = "filtre_croise"
CLE_VERSION = "version_filtre"


def lire_filtre():
    """Le filtre actif, ou None s'il n'y en a pas."""
    return st.session_state.get(CLE_FILTRE)


def lire_version():
    """Un numéro à mettre dans la clé des graphiques : il change quand on efface le filtre,
    ce qui remet à zéro la sélection affichée sur chaque graphique."""
    return st.session_state.get(CLE_VERSION, 0)


def creer_filtre(categorie=None, debut=None, fin=None, description=""):
    return {"categorie": categorie, "debut": debut, "fin": fin, "description": description}


def appliquer_filtre(carnet, filtre=None):
    """Le carnet limité au filtre (le carnet entier s'il n'y a pas de filtre)."""
    if filtre is None:
        filtre = lire_filtre()
    if filtre is None:
        return carnet
    return carnet.filtrer(categorie=filtre["categorie"], date_debut=filtre["debut"], date_fin=filtre["fin"])


def prendre_en_compte(cle, nouveau):
    """À appeler par un graphique ou un tableau, avec le filtre que représente sa sélection
    (None si rien n'est sélectionné). Un clic NOUVEAU devient le filtre de la page ;
    désélectionner efface le filtre, s'il venait de ce même graphique."""
    dernier = st.session_state.get("dernier_clic_" + cle)
    if nouveau == dernier:
        return                                          # rien n'a changé sur ce graphique
    st.session_state["dernier_clic_" + cle] = nouveau
    if nouveau is not None:
        st.session_state[CLE_FILTRE] = nouveau
    elif lire_filtre() == dernier:
        st.session_state.pop(CLE_FILTRE, None)
    st.rerun()                                          # les blocs déjà dessinés se redessinent


def effacer_filtre():
    st.session_state.pop(CLE_FILTRE, None)
    st.session_state[CLE_VERSION] = lire_version() + 1
    for cle in list(st.session_state.keys()):
        if str(cle).startswith("dernier_clic_"):
            del st.session_state[cle]


def st_bandeau_filtre():
    """Le rappel du filtre actif, avec un bouton pour l'effacer."""
    filtre = lire_filtre()
    if filtre is None:
        st.caption(":material/touch_app: Astuce : cliquez sur une barre du graphique ou sur une "
                   "catégorie du tableau pour filtrer toute la page.")
        return
    with st.container(border=True, horizontal=True, vertical_alignment="center"):
        st.markdown(f":violet[:material/filter_alt:] **Filtre : {filtre['description']}** "
                    "— les graphiques et la liste ci-dessous n'affichent que cette sélection.")
        if st.button("Effacer le filtre", icon=":material/filter_alt_off:", type="primary"):
            effacer_filtre()
            st.rerun()
