"""
Vector store - ChromaDB-backed retrieval for agricultural knowledge.

Uses multilingual sentence embeddings to handle French + some Moore/Dioula.
"""

from __future__ import annotations

import logging

import chromadb
from langchain_core.documents import Document

from agri_chatbot.config import settings

logger = logging.getLogger(__name__)

COLLECTION_NAME = "agri_knowledge"

# Multilingual model that supports French well and can handle
# some cross-lingual retrieval for Moore/Dioula queries
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class AgriKnowledgeStore:
    """ChromaDB vector store for agricultural documents."""

    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self._embedding_fn = None
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def _get_embedding_fn(self):
        """Lazy load the embedding model."""
        if self._embedding_fn is None:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(EMBEDDING_MODEL)
            self._embedding_fn = model.encode
        return self._embedding_fn

    def add_documents(self, documents: list[Document]) -> int:
        """Add document chunks to the store."""
        if not documents:
            return 0

        embed_fn = self._get_embedding_fn()

        texts = [doc.page_content for doc in documents]
        embeddings = embed_fn(texts, show_progress_bar=True).tolist()

        ids = [f"doc_{i}_{hash(doc.page_content) % 10**8}" for i, doc in enumerate(documents)]
        metadatas = [
            {
                "source": doc.metadata.get("source", ""),
                "filename": doc.metadata.get("filename", ""),
                "page": doc.metadata.get("page", 0),
            }
            for doc in documents
        ]

        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )

        logger.info("Added %d documents to knowledge store", len(documents))
        return len(documents)

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        """Semantic search for relevant agricultural knowledge."""
        embed_fn = self._get_embedding_fn()
        query_embedding = embed_fn([query]).tolist()

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
        )

        entries = []
        for i, doc_id in enumerate(results["ids"][0]):
            entries.append({
                "id": doc_id,
                "content": results["documents"][0][i],
                "source": results["metadatas"][0][i].get("source", ""),
                "filename": results["metadatas"][0][i].get("filename", ""),
                "distance": results["distances"][0][i] if results.get("distances") else None,
            })

        return entries

    def count(self) -> int:
        return self.collection.count()

    def clear(self) -> None:
        """Delete all documents from the store."""
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("Knowledge store cleared")
