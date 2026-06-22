from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod

from de_rag.models import Chunk, SourceDocument


class DocumentChunker(ABC):
    @abstractmethod
    def chunk(self, documents: list[SourceDocument]) -> list[Chunk]:
        raise NotImplementedError


class SectionAwareChunker(DocumentChunker):
    """Lightweight Markdown-aware chunker for local demos and tests."""

    def __init__(self, max_chars: int = 900, overlap_chars: int = 120):
        if max_chars <= 0:
            raise ValueError("max_chars must be positive")
        if overlap_chars < 0 or overlap_chars >= max_chars:
            raise ValueError("overlap_chars must be >= 0 and smaller than max_chars")
        self.max_chars = max_chars
        self.overlap_chars = overlap_chars

    def chunk(self, documents: list[SourceDocument]) -> list[Chunk]:
        chunks: list[Chunk] = []
        for document in documents:
            for section_title, section_text in self._sections(document.text):
                for index, text in enumerate(self._split(section_text)):
                    chunks.append(build_chunk(document, section_title, text, index))
        return chunks

    def _sections(self, text: str) -> list[tuple[str, str]]:
        sections: list[tuple[str, list[str]]] = []
        current_title = "Overview"
        current_lines: list[str] = []
        for line in text.splitlines():
            if line.startswith("## "):
                if current_lines:
                    sections.append((current_title, current_lines))
                current_title = line[3:].strip()
                current_lines = [line]
            else:
                current_lines.append(line)
        if current_lines:
            sections.append((current_title, current_lines))
        return [
            (title, "\n".join(lines).strip())
            for title, lines in sections
            if "\n".join(lines).strip()
        ]

    def _split(self, text: str) -> list[str]:
        normalized = "\n".join(line.rstrip() for line in text.splitlines()).strip()
        if len(normalized) <= self.max_chars:
            return [normalized]
        chunks: list[str] = []
        start = 0
        while start < len(normalized):
            end = min(start + self.max_chars, len(normalized))
            chunks.append(normalized[start:end].strip())
            if end == len(normalized):
                break
            start = end - self.overlap_chars
        return chunks


class UnstructuredTitleChunker(DocumentChunker):
    """Production chunker that preserves Unstructured title/section boundaries."""

    def __init__(
        self,
        max_characters: int = 1500,
        new_after_n_chars: int = 1000,
        overlap: int = 100,
        combine_text_under_n_chars: int = 300,
    ):
        self.max_characters = max_characters
        self.new_after_n_chars = new_after_n_chars
        self.overlap = overlap
        self.combine_text_under_n_chars = combine_text_under_n_chars
        self.fallback = SectionAwareChunker(
            max_chars=max_characters,
            overlap_chars=min(overlap, max_characters - 1),
        )

    def chunk(self, documents: list[SourceDocument]) -> list[Chunk]:
        try:
            from unstructured.chunking.title import chunk_by_title
        except ImportError as exc:
            raise RuntimeError(
                "Unstructured chunker is not installed. Install with: "
                "pip install -e '.[parsing]'"
            ) from exc

        chunks: list[Chunk] = []
        for document in documents:
            elements = document.metadata.get("_unstructured_elements")
            if not elements:
                chunks.extend(self.fallback.chunk([document]))
                continue

            chunked_elements = chunk_by_title(
                elements,
                max_characters=self.max_characters,
                new_after_n_chars=self.new_after_n_chars,
                overlap=self.overlap,
                combine_text_under_n_chars=self.combine_text_under_n_chars,
            )
            for index, element in enumerate(chunked_elements):
                text = str(element).strip()
                if not text:
                    continue
                section = infer_section(text, default=document.title)
                chunks.append(build_chunk(document, section, text, index, chunker="unstructured_by_title"))
        return chunks


def create_chunker(chunker: str) -> DocumentChunker:
    if chunker == "section-aware":
        return SectionAwareChunker()
    if chunker == "unstructured-by-title":
        return UnstructuredTitleChunker()
    raise ValueError(f"Unsupported chunker: {chunker}")


def build_chunk(
    document: SourceDocument,
    section: str,
    text: str,
    index: int,
    chunker: str = "section_aware",
) -> Chunk:
    digest = hashlib.sha1(
        f"{document.source_id}:{section}:{index}:{text}".encode("utf-8")
    ).hexdigest()[:16]
    metadata = {
        key: value
        for key, value in document.metadata.items()
        if not key.startswith("_")
    }
    metadata["path"] = document.path
    metadata["chunker"] = chunker
    return Chunk(
        chunk_id=digest,
        source_id=document.source_id,
        title=document.title,
        text=text,
        section=section,
        metadata=metadata,
    )


def infer_section(text: str, default: str) -> str:
    for line in text.splitlines():
        normalized = line.strip().lstrip("#").strip()
        if normalized:
            return normalized[:120]
    return default
