import sys
import os

# Add src to path so imports work
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, "src")
sys.path.append(src_dir)

from rag.rag_engine import RAGEngine

def run_test():
    # Only run if persist dir doesn't exist to avoid conflict or just re-create
    print("Initializing RAG Engine...")
    rag = RAGEngine(persist_directory="data/vector_store_test", collection_name="test_collection")
    
    documents = [
        "HDFC Bank's Net Profit for Q4 was ₹ 10,000 Cr.",
        "ICICI Bank reported a 15% increase in Net Profit.",
        "SBI's GNPA ratio improved significantly to 1.5%."
    ]
    
    metadatas = [
        {"bank": "HDFC", "year": 2024},
        {"bank": "ICICI", "year": 2024},
        {"bank": "SBI", "year": 2024}
    ]
    
    ids = ["doc_1", "doc_2", "doc_3"]
    
    print("Adding documents...")
    rag.add_documents(documents, metadatas, updated_ids=ids)
    
    query = "What is the net profit?"
    print(f"Querying: '{query}'")
    
    results = rag.query(query, n_results=1)
    
    print("Results:")
    if results and results.get('documents'):
        for doc in results['documents'][0]:
            print(f" - {doc}")
    else:
        print("No results found.")

if __name__ == "__main__":
    run_test()
