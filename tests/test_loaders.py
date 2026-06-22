import pytest

from de_rag.loaders import FilesystemDocumentLoader, UnstructuredDocumentLoader, create_document_loader


def test_create_document_loader_filesystem(tmp_path):
    loader = create_document_loader("filesystem", tmp_path)

    assert isinstance(loader, FilesystemDocumentLoader)


def test_unstructured_loader_has_helpful_missing_dependency_message(tmp_path):
    (tmp_path / "doc.md").write_text("# Demo\n\nBody", encoding="utf-8")
    loader = UnstructuredDocumentLoader(tmp_path)

    try:
        import unstructured  # noqa: F401
    except ImportError:
        with pytest.raises(RuntimeError, match="pip install -e"):
            loader.load()
