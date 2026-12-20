from fastapi import FastAPI
from pydantic import BaseModel, Field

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
    """Version provisoire : renvoie une fausse réponse pour tester le contrat."""
    return Reponse(reponse=f"Tu as demandé : {q.question} (k={q.k})", sources=[])