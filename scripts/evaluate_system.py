"""
Evaluation Script for FINALYTICS.

Evaluates retrieval precision and answer quality using test queries.

Usage:
    python scripts/evaluate_system.py                     # Run all evaluations
    python scripts/evaluate_system.py --retrieval-only     # Only retrieval eval
"""

import sys
import os
import json
import argparse
from typing import List, Dict, Any

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore
from src.rag.retriever import Retriever
from src.rag.generator import AnswerGenerator

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_test_queries(path: str = "tests/test_queries.json") -> List[Dict]:
    """Load test queries from JSON file."""
    with open(path, 'r') as f:
        return json.load(f)


def evaluate_retrieval(retriever: Retriever, test_queries: List[Dict], top_k: int = 5):
    """
    Evaluate retrieval quality using Precision@K.
    
    Checks if expected relevant documents appear in top-K results.
    """
    print("\n" + "=" * 60)
    print("RETRIEVAL EVALUATION")
    print("=" * 60)

    total = 0
    hits = 0
    results_log = []

    for query_data in test_queries:
        query = query_data['query']
        expected_docs = query_data.get('relevant_docs', [])

        if not expected_docs:
            continue

        # Retrieve
        chunks = retriever.retrieve(query, top_k=top_k)

        # Check if any expected doc appears in retrieved results
        retrieved_sources = [
            c['metadata'].get('source_file', '') for c in chunks
        ]

        found = False
        for expected in expected_docs:
            for source in retrieved_sources:
                if expected.lower() in source.lower():
                    found = True
                    break
            if found:
                break

        total += 1
        if found:
            hits += 1

        results_log.append({
            'query': query,
            'expected': expected_docs,
            'retrieved': retrieved_sources[:3],
            'hit': found
        })

        status = "✅" if found else "❌"
        print(f"\n{status} Query: {query}")
        if not found:
            print(f"   Expected: {expected_docs}")
            print(f"   Got: {retrieved_sources[:3]}")

    if total > 0:
        precision = hits / total
        print(f"\n{'=' * 60}")
        print(f"Recall@{top_k}: {precision:.2%} ({hits}/{total})")
        print(f"{'=' * 60}")
    else:
        print("No queries with expected documents to evaluate.")

    return results_log


def evaluate_answers(
    retriever: Retriever,
    generator: AnswerGenerator,
    test_queries: List[Dict]
):
    """
    Evaluate answer quality for queries with known expected answers.
    
    Checks if the expected answer value appears in the generated text.
    """
    print("\n" + "=" * 60)
    print("ANSWER QUALITY EVALUATION")
    print("=" * 60)

    total = 0
    correct = 0

    for query_data in test_queries:
        query = query_data['query']
        expected = query_data.get('expected_answer')

        if not expected:
            continue

        # Retrieve and generate
        chunks = retriever.retrieve(query, top_k=7)
        result = generator.generate_answer(query, chunks)
        answer = result['answer']

        # Check if expected value appears in answer
        found = expected.lower() in answer.lower()

        total += 1
        if found:
            correct += 1

        status = "✅" if found else "❌"
        print(f"\n{status} Query: {query}")
        print(f"   Expected: {expected}")
        if not found:
            print(f"   Answer preview: {answer[:200]}")

    if total > 0:
        accuracy = correct / total
        print(f"\n{'=' * 60}")
        print(f"Answer Accuracy: {accuracy:.2%} ({correct}/{total})")
        print(f"{'=' * 60}")
    else:
        print("No queries with expected answers to evaluate.")


def main():
    parser = argparse.ArgumentParser(description="FINALYTICS System Evaluation")
    parser.add_argument("--retrieval-only", action="store_true",
                        help="Only run retrieval evaluation")
    parser.add_argument("--test-file", default="tests/test_queries.json",
                        help="Path to test queries JSON")
    parser.add_argument("--top-k", type=int, default=5,
                        help="Top-K for retrieval evaluation")

    args = parser.parse_args()

    # Load components
    print("Loading components...")
    embedder = Embedder()
    vector_store = VectorStore()
    retriever = Retriever(vector_store, embedder)

    # Load test queries
    test_queries = load_test_queries(args.test_file)
    print(f"Loaded {len(test_queries)} test queries")

    # Check if we have documents
    stats = vector_store.get_collection_stats()
    if stats['document_count'] == 0:
        print("\n⚠️  No documents in vector store!")
        print("Run `python scripts/ingest_pipeline.py` first to ingest PDFs.")
        return

    print(f"Vector store has {stats['document_count']} documents")

    # Run evaluations
    evaluate_retrieval(retriever, test_queries, top_k=args.top_k)

    if not args.retrieval_only:
        generator = AnswerGenerator()
        evaluate_answers(retriever, generator, test_queries)


if __name__ == "__main__":
    main()
