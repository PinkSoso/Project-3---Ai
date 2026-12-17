import chromadb

from indexation import DOSSIER_CHROMA, NOM_COLLECTION, vectoriser


def citer(meta):
    """Construit une référence lisible : fichier + page ou ligne."""
    if "page" in meta:
        return f"{meta['source']}, page {meta['page']}"
    if "ligne" in meta:
        return f"{meta['source']}, ligne {meta['ligne']}"
    return meta["source"]


def rechercher(question, k=5):
    """Renvoie les k passages les plus proches de la question."""
    client = chromadb.PersistentClient(path=DOSSIER_CHROMA)
    collection = client.get_collection(NOM_COLLECTION)
    resultats = collection.query(query_embeddings=vectoriser([question]), n_results=k)

    passages = []
    for texte, meta, distance in zip(resultats["documents"][0],
                                     resultats["metadatas"][0],
                                     resultats["distances"][0]):
        passages.append({"texte": texte, "source": citer(meta),
                         "type": meta["type"], "score": 1 - distance})
    return passages


if __name__ == "__main__":
    questions = [
        "Combien coûte le projet SIRHEN ?",
        "Quel cluster IA a le plus fort cofinancement privé ?",
        "Combien coûte le crédit d'impôt recherche ?",
    ]
    for question in questions:
        print(f"\n=== {question}")
        for p in rechercher(question, k=3):
            print(f"  {p['score']:.3f} | {p['source']} ({p['type']})")
            print(f"        {p['texte'][:120]}...")