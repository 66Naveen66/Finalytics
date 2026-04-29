"""
Retriever Module for FINALYTICS.

Combines the Embedder and VectorStore to retrieve relevant document
chunks for a given query, with optional bank/year filtering.
"""

from typing import List, Dict, Any, Optional
from .embedder import Embedder
from .vector_store import VectorStore
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Retriever:
    """Retrieve relevant document chunks for queries."""

    def __init__(self, vector_store: VectorStore, embedder: Embedder):
        """
        Args:
            vector_store: Initialized VectorStore instance.
            embedder: Initialized Embedder instance.
        """
        self.vector_store = vector_store
        self.embedder = embedder

    def retrieve(
        self,
        query: str,
        bank: Optional[str] = None,
        year: Optional[int] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.

        Args:
            query: User's question.
            bank: Optional bank name filter (e.g., "SBI").
            year: Optional fiscal year filter (e.g., 2023).
            top_k: Number of results to return.

        Returns:
            List of dicts with 'text', 'metadata', and 'distance'.
        """
        # Generate query embedding
        query_embedding = self.embedder.embed_query(query)

        # Build ChromaDB where filter
        filters = self._build_filters(bank, year)

        # Search vector store
        results = self.vector_store.search(
            query_embedding,
            n_results=top_k,
            filter_dict=filters
        )

        # Format results
        chunks = []
        if results and results.get('documents') and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                chunks.append({
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i] if results.get('metadatas') else {},
                    'distance': results['distances'][0][i] if results.get('distances') else None
                })

        logger.info(f"Retrieved {len(chunks)} chunks for query: '{query[:80]}...'")
        return chunks

    def _build_filters(
        self,
        bank: Optional[str] = None,
        year: Optional[int] = None
    ) -> Optional[Dict]:
        """Build ChromaDB where filter from bank/year constraints."""
        conditions = []

        if bank:
            conditions.append({"bank": bank})
        if year:
            conditions.append({"year": year})

        if len(conditions) == 0:
            return None
        elif len(conditions) == 1:
            return conditions[0]
        else:
            return {"$and": conditions}

    def retrieve_for_comparison(
        self,
        query: str,
        banks: List[str],
        year: Optional[int] = None,
        top_k_per_bank: int = 5
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Retrieve chunks for comparing multiple banks.

        Args:
            query: User's question.
            banks: List of bank names.
            year: Optional year filter.
            top_k_per_bank: Results per bank.

        Returns:
            Dict mapping bank name to list of retrieved chunks.
        """
        results = {}
        for bank in banks:
            results[bank] = self.retrieve(
                query,
                bank=bank,
                year=year,
                top_k=top_k_per_bank
            )
        return results
