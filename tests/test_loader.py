"""Tests for document loader."""

from pathlib import Path

from agri_chatbot.rag.loader import DocumentLoader

DOCS_DIR = Path(__file__).parent.parent / "data" / "documents"


def test_load_text_file():
    loader = DocumentLoader()
    guide = DOCS_DIR / "guide_mil_sorgho_sahel.txt"
    if guide.exists():
        docs = loader.load_file(guide)
        assert len(docs) > 0
        assert any("mil" in d.page_content.lower() for d in docs)


def test_load_directory():
    loader = DocumentLoader()
    if DOCS_DIR.exists():
        docs = loader.load_directory(DOCS_DIR)
        assert len(docs) > 0


def test_load_nonexistent_file():
    loader = DocumentLoader()
    docs = loader.load_file("/nonexistent/file.pdf")
    assert docs == []


def test_chunks_have_metadata():
    loader = DocumentLoader()
    guide = DOCS_DIR / "guide_mil_sorgho_sahel.txt"
    if guide.exists():
        docs = loader.load_file(guide)
        for doc in docs:
            assert "source" in doc.metadata
            assert "filename" in doc.metadata
