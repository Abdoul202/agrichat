"""
Document loader - Ingest agricultural documents into the knowledge base.

Supports: PDF, DOCX, TXT, Markdown
Splits documents into chunks optimized for agricultural Q&A retrieval.
"""

from __future__ import annotations

import logging
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


class DocumentLoader:
    """Load and chunk agricultural documents for RAG ingestion."""

    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
    ) -> None:
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

    def load_directory(self, directory: str | Path) -> list[Document]:
        """Load all supported documents from a directory."""
        dir_path = Path(directory)
        if not dir_path.exists():
            logger.warning("Directory does not exist: %s", directory)
            return []

        all_docs = []
        for ext in SUPPORTED_EXTENSIONS:
            for filepath in dir_path.glob(f"**/*{ext}"):
                docs = self.load_file(filepath)
                all_docs.extend(docs)

        logger.info(
            "Loaded %d chunks from %s", len(all_docs), directory
        )
        return all_docs

    def load_file(self, filepath: str | Path) -> list[Document]:
        """Load a single file and split into chunks."""
        filepath = Path(filepath)
        if not filepath.exists():
            logger.warning("File not found: %s", filepath)
            return []

        ext = filepath.suffix.lower()
        try:
            if ext == ".pdf":
                raw_docs = self._load_pdf(filepath)
            elif ext == ".docx":
                raw_docs = self._load_docx(filepath)
            elif ext in (".txt", ".md"):
                raw_docs = self._load_text(filepath)
            else:
                logger.warning("Unsupported file type: %s", ext)
                return []
        except Exception as e:
            logger.error("Failed to load %s: %s", filepath, e)
            return []

        # Add source metadata and split
        for doc in raw_docs:
            doc.metadata["source"] = str(filepath)
            doc.metadata["filename"] = filepath.name

        chunks = self.splitter.split_documents(raw_docs)
        logger.info("Loaded %s: %d chunks", filepath.name, len(chunks))
        return chunks

    def _load_pdf(self, filepath: Path) -> list[Document]:
        from pypdf import PdfReader

        reader = PdfReader(str(filepath))
        docs = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                docs.append(Document(
                    page_content=text,
                    metadata={"page": i + 1},
                ))
        return docs

    def _load_docx(self, filepath: Path) -> list[Document]:
        from docx import Document as DocxDoc

        doc = DocxDoc(str(filepath))
        text = "\n".join(para.text for para in doc.paragraphs if para.text.strip())
        if text:
            return [Document(page_content=text)]
        return []

    def _load_text(self, filepath: Path) -> list[Document]:
        text = filepath.read_text(encoding="utf-8")
        if text.strip():
            return [Document(page_content=text)]
        return []
