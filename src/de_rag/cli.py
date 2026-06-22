from __future__ import annotations

import argparse
import sys
from pathlib import Path

from de_rag.config import load_settings
from de_rag.embeddings import create_embedding_provider
from de_rag.factory import build_service
from de_rag.ingestion import build_ingestion_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Data Engineering Production RAG")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest = subparsers.add_parser("ingest", help="Ingest knowledge documents")
    ingest.add_argument("docs", type=Path)
    ingest.add_argument("--db", type=Path)
    ingest.add_argument("--embedding-provider", choices=["local", "openai"])
    ingest.add_argument("--loader", choices=["filesystem", "unstructured"], default="filesystem")
    ingest.add_argument("--chunker", choices=["section-aware", "unstructured-by-title"], default="section-aware")

    ask = subparsers.add_parser("ask", help="Ask a question")
    ask.add_argument("question")
    ask.add_argument("--db", type=Path)
    ask.add_argument("--top-k", type=int)
    ask.add_argument("--embedding-provider", choices=["local", "openai"])
    ask.add_argument("--llm-provider", choices=["local", "openai"])

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    settings = load_settings()

    db_path = args.db or settings.db_path
    embedding_provider_name = getattr(args, "embedding_provider", None) or settings.embedding_provider

    if args.command == "ingest":
        embeddings = create_embedding_provider(embedding_provider_name, settings.embedding_model)
        pipeline = build_ingestion_pipeline(
            args.docs,
            db_path,
            embeddings,
            loader_name=args.loader,
            chunker_name=args.chunker,
        )
        stats = pipeline.run()
        print(f"Indexed {stats['documents']} documents into {stats['chunks']} chunks at {db_path}")
        return

    if args.command == "ask":
        effective_settings = settings.__class__(
            db_path=db_path,
            embedding_provider=embedding_provider_name,
            llm_provider=args.llm_provider or settings.llm_provider,
            embedding_model=settings.embedding_model,
            generation_model=settings.generation_model,
            top_k=args.top_k or settings.top_k,
        )
        answer = build_service(effective_settings).answer(args.question)
        print(answer.answer)
        print("\nCitations:")
        for index, citation in enumerate(answer.citations, start=1):
            print(
                f"[source {index}] {citation.chunk.title} > {citation.chunk.section} "
                f"score={citation.score:.4f} vector={citation.vector_score:.4f} "
                f"keyword={citation.keyword_score:.4f} rerank={citation.rerank_score:.4f}"
            )
        return

    parser.error(f"Unknown command: {args.command}")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from None
