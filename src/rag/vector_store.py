"""
Vector Store Module for FINALYTICS.

Wraps ChromaDB for storing and retrieving document embeddings.
Supports metadata filtering by bank name, year, and document type.
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStore:
    """Store and retrieve document embeddings using ChromaDB."""

    def __init__(
        self,
        persist_directory: str = "data/embeddings",
        collection_name: str = "financial_chunks"
    ):
        """
        Args:
            persist_directory: Directory for ChromaDB persistence.
            collection_name: Name of the ChromaDB collection.
        """
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )

        logger.info(
            f"VectorStore initialized: collection='{collection_name}', "
            f"existing docs={self.collection.count()}"
        )

    def add_documents(
        self,
        chunks: List[str],
        embeddings: np.ndarray,
        metadatas: List[Dict[str, Any]],
        id_prefix: str = "chunk"
    ) -> None:
        """
        Add documents with pre-computed embeddings.

        Args:
            chunks: List of text chunks.
            embeddings: numpy array of embeddings (shape: [n, dim]).
            metadatas: List of metadata dicts for each chunk.
            id_prefix: Prefix for auto-generated IDs.
        """
        existing_count = self.collection.count()
        ids = [f"{id_prefix}_{existing_count + i}" for i in range(len(chunks))]

        # ChromaDB expects list of lists for embeddings
        embedding_list = embeddings.tolist()

        # Add in batches to avoid memory issues
        batch_size = 500
        for i in range(0, len(chunks), batch_size):
            end = min(i + batch_size, len(chunks))
            self.collection.add(
                ids=ids[i:end],
                documents=chunks[i:end],
                embeddings=embedding_list[i:end],
                metadatas=metadatas[i:end]
            )

        logger.info(f"Added {len(chunks)} documents (total: {self.collection.count()})")

    def search(
        self,
        query_embedding: np.ndarray,
        n_results: int = 5,
        filter_dict: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Search for similar documents.

        Args:
            query_embedding: Query embedding vector.
            n_results: Number of results to return.
            filter_dict: Optional ChromaDB where filter.

        Returns:
            ChromaDB query results dict.
        """
        kwargs = {
            "query_embeddings": [query_embedding.tolist()],
            "n_results": min(n_results, self.collection.count() or 1),
        }
        if filter_dict:
            kwargs["where"] = filter_dict

        results = self.collection.query(**kwargs)
        return results

    def search_by_text(
        self,
        query_text: str,
        n_results: int = 5,
        filter_dict: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Search using text (ChromaDB will embed using its default function).
        Note: This uses ChromaDB's built-in embedding, not the custom Embedder.

        Args:
            query_text: Query string.
            n_results: Number of results.
            filter_dict: Optional filter.

        Returns:
            ChromaDB query results.
        """
        kwargs = {
            "query_texts": [query_text],
            "n_results": min(n_results, self.collection.count() or 1),
        }
        if filter_dict:
            kwargs["where"] = filter_dict

        return self.collection.query(**kwargs)

    def get_collection_stats(self) -> Dict[str, Any]:
        """Return basic stats about the collection."""
        count = self.collection.count()
        return {
            "collection_name": self.collection.name,
            "document_count": count,
            "persist_directory": self.persist_directory
        }

    def clear(self) -> None:
        """Delete all documents from the collection."""
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection.name,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("Collection cleared.")


# ---------- CLI Test ----------
if __name__ == "__main__":
    store = VectorStore(persist_directory="data/embeddings_test")
    stats = store.get_collection_stats()
    print(f"Collection stats: {stats}")
