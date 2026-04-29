"""
Ingestion Pipeline for FINALYTICS.

End-to-end: Scan data/raw/ → Extract PDF text → Chunk → Embed → Store in ChromaDB.

Usage:
    python scripts/ingest_pipeline.py                    # Process all PDFs in data/raw/
    python scripts/ingest_pipeline.py data/raw/SBI/      # Process specific directory
    python scripts/ingest_pipeline.py --clear             # Clear vector store first
"""

import sys
import os
import re
import argparse
import time
from pathlib import Path

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.document_processing.pdf_extractor import PDFExtractor
from src.rag.chunker import DocumentChunker
from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def infer_metadata(pdf_path: Path) -> dict:
    """
    Infer bank name and year from PDF path and filename.
    
    Expected patterns:
        data/raw/SBI/SBI_Annual_Report_2023.pdf → bank=SBI, year=2023
        data/raw/HDFC/Q1_2024.pdf → bank=HDFC, year=2024
    """
    filename = pdf_path.stem
    parent_dir = pdf_path.parent.name

    # Bank name: prefer parent directory name (strip spaces for 'Axis ')
    bank = parent_dir.strip() if parent_dir not in ('raw', 'data', 'pdfs') else 'Unknown'

    # Year: search for 4-digit year in filename
    year_match = re.search(r'20[12]\d', filename)
    year = int(year_match.group()) if year_match else None

    # Doc type
    doc_type = 'annual_report'
    if any(q in filename.upper() for q in ['Q1', 'Q2', 'Q3', 'Q4', 'QUARTER']):
        doc_type = 'quarterly_report'

    return {
        'bank': bank,
        'year': year,
        'doc_type': doc_type,
        'source_file': str(pdf_path)
    }


def run_pipeline(
    input_dir: str = "pdfs",
    clear_store: bool = False,
    chunk_size: int = 1500,
    chunk_overlap: int = 200
):
    """Run the full ingestion pipeline."""

    start_time = time.time()
    logger.info("=" * 60)
    logger.info("FINALYTICS Ingestion Pipeline")
    logger.info("=" * 60)

    input_path = Path(input_dir)
    pdf_files = sorted(input_path.rglob("*.pdf"))

    if not pdf_files:
        logger.warning(f"No PDF files found in {input_dir}")
        logger.info("Place PDFs in data/raw/<BankName>/  (e.g., data/raw/SBI/SBI_AR_2023.pdf)")
        return

    logger.info(f"Found {len(pdf_files)} PDF files")

    # --- Step 1: Initialize components ---
    logger.info("\n[1/4] Initializing components...")
    extractor = PDFExtractor()
    chunker = DocumentChunker(chunk_size=chunk_size, overlap=chunk_overlap)
    embedder = Embedder()
    vector_store = VectorStore()

    if clear_store:
        logger.info("Clearing existing vector store...")
        vector_store.clear()

    # --- Step 2: Extract text from PDFs ---
    logger.info(f"\n[2/4] Extracting text from {len(pdf_files)} PDFs...")
    all_chunks = []
    all_metadatas = []

    for pdf_file in pdf_files:
        try:
            logger.info(f"  Processing: {pdf_file.name}")

            # Extract text
            result = extractor.extract_text(str(pdf_file))

            if not result['full_text'].strip():
                logger.warning(f"  Skipping {pdf_file.name}: no text extracted")
                continue

            # Infer metadata
            meta = infer_metadata(pdf_file)

            # Chunk
            chunks_with_meta = chunker.chunk_with_metadata(
                text=result['full_text'],
                bank=meta['bank'],
                year=meta['year'],
                source_file=pdf_file.name,
                doc_type=meta['doc_type']
            )

            for cm in chunks_with_meta:
                all_chunks.append(cm['text'])
                all_metadatas.append(cm['metadata'])

            logger.info(
                f"  → {len(chunks_with_meta)} chunks "
                f"(bank={meta['bank']}, year={meta['year']})"
            )

        except Exception as e:
            logger.error(f"  Failed on {pdf_file.name}: {e}")

    if not all_chunks:
        logger.warning("No chunks generated. Check your PDFs.")
        return

    logger.info(f"\nTotal chunks: {len(all_chunks)}")

    # --- Step 3: Generate embeddings ---
    logger.info(f"\n[3/4] Generating embeddings for {len(all_chunks)} chunks...")
    embeddings = embedder.embed_texts(all_chunks)
    logger.info(f"Embeddings shape: {embeddings.shape}")

    # --- Step 4: Store in vector DB ---
    logger.info("\n[4/4] Storing in ChromaDB...")
    vector_store.add_documents(all_chunks, embeddings, all_metadatas)

    elapsed = time.time() - start_time
    stats = vector_store.get_collection_stats()

    logger.info("\n" + "=" * 60)
    logger.info("Pipeline Complete!")
    logger.info(f"  PDFs processed: {len(pdf_files)}")
    logger.info(f"  Chunks created: {len(all_chunks)}")
    logger.info(f"  Documents in store: {stats['document_count']}")
    logger.info(f"  Time elapsed: {elapsed:.1f}s")
    logger.info("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FINALYTICS Ingestion Pipeline")
    parser.add_argument("input_dir", nargs="?", default="pdfs",
                        help="Directory containing PDF files (default: pdfs)")
    parser.add_argument("--clear", action="store_true",
                        help="Clear vector store before ingesting")
    parser.add_argument("--chunk-size", type=int, default=1500,
                        help="Chunk size in characters (default: 1500)")
    parser.add_argument("--chunk-overlap", type=int, default=200,
                        help="Overlap between chunks (default: 200)")

    args = parser.parse_args()
    run_pipeline(
        input_dir=args.input_dir,
        clear_store=args.clear,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap
    )
