"""Page « Assistant » : le chatbot (les réponses viennent de assistant.py)."""

import streamlit as st

import assistant
from interface.composants import st_entete
from interface.etat import carnet_actuel


def afficher_assistant():
    carnet = carnet_actuel()
    st_entete("Assistant", "Questions sur l'application ou sur vos dépenses.")

    # L'historique de la conversation : une liste de (qui parle, texte)
    if "messages" not in st.session_state:
        st.session_state["messages"] = [("assistant", assistant.ACCUEIL)]
    messages = st.session_state["messages"]

    for role, texte in messages:
        with st.chat_message(role):
            st.markdown(texte)

    # Des questions toutes prêtes, en boutons
    question = None
    with st.container(horizontal=True):
        for i, suggestion in enumerate(assistant.SUGGESTIONS):
            if st.button(suggestion, key=f"suggestion_{i}"):
                question = suggestion

    saisie = st.chat_input("Votre question")
    if saisie:
        question = saisie

    if question:
        messages.append(("user", question))
        messages.append(("assistant", assistant.repondre(question, carnet)))
        st.rerun()

    if len(messages) > 1 and st.button("Effacer la conversation", icon=":material/delete_sweep:"):
        st.session_state["messages"] = [("assistant", assistant.ACCUEIL)]
        st.rerun()
