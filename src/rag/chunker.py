"""
Document Chunker for FINALYTICS.

Splits extracted text into overlapping chunks suitable for embedding
and retrieval. Uses NLTK sentence tokenization for clean boundaries.
"""

import nltk
from typing import List, Dict, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download punkt tokenizer data (only needed once)
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)


class DocumentChunker:
    """Chunk documents into smaller pieces for embedding."""

    def __init__(self, chunk_size: int = 1500, overlap: int = 200):
        """
        Args:
            chunk_size: Maximum characters per chunk.
            overlap: Characters of overlap between consecutive chunks.
        """
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_by_sentences(self, text: str) -> List[str]:
        """
        Chunk text by sentences, respecting size limits with overlap.
        Preserves Markdown tables as single blocks where possible.
        """
        blocks = text.split('\n\n')
        chunks = []
        current_chunk: List[str] = []
        current_size = 0

        for block in blocks:
            block = block.strip()
            if not block:
                continue
                
            # If this block looks like a table, keep it together (flush current chunk first)
            if '|' in block and '---' in block:
                if current_chunk:
                    chunks.append(' '.join(current_chunk))
                    current_chunk = []
                    current_size = 0
                
                # Append table as an atomic chunk
                chunks.append(block)
                continue

            # Regular text block - chunk by sentences
            sentences = nltk.sent_tokenize(block)
            
            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence: continue

                sentence_size = len(sentence)
                if current_size + sentence_size > self.chunk_size and current_chunk:
                    chunks.append(' '.join(current_chunk))
                    
                    overlap_sentences = []
                    overlap_size = 0
                    for s in reversed(current_chunk):
                        if overlap_size + len(s) > self.overlap: break
                        overlap_sentences.insert(0, s)
                        overlap_size += len(s)

                    current_chunk = overlap_sentences + [sentence]
                    current_size = sum(len(s) for s in current_chunk)
                else:
                    current_chunk.append(sentence)
                    current_size += sentence_size

        if current_chunk:
            chunks.append(' '.join(current_chunk))

        return chunks

    def chunk_with_metadata(
        self,
        text: str,
        bank: str,
        year: Optional[int] = None,
        source_file: Optional[str] = None,
        doc_type: str = "annual_report"
    ) -> List[Dict[str, Any]]:
        """
        Chunk text and attach metadata to each chunk.

        Args:
            text: Full text to chunk.
            bank: Bank name (e.g., "SBI").
            year: Fiscal year.
            source_file: Original filename.
            doc_type: Type of document.

        Returns:
            List of dicts with 'text' and 'metadata'.
        """
        chunks = self.chunk_by_sentences(text)

        result = []
        for i, chunk_text in enumerate(chunks):
            meta = {
                'bank': bank,
                'source_file': source_file or '',
                'doc_type': doc_type,
                'chunk_index': i,
                'total_chunks': len(chunks),
                'char_count': len(chunk_text)
            }
            if year is not None:
                meta['year'] = year

            result.append({
                'text': chunk_text,
                'metadata': meta
            })

        return result


# ---------- CLI Test ----------
if __name__ == "__main__":
    chunker = DocumentChunker()

    sample_text = """
    State Bank of India reported strong financial performance in FY2023.
    The bank's Return on Assets (ROA) improved to 0.91% from 0.67% in the previous year.
    Return on Equity (ROE) stood at 13.23%, reflecting improved profitability.
    Gross NPA ratio came down to 2.78% from 3.97%, showing significant improvement in asset quality.
    Net NPA was at a comfortable level of 0.76%.
    The bank's Capital Adequacy Ratio (CRAR) was 16.8%, well above the regulatory requirement.
    Net Interest Margin improved to 3.12% driven by healthy loan growth.
    Total deposits grew by 10.2% year-on-year to reach ₹45,00,000 Crore.
    Advances grew by 15.3% to ₹33,00,000 Crore.
    The bank opened 500 new branches during the year, taking the total network to 22,405 branches.
    Digital transactions continued to grow with YONO registrations crossing 6 crore.
    The bank maintained its market leadership position in home loans and auto loans.
    Cost-to-Income Ratio improved to 52.3% from 55.1% in the previous year.
    Operating profit grew by 18% to ₹70,000 Crore.
    The bank declared a dividend of ₹11.30 per share for FY2023.
    """ * 5  # Repeat to get more text for chunking demo

    chunks = chunker.chunk_by_sentences(sample_text)
    print(f"Created {len(chunks)} chunks from {len(sample_text)} characters")
    print(f"Average chunk size: {sum(len(c) for c in chunks) / len(chunks):.0f} chars")
    print(f"\nFirst chunk preview ({len(chunks[0])} chars):")
    print(chunks[0][:300] + "...")
