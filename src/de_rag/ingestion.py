from __future__ import annotations

from pathlib import Path

from de_rag.chunking import DocumentChunker, create_chunker
from de_rag.embeddings import EmbeddingProvider
from de_rag.loaders import DocumentLoader, create_document_loader
from de_rag.store import SQLiteKnowledgeStore


class IngestionPipeline:
    def __init__(
        self,
        loader: DocumentLoader,
        chunker: DocumentChunker,
        embeddings: EmbeddingProvider,
        store: SQLiteKnowledgeStore,
    ):
        self.loader = loader
        self.chunker = chunker
        self.embeddings = embeddings
        self.store = store

    def run(self) -> dict[str, int]:
        documents = self.loader.load()
        chunks = self.chunker.chunk(documents)
        vectors = self.embeddings.embed_texts([chunk.text for chunk in chunks])
        self.store.replace_chunks(chunks, vectors)
        return {"documents": len(documents), "chunks": len(chunks)}


def build_ingestion_pipeline(
    docs_path: Path,
    db_path: Path,
    embedding_provider: EmbeddingProvider,
    loader_name: str = "filesystem",
    chunker_name: str = "section-aware",
) -> IngestionPipeline:
    return IngestionPipeline(
        loader=create_document_loader(loader_name, docs_path),
        chunker=create_chunker(chunker_name),
        embeddings=embedding_provider,
        store=SQLiteKnowledgeStore(db_path),
    )
