from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from pathlib import Path

from de_rag.models import SourceDocument


class DocumentLoader(ABC):
    @abstractmethod
    def load(self) -> list[SourceDocument]:
        raise NotImplementedError


class FilesystemDocumentLoader(DocumentLoader):
    """Simple Markdown loader used for local demos and tests."""

    def __init__(self, root: Path):
        self.root = root

    def load(self) -> list[SourceDocument]:
        if self.root.is_file():
            files = [self.root]
        else:
            files = sorted(self.root.rglob("*.md"))
        documents: list[SourceDocument] = []
        for file in files:
            text = file.read_text(encoding="utf-8").strip()
            if not text:
                continue
            title = extract_markdown_title(text, file)
            documents.append(
                SourceDocument(
                    source_id=stable_source_id(file),
                    path=str(file),
                    title=title,
                    text=text,
                    metadata={"connector": "filesystem", "extension": file.suffix},
                )
            )
        return documents


class UnstructuredDocumentLoader(DocumentLoader):
    """Production-oriented loader for mixed enterprise document formats.

    Requires the optional `unstructured` dependency. It partitions files into
    typed elements such as Title, NarrativeText, ListItem, and Table, then
    normalizes those elements into Markdown-like text for the downstream chunker.
    """

    SUPPORTED_EXTENSIONS = {
        ".md",
        ".txt",
        ".html",
        ".htm",
        ".pdf",
        ".docx",
        ".doc",
        ".pptx",
        ".xlsx",
        ".csv",
    }

    def __init__(self, root: Path, strategy: str = "fast"):
        self.root = root
        self.strategy = strategy

    def load(self) -> list[SourceDocument]:
        try:
            from unstructured.partition.auto import partition
        except ImportError as exc:
            raise RuntimeError(
                "Unstructured parser is not installed. Install with: "
                "pip install -e '.[parsing]'"
            ) from exc

        files = self._discover_files()
        documents: list[SourceDocument] = []
        for file in files:
            elements = partition(filename=str(file), strategy=self.strategy)
            text = self._elements_to_markdown(elements).strip()
            if not text:
                continue
            title = self._extract_title_from_elements(elements) or extract_markdown_title(text, file)
            documents.append(
                SourceDocument(
                    source_id=stable_source_id(file),
                    path=str(file),
                    title=title,
                    text=text,
                    metadata={
                        "connector": "unstructured",
                        "extension": file.suffix,
                        "parser_strategy": self.strategy,
                        "element_count": len(elements),
                        "_unstructured_elements": elements,
                    },
                )
            )
        return documents

    def _discover_files(self) -> list[Path]:
        if self.root.is_file():
            files = [self.root]
        else:
            files = sorted(
                file
                for file in self.root.rglob("*")
                if file.is_file() and file.suffix.lower() in self.SUPPORTED_EXTENSIONS
            )
        return [file for file in files if file.suffix.lower() in self.SUPPORTED_EXTENSIONS]

    @staticmethod
    def _elements_to_markdown(elements: list[object]) -> str:
        blocks: list[str] = []
        for element in elements:
            value = str(element).strip()
            if not value:
                continue
            category = getattr(element, "category", type(element).__name__)
            if category == "Title":
                blocks.append(f"## {value}")
            elif category == "ListItem":
                blocks.append(f"- {value}")
            else:
                blocks.append(value)
        return "\n\n".join(blocks)

    @staticmethod
    def _extract_title_from_elements(elements: list[object]) -> str | None:
        for element in elements:
            category = getattr(element, "category", type(element).__name__)
            value = str(element).strip()
            if category == "Title" and value:
                return value
        return None


def create_document_loader(loader: str, root: Path) -> DocumentLoader:
    if loader == "filesystem":
        return FilesystemDocumentLoader(root)
    if loader == "unstructured":
        return UnstructuredDocumentLoader(root)
    raise ValueError(f"Unsupported document loader: {loader}")


def stable_source_id(file: Path) -> str:
    return hashlib.sha1(str(file).encode("utf-8")).hexdigest()[:12]


def extract_markdown_title(text: str, file: Path) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
        if line.startswith("## "):
            return line[3:].strip()
    return file.stem.replace("_", " ").title()
