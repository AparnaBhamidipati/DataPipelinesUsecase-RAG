from __future__ import annotations

import re

from de_rag.models import IndexedChunk, RetrievalResult
from de_rag.store import cosine_similarity

DATA_ENGINEERING_TERMS = {
    "airflow", "dagster", "dbt", "schema", "contract", "sla", "dq", "quality",
    "bronze", "silver", "gold", "lineage", "incident", "runbook", "partition",
    "freshness", "backfill", "on-call", "pipeline", "orchestration", "warehouse",
}


class HybridRetriever:
    def __init__(self, top_k: int = 5):
        self.top_k = top_k

    def retrieve(
        self,
        question: str,
        question_embedding: list[float],
        chunks: list[IndexedChunk],
    ) -> list[RetrievalResult]:
        query_tokens = set(tokenize(question))
        results: list[RetrievalResult] = []
        for chunk in chunks:
            vector_score = cosine_similarity(question_embedding, chunk.embedding)
            chunk_tokens = set(tokenize(" ".join([chunk.title, chunk.section, chunk.text])))
            heading_tokens = set(tokenize(" ".join([chunk.title, chunk.section])))
            keyword_score = coverage(query_tokens, chunk_tokens)
            heading_score = coverage(query_tokens, heading_tokens)
            rerank_score = self._rerank(query_tokens, chunk_tokens)
            intent_score = self._intent_boost(query_tokens, chunk)
            score = (0.38 * vector_score) + (0.22 * keyword_score) + (0.16 * heading_score) + (0.12 * rerank_score) + (0.12 * intent_score)
            results.append(
                RetrievalResult(
                    chunk=chunk,
                    score=score,
                    vector_score=vector_score,
                    keyword_score=keyword_score,
                    rerank_score=rerank_score,
                )
            )
        return sorted(results, key=lambda item: item.score, reverse=True)[: self.top_k]

    def _rerank(self, query_tokens: set[str], chunk_tokens: set[str]) -> float:
        query_de_terms = query_tokens & DATA_ENGINEERING_TERMS
        if not query_de_terms:
            return 0.0
        return len(query_de_terms & chunk_tokens) / len(query_de_terms)

    def _intent_boost(self, query_tokens: set[str], chunk: IndexedChunk) -> float:
        heading = " ".join([chunk.title, chunk.section]).lower()
        if {"schema", "contract", "change", "approval"} & query_tokens:
            if "schema contract" in heading or "breaking change" in heading or "orders contract" in heading:
                return 1.0
        if {"incident", "fail", "failed", "on-call", "sla"} & query_tokens:
            if "runbook" in heading or "incident" in heading or "on-call" in heading:
                return 1.0
        if {"quality", "dq", "duplicate", "freshness"} & query_tokens:
            if "quality" in heading or "rules" in heading or "freshness" in heading:
                return 1.0
        return 0.0


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_\-]+", text.lower())


def coverage(query_tokens: set[str], candidate_tokens: set[str]) -> float:
    if not query_tokens or not candidate_tokens:
        return 0.0
    return len(query_tokens & candidate_tokens) / len(query_tokens)


def jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)
