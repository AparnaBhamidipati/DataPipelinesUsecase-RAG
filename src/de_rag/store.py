from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path

from de_rag.models import Chunk, IndexedChunk


class SQLiteKnowledgeStore:
    def __init__(self, path: Path):
        self.path = path

    def connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    section TEXT NOT NULL,
                    text TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    embedding_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_chunks_source ON chunks(source_id);
                CREATE INDEX IF NOT EXISTS idx_chunks_title ON chunks(title);
                """
            )

    def replace_chunks(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("chunks and embeddings must have same length")
        self.initialize()
        with self.connect() as conn:
            conn.execute("DELETE FROM chunks")
            conn.executemany(
                """
                INSERT INTO chunks (
                    chunk_id, source_id, title, section, text, metadata_json, embedding_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        chunk.chunk_id,
                        chunk.source_id,
                        chunk.title,
                        chunk.section,
                        chunk.text,
                        json.dumps(chunk.metadata),
                        json.dumps(embedding),
                    )
                    for chunk, embedding in zip(chunks, embeddings)
                ],
            )

    def load_chunks(self) -> list[IndexedChunk]:
        self.initialize()
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM chunks").fetchall()
        return [
            IndexedChunk(
                chunk_id=row["chunk_id"],
                source_id=row["source_id"],
                title=row["title"],
                section=row["section"],
                text=row["text"],
                metadata=json.loads(row["metadata_json"]),
                embedding=json.loads(row["embedding_json"]),
            )
            for row in rows
        ]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("vectors must have the same dimension")
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)
