import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any, Optional
import os

class RAGEngine:
    """
    Retrieval-Augmented Generation Engine using ChromaDB.
    """
    
    def __init__(self, persist_directory: str = "data/vector_store", collection_name: str = "finalytics_corpus"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Using OpenAI embeddings by default, need API key or fallback to local
        # For now, using a simple DefaultEmbeddingFunction (usually SentenceTransformers)
        # OR using a dummy embedding function if no internet/key.
        # Let's use the default all-MiniLM-L6-v2 which comes with chromadb/sentence-transformers
        try:
            self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()
        except Exception as e:
            print(f"Warning: Failed to initialize DefaultEmbeddingFunction (likely download error): {e}")
            print("To fix, check your internet connection and try again.")
            raise e
        
        try:
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                embedding_function=self.embedding_fn
            )
        except Exception as e:
            print(f"Error creating collection: {e}")
            raise e

    def add_documents(self, documents: List[str], metadatas: List[Dict[str, Any]], updated_ids: Optional[List[str]] = None):
        """
        Adds or updates documents in the vector store.
        """
        ids = updated_ids if updated_ids else [f"doc_{i}" for i in range(len(documents))]
        
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"Added {len(documents)} documents to the collection.")

    def query(self, query_text: str, n_results: int = 3, where: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Queries the vector store for relevant documents.
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        return results

    def _clear_collection(self):
        """Debugging utility to clear collection"""
        self.client.delete_collection(self.collection.name)
