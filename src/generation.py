import re
import time

import httpx

from recherche import rechercher

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"
MODELE_LLM = "qwen2.5:3b"
PHRASE_REFUS = "Je ne trouve pas cette information dans les documents."

CONSIGNE = (
    "Tu es un assistant d'analyse pour des auditeurs. "
    "Réponds uniquement à partir des extraits fournis, jamais avec tes propres connaissances. "
    "Après chaque information, cite le numéro de l'extrait entre crochets, par exemple [1]. "
    "Recopie les chiffres exactement comme dans les extraits. "
    "Si les extraits ne contiennent pas la réponse, réponds exactement : "
    f"« {PHRASE_REFUS} » "
    "Réponds en français, de façon concise."
)


def construire_prompt(question, passages):
    """Assemble les extraits numérotés et la question."""
    blocs = []
    for numero, passage in enumerate(passages, start=1):
        blocs.append(f"[{numero}] (source : {passage['source']})\n{passage['texte']}")
    extraits = "\n\n".join(blocs)
    return f"Extraits :\n\n{extraits}\n\nQuestion : {question}"


def sources_citees(reponse, passages):
    """Ne garde que les passages dont le numéro [n] apparaît dans la réponse."""
    if PHRASE_REFUS in reponse:
        return []
    numeros = {int(n) for n in re.findall(r"\[(\d+)\]", reponse)}
    return [(n, p) for n, p in enumerate(passages, start=1) if n in numeros]


def repondre(question, k=3):
    """Cherche les passages, puis demande au LLM une réponse sourcée."""
    passages = rechercher(question, k=k)
    messages = [
        {"role": "system", "content": CONSIGNE},
        {"role": "user", "content": construire_prompt(question, passages)},
    ]
    reponse = httpx.post(OLLAMA_CHAT_URL, json={
        "model": MODELE_LLM,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0, "num_ctx": 4096},
    }, timeout=600)
    reponse.raise_for_status()
    texte = reponse.json()["message"]["content"]
    return {"reponse": texte, "sources": sources_citees(texte, passages)}  # NOUVEAU


if __name__ == "__main__":
    questions = [
        "Combien coûte le projet SIRHEN ?",
        "Combien coûte le crédit d'impôt recherche ?",
        "Quel est le budget de la NASA ?",
    ]
    for question in questions:
        debut = time.perf_counter()
        resultat = repondre(question)
        duree = time.perf_counter() - debut
        print(f"\n=== {question}  ({duree:.0f} s)")
        print(resultat["reponse"])
        if not resultat["sources"]:  # NOUVEAU
            print("Sources : aucune")
        else:
            print("Sources :")
            for numero, p in resultat["sources"]:  # NOUVEAU : couple (numéro, passage)
                print(f"  [{numero}] {p['source']}")