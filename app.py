"""
app.py — Le carnet de dépenses en interface graphique (Streamlit).

Lancer :   streamlit run app.py

Ce fichier ne fait que monter l'application : la configuration, le menu et la page choisie.
Les pages sont dans interface/, la logique dans carnet.py, le thème dans .streamlit/config.toml.
Ajouter une page : écrire sa fonction dans interface/page_xxx.py, puis une ligne st.Page ci-dessous.
"""

import streamlit as st

from carnet import FICHIER_ABIME
from interface.etat import afficher_messages_en_attente, carnet_actuel
from interface.page_accueil import afficher_accueil
from interface.page_ajouter import afficher_ajouter
from interface.page_assistant import afficher_assistant
from interface.page_carnet import afficher_carnet
from interface.page_donnees import afficher_donnees
from interface.page_statistiques import afficher_statistiques
from interface.reglages import NOM_APPLICATION, PAGE_CONFIG

st.set_page_config(**PAGE_CONFIG)       # toujours la PREMIÈRE commande Streamlit

# Le menu, rangé par sections
navigation = st.navigation({
    "Suivi": [
        st.Page(afficher_accueil, title="Vue d'ensemble", icon=":material/dashboard:", default=True),
        st.Page(afficher_statistiques, title="Statistiques", icon=":material/bar_chart:", url_path="statistiques"),
    ],
    "Gestion": [
        st.Page(afficher_ajouter, title="Ajouter", icon=":material/add_circle:", url_path="ajouter"),
        st.Page(afficher_carnet, title="Carnet", icon=":material/menu_book:", url_path="carnet"),
        st.Page(afficher_donnees, title="Données", icon=":material/folder_open:", url_path="donnees"),
    ],
    "Aide": [
        st.Page(afficher_assistant, title="Assistant", icon=":material/chat:", url_path="assistant"),
    ],
})

with st.sidebar:
    st.caption(f"**{NOM_APPLICATION}** · {len(carnet_actuel())} dépense(s)  \n"
               "Sauvegarde automatique dans donnees/")

afficher_messages_en_attente()          # « Dépense ajoutée », erreur d'écriture…
if FICHIER_ABIME.exists() and "avis_fichier_vu" not in st.session_state:
    st.info(f"Un fichier de données abîmé a été mis de côté : donnees/{FICHIER_ABIME.name}. "
            "Les dépenses lisibles ont été gardées.", icon=":material/info:")
    st.session_state["avis_fichier_vu"] = True

navigation.run()
