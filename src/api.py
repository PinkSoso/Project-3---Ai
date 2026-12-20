from fastapi import FastAPI
from pydantic import BaseModel, Field
from generation import repondre

app = FastAPI(title="RAG API", description="Une API pour la récupération d'informations à partir de documents.", version="1.0.0")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    k: int = Field(default=3, ge=1, le=10)


class Source(BaseModel):
    numero: int
    source: str
    extrait: str


class Reponse(BaseModel):
    reponse: str
    sources: list[Source]


@app.get("/health")
def health():
    """Vérifie que l'API est en vie."""
    return {"statut": "ok"}


@app.post("/ask", response_model=Reponse)
def ask(q: Question):
    """Pose une question et renvoie la réponse avec ses sources citées."""
    resultat = repondre(q.question, k=q.k)
    sources = [
        Source(numero=n, source=p["source"], extrait=p["texte"])
        for n, p in resultat["sources"]
    ]
    return Reponse(reponse=resultat["reponse"], sources=sources)