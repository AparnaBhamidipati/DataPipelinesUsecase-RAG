from __future__ import annotations

from de_rag.config import Settings
from de_rag.embeddings import create_embedding_provider
from de_rag.generation import create_answer_generator
from de_rag.retrieval import HybridRetriever
from de_rag.service import RagService
from de_rag.store import SQLiteKnowledgeStore


def build_service(settings: Settings) -> RagService:
    embeddings = create_embedding_provider(settings.embedding_provider, settings.embedding_model)
    generator = create_answer_generator(settings.llm_provider, settings.generation_model)
    return RagService(
        store=SQLiteKnowledgeStore(settings.db_path),
        embeddings=embeddings,
        retriever=HybridRetriever(top_k=settings.top_k),
        generator=generator,
    )
