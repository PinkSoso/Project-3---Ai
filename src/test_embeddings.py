import math
import httpx

OLLAMA_URL = "http://localhost:11434/api/embed"


def vectoriser(textes):
    """Demande à Ollama les embeddings d'une liste de textes."""
    reponse = httpx.post(OLLAMA_URL, json={"model": "bge-m3", "input": textes}, timeout=120)
    reponse.raise_for_status()
    return reponse.json()["embeddings"]


def similarite_cosinus(a, b):
    produit = sum(x * y for x, y in zip(a, b))
    norme_a = math.sqrt(sum(x * x for x in a))
    norme_b = math.sqrt(sum(y * y for y in b))
    return produit / (norme_a * norme_b)


question = "Combien coûte le projet SIRHEN ?"
documents = [
    "Projet numérique de l'État : SIRHEN. Ministère porteur : Ministère de l'Education Nationale. Coût estimé : 496,48 M€.",
    "Projet numérique de l'État : SI SAMU. Ministère porteur : Ministère chargé des Affaires Sociales. Coût estimé : 290,30 M€.",
    "Il existe aujourd'hui près de 1 200 unités mixtes de recherche en France.",
]

vecteurs = vectoriser([question] + documents)
print("Taille d'un vecteur :", len(vecteurs[0]))

for doc, vecteur in zip(documents, vecteurs[1:]):
    score = similarite_cosinus(vecteurs[0], vecteur)
    print(f"{score:.3f}  {doc[:60]}...")