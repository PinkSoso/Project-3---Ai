import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.title("RAG Audit")
st.caption("Questions sur des rapports publics de la Cour des comptes, avec sources citées.")

try:
    httpx.get(f"{API_URL}/health", timeout=5).raise_for_status()
    st.success("API connectée")
except httpx.HTTPError:
    st.error("API injoignable : lance d'abord uvicorn.")
    st.stop()


def afficher(message):
    """Affiche une bulle de chat, avec ses sources dépliables s'il y en a."""
    with st.chat_message(message["role"]):
        st.write(message["contenu"])
        for s in message.get("sources", []):
            with st.expander(f"[{s['numero']}] {s['source']}"):
                st.write(s["extrait"])


# NOUVEAU : la mémoire de la conversation, créée une seule fois
if "messages" not in st.session_state:
    st.session_state.messages = []

# NOUVEAU : on réaffiche tout l'historique à chaque relance
for message in st.session_state.messages:
    afficher(message)

question = st.chat_input("Pose ta question sur les documents")

if question:
    message_user = {"role": "user", "contenu": question}
    st.session_state.messages.append(message_user)
    afficher(message_user)

    with st.spinner("Recherche dans les documents et rédaction de la réponse…"):
        try:
            r = httpx.post(f"{API_URL}/ask", json={"question": question}, timeout=600)
            r.raise_for_status()
            donnees = r.json()
            message_ia = {"role": "assistant", "contenu": donnees["reponse"],
                          "sources": donnees["sources"]}
        except httpx.HTTPStatusError as e:
            message_ia = {"role": "assistant",
                          "contenu": f"L'API a refusé la demande (code {e.response.status_code})."}
        except httpx.HTTPError:
            message_ia = {"role": "assistant",
                          "contenu": "Pas de réponse de l'API (délai dépassé ou API arrêtée)."}

    st.session_state.messages.append(message_ia)
    afficher(message_ia)