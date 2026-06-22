from __future__ import annotations

from pydantic import BaseModel
from fastapi import FastAPI, HTTPException

from de_rag.config import load_settings
from de_rag.factory import build_service

app = FastAPI(title="Data Engineering Production RAG", version="0.1.0")


class QueryRequest(BaseModel):
    question: str


class Citation(BaseModel):
    source: str
    section: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    try:
        result = build_service(load_settings()).answer(request.question)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return QueryResponse(
        answer=result.answer,
        citations=[
            Citation(source=item.chunk.title, section=item.chunk.section, score=item.score)
            for item in result.citations
        ],
    )
