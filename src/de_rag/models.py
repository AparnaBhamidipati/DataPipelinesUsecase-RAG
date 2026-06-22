from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SourceDocument:
    source_id: str
    path: str
    title: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source_id: str
    title: str
    text: str
    section: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class IndexedChunk(Chunk):
    embedding: list[float] = field(default_factory=list)


@dataclass(frozen=True)
class RetrievalResult:
    chunk: IndexedChunk
    score: float
    vector_score: float
    keyword_score: float
    rerank_score: float


@dataclass(frozen=True)
class RagAnswer:
    answer: str
    citations: list[RetrievalResult]
