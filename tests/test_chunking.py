from de_rag.chunking import SectionAwareChunker, create_chunker
from de_rag.models import SourceDocument


def test_chunker_preserves_section_titles() -> None:
    doc = SourceDocument(
        "s1",
        "doc.md",
        "Doc",
        "# Doc\n\n## SLA\nFinish by 07:30 UTC",
        {},
    )

    chunks = SectionAwareChunker(max_chars=200, overlap_chars=20).chunk([doc])

    assert chunks[0].section == "Overview"
    assert chunks[1].section == "SLA"


def test_unstructured_title_chunker_falls_back_for_plain_documents() -> None:
    doc = SourceDocument(
        "s1",
        "doc.md",
        "Doc",
        "# Doc\n\n## On-Call\nCheck the bronze partition first.",
        {"connector": "filesystem"},
    )

    chunker = create_chunker("unstructured-by-title")

    try:
        import unstructured  # noqa: F401
    except ImportError:
        return

    chunks = chunker.chunk([doc])

    assert chunks[1].section == "On-Call"
    assert chunks[1].metadata["chunker"] == "section_aware"
