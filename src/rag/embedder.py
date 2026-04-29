"""
Text Embedding Module for FINALYTICS.

Generates vector embeddings using SentenceTransformers for semantic search.
Uses all-mpnet-base-v2 by default (768-dim, high quality for retrieval).
"""

from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Embedder:
    """Generate embeddings for text using SentenceTransformers."""

    def __init__(self, model_name: str = 'all-mpnet-base-v2'):
        """
        Args:
            model_name: HuggingFace model name for sentence embeddings.
                        Default 'all-mpnet-base-v2' gives 768-dim vectors.
                        Alternative: 'all-MiniLM-L6-v2' (384-dim, faster).
        """
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        logger.info(f"Model loaded. Embedding dimension: {self.embedding_dim}")

    def embed_texts(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: List of text strings to embed.
            batch_size: Batch size for encoding.

        Returns:
            numpy array of shape (len(texts), embedding_dim).
        """
        if not texts:
            return np.array([])

        logger.info(f"Generating embeddings for {len(texts)} texts...")

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=len(texts) > 50,
            convert_to_numpy=True,
            normalize_embeddings=True  # L2 normalize for cosine similarity
        )

        logger.info(f"Embeddings generated: shape {embeddings.shape}")
        return embeddings

    def embed_query(self, query: str) -> np.ndarray:
        """
        Generate embedding for a single query.

        Args:
            query: Query text.

        Returns:
            1-D numpy array of shape (embedding_dim,).
        """
        return self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )


# ---------- CLI Test ----------
if __name__ == "__main__":
    embedder = Embedder()

    sample_texts = [
        "SBI's ROA was 0.91% in FY2023",
        "HDFC Bank reported GNPA of 1.23%",
        "Asset quality improved across the banking sector",
        "Net Interest Margin for the bank was 3.12 percent"
    ]

    embeddings = embedder.embed_texts(sample_texts)
    print(f"Embedding shape: {embeddings.shape}")
    print(f"Embedding dim: {embedder.embedding_dim}")

    # Test similarity
    query = "What was SBI's profitability?"
    query_emb = embedder.embed_query(query)

    # Cosine similarity (already normalized, so dot product = cosine sim)
    similarities = np.dot(embeddings, query_emb)
    print(f"\nQuery: '{query}'")
    print("Similarities:")
    for text, sim in sorted(zip(sample_texts, similarities), key=lambda x: -x[1]):
        print(f"  {sim:.4f} | {text}")
