import chromadb
import httpx

from decoupage import decouper_texte
from extraction_csv import extraire_csv
from extraction_pdf import extraire_pdf

OLLAMA_URL = "http://localhost:11434/api/embed"
MODELE_EMBEDDING = "bge-m3"
DOSSIER_CHROMA = "data/chroma"
NOM_COLLECTION = "audit_docs"


def vectoriser(textes):
    """Demande à Ollama les embeddings d'une liste de textes."""
    reponse = httpx.post(OLLAMA_URL, json={"model": MODELE_EMBEDDING, "input": textes}, timeout=300)
    reponse.raise_for_status()
    return reponse.json()["embeddings"]


def charger_documents():
    """Rassemble les morceaux de toutes les sources."""
    morceaux = []
    morceaux += extraire_pdf("data/raw/rapport_cdc.pdf")
    morceaux += extraire_pdf("data/raw/rapport_ia.pdf")
    morceaux += extraire_csv("data/raw/projets_numeriques.csv")
    return morceaux


def decouper_morceaux(morceaux):
    """Découpe les textes longs ; les tableaux et les fiches restent entiers."""
    chunks = []
    for morceau in morceaux:
        if morceau["type"] == "texte":
            for partie in decouper_texte(morceau["texte"]):
                chunks.append({**morceau, "texte": partie})
        else:
            chunks.append(morceau)
    return chunks


def indexer(chunks, taille_lot=16):
    """Vectorise les chunks par lots et les range dans ChromaDB."""
    client = chromadb.PersistentClient(path=DOSSIER_CHROMA)
    collection = client.get_or_create_collection(NOM_COLLECTION, metadata={"hnsw:space": "cosine"})

    for debut in range(0, len(chunks), taille_lot):
        lot = chunks[debut:debut + taille_lot]
        textes = [c["texte"] for c in lot]
        identifiants = [f"{c['source']}-{debut + i}" for i, c in enumerate(lot)]
        metadonnees = [{cle: valeur for cle, valeur in c.items() if cle != "texte"} for c in lot]
        collection.upsert(ids=identifiants, documents=textes,
                          embeddings=vectoriser(textes), metadatas=metadonnees)
        print(f"  {min(debut + taille_lot, len(chunks))}/{len(chunks)} chunks indexés")

    return collection


if __name__ == "__main__":
    morceaux = charger_documents()
    print("Morceaux extraits :", len(morceaux))
    chunks = decouper_morceaux(morceaux)
    print("Chunks après découpage :", len(chunks))
    collection = indexer(chunks)
    print("Total dans ChromaDB :", collection.count())