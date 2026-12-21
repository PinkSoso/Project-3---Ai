import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"

DOCUMENTS = [
    ("rapport_cdc.pdf", "Rapport de la Cour des comptes"),
    ("rapport_ia.pdf", "Rapport sur la stratégie nationale en IA"),
    ("projets_numeriques.csv", "47 grands projets numériques de l'État"),
]

EXEMPLES = [
    "Combien coûte le projet SIRHEN ?",
    "Combien coûte le crédit d'impôt recherche ?",
    "Quelle est la durée du projet SI SAMU ?",
    "Quel est le budget de la NASA ?",
]

# Doit être le tout premier appel Streamlit du script
st.set_page_config(page_title="RAG Audit", page_icon="📑")


def afficher(message):
    """Affiche une bulle de chat, avec ses sources dépliables s'il y en a."""
    with st.chat_message(message["role"]):
        st.write(message["contenu"])
        for s in message.get("sources", []):
            with st.expander(f"[{s['numero']}] {s['source']}"):
                st.write(s["extrait"])


if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- Barre latérale ----------
with st.sidebar:
    st.header("RAG Audit")

    try:
        httpx.get(f"{API_URL}/health", timeout=5).raise_for_status()
        st.caption("🟢 API connectée")
        api_ok = True
    except httpx.HTTPError:
        st.error("API injoignable : lance d'abord uvicorn.")
        api_ok = False

    st.subheader("Documents indexés")
    for fichier, description in DOCUMENTS:
        st.markdown(f"**{fichier}**  \n{description}")

    st.subheader("Exemples de questions")
    exemple = None
    for q in EXEMPLES:
        if st.button(q):
            exemple = q

    st.divider()
    if st.button("Effacer la conversation"):
        st.session_state.messages = []

    st.caption("Modèle : qwen2.5:3b · Recherche : bge-m3 + ChromaDB · 3 extraits")

# ---------- Zone principale ----------
st.title("Assistant d'analyse des rapports publics")
st.caption("Chaque réponse cite ses sources : déplie-les pour vérifier l'extrait exact.")

if not api_ok:
    st.stop()

for message in st.session_state.messages:
    afficher(message)

question = st.chat_input("Pose ta question sur les documents") or exemple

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