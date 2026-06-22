from __future__ import annotations

from de_rag.embeddings import EmbeddingProvider
from de_rag.generation import AnswerGenerator
from de_rag.models import RagAnswer
from de_rag.retrieval import HybridRetriever
from de_rag.store import SQLiteKnowledgeStore


class RagService:
    def __init__(
        self,
        store: SQLiteKnowledgeStore,
        embeddings: EmbeddingProvider,
        retriever: HybridRetriever,
        generator: AnswerGenerator,
    ):
        self.store = store
        self.embeddings = embeddings
        self.retriever = retriever
        self.generator = generator

    def answer(self, question: str) -> RagAnswer:
        chunks = self.store.load_chunks()
        if not chunks:
            raise RuntimeError("Knowledge store is empty. Run ingest first.")
        query_embedding = self.embeddings.embed_query(question)
        contexts = self.retriever.retrieve(question, query_embedding, chunks)
        answer = self.generator.generate(question, contexts)
        return RagAnswer(answer=answer, citations=contexts)
