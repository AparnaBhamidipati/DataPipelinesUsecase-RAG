from de_rag.embeddings import LocalHashEmbeddingProvider
from de_rag.models import IndexedChunk
from de_rag.retrieval import HybridRetriever


def test_hybrid_retriever_prefers_operational_match() -> None:
    embedder = LocalHashEmbeddingProvider()
    texts = [
        "orders_silver_daily failed because bronze partition arrived late and on-call must pause gold jobs",
        "customer profile marketing attributes and segmentation notes",
    ]
    vectors = embedder.embed_texts(texts)
    chunks = [
        IndexedChunk("c1", "s1", "Runbook", texts[0], "On-Call", {}, vectors[0]),
        IndexedChunk("c2", "s2", "Marketing", texts[1], "Notes", {}, vectors[1]),
    ]

    results = HybridRetriever(top_k=1).retrieve(
        "What should on-call do when orders_silver_daily fails?",
        embedder.embed_query("What should on-call do when orders_silver_daily fails?"),
        chunks,
    )

    assert results[0].chunk.chunk_id == "c1"
