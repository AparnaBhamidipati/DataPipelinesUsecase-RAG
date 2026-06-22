from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - optional dependency during bare tests
    def load_dotenv() -> None:
        return None


@dataclass(frozen=True)
class Settings:
    db_path: Path = Path("data/index/de_rag.sqlite3")
    embedding_provider: str = "local"
    llm_provider: str = "local"
    embedding_model: str = "text-embedding-3-small"
    generation_model: str = "gpt-5.4-mini"
    top_k: int = 5


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        db_path=Path(os.getenv("DE_RAG_DB_PATH", "data/index/de_rag.sqlite3")),
        embedding_provider=os.getenv("DE_RAG_EMBEDDING_PROVIDER", "local"),
        llm_provider=os.getenv("DE_RAG_LLM_PROVIDER", "local"),
        embedding_model=os.getenv("DE_RAG_EMBEDDING_MODEL", "text-embedding-3-small"),
        generation_model=os.getenv("DE_RAG_GENERATION_MODEL", "gpt-5.4-mini"),
        top_k=int(os.getenv("DE_RAG_TOP_K", "5")),
    )
