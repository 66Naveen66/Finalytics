"""
PDF Text Extraction Module for FINALYTICS.

Extracts text content from bank annual reports and financial PDFs
using PyPDF2, with fallback to pdfplumber for scanned/complex layouts.
"""

import PyPDF2
import pdfplumber
from pathlib import Path
from typing import Dict, List, Optional, Any
import json
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract text from PDF files (annual reports, quarterly results)."""

    def __init__(self, output_dir: str = "data/processed"):
        """
        Args:
            output_dir: Directory to save extracted text files.
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def extract_text(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract all text from a PDF file.

        Tries PyPDF2 first; falls back to pdfplumber if extraction is poor.

        Args:
            pdf_path: Path to the PDF file.

        Returns:
            dict with 'full_text', 'pages', 'page_count', 'source_file'
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        logger.info(f"Extracting text from: {pdf_path.name}")

        # Try pdfplumber first to extract tables securely
        try:
            result = self._extract_with_pdfplumber(pdf_path)
        except Exception as e:
            logger.warning(f"pdfplumber completely failed on {pdf_path.name} ({e}), falling back to PyPDF2...")
            result = {'full_text': '', 'page_count': 0}

        # Fallback to PyPDF2 if pdfplumber got very little text
        avg_chars_per_page = len(result.get('full_text', '')) / max(result.get('page_count', 1), 1)
        if avg_chars_per_page < 100:
            logger.info(f"pdfplumber extracted little text ({avg_chars_per_page:.0f} chars/page), falling back to PyPDF2...")
            result = self._extract_with_pypdf2(pdf_path)

        result['source_file'] = str(pdf_path)
        logger.info(f"Extracted {result['page_count']} pages, {len(result['full_text'])} total characters")
        return result

    def _extract_with_pypdf2(self, pdf_path: Path) -> Dict[str, Any]:
        """Extract text using PyPDF2."""
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            pages = []
            full_text = ""

            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text = page.extract_text() or ""

                pages.append({
                    'page_number': page_num + 1,
                    'text': text,
                    'char_count': len(text)
                })

                full_text += f"\n\n--- Page {page_num + 1} ---\n\n{text}"

            return {
                'full_text': full_text,
                'pages': pages,
                'page_count': len(pdf_reader.pages),
                'extraction_method': 'pypdf2'
            }

    def _extract_with_pdfplumber(self, pdf_path: Path) -> Dict[str, Any]:
        """Extract text and tables using pdfplumber, prioritizing Markdown format."""
        pages = []
        full_text = ""

        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                # 1. Extract standard text safely
                text = page.extract_text(layout=True) or (page.extract_text() or "")
                
                # 2. Extract tables
                tables = page.extract_tables()
                md_tables = []
                for table in tables:
                    if not table: continue
                    clean_table = [[str(cell).replace('\n', ' ').strip() if cell else "" for cell in row] for row in table]
                    if len(clean_table) > 1:
                        headers = clean_table[0]
                        separator = ["---"] * len(headers)
                        md_rows = ["| " + " | ".join(headers) + " |", "| " + " | ".join(separator) + " |"]
                        for row in clean_table[1:]:
                            row = row + [""] * max(0, len(headers) - len(row))
                            md_rows.append("| " + " | ".join(row[:len(headers)]) + " |")
                        md_tables.append("\n".join(md_rows))

                # 3. Detect images
                image_notes = []
                for img in page.images:
                    bbox = f"({img.get('x0', 0):.1f}, {img.get('top', 0):.1f})"
                    image_notes.append(f"[Image detected at {bbox}]")

                page_content = text
                if md_tables:
                    page_content += "\n\n### Extracted Tables:\n\n" + "\n\n".join(md_tables)
                if image_notes:
                    page_content += "\n\n### Extracted Images:\n\n" + "\n".join(image_notes)

                pages.append({
                    'page_number': page_num + 1,
                    'text': page_content,
                    'char_count': len(page_content)
                })

                full_text += f"\n\n--- Page {page_num + 1} ---\n\n{page_content}"

            return {
                'full_text': full_text,
                'pages': pages,
                'page_count': len(pdf.pages),
                'extraction_method': 'pdfplumber_with_tables'
            }

    def extract_and_save(self, pdf_path: str, bank_name: Optional[str] = None) -> str:
        """
        Extract text from a PDF and save to the processed directory.

        Args:
            pdf_path: Path to the PDF file.
            bank_name: Optional bank name for organizing output.

        Returns:
            Path to the saved text file.
        """
        result = self.extract_text(pdf_path)

        # Determine output filename
        pdf_name = Path(pdf_path).stem
        if bank_name:
            out_dir = self.output_dir / bank_name
            out_dir.mkdir(parents=True, exist_ok=True)
        else:
            out_dir = self.output_dir

        text_path = out_dir / f"{pdf_name}_text.txt"
        meta_path = out_dir / f"{pdf_name}_meta.json"

        # Save full text
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(result['full_text'])

        # Save metadata (without full text to save space)
        meta = {
            'source_file': result['source_file'],
            'page_count': result['page_count'],
            'total_characters': len(result['full_text']),
            'extraction_method': result['extraction_method'],
            'pages_summary': [
                {'page': p['page_number'], 'chars': p['char_count']}
                for p in result['pages']
            ]
        }
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(meta, f, indent=2)

        logger.info(f"Saved extracted text to: {text_path}")
        return str(text_path)

    def extract_all(self, directory: str) -> List[Dict[str, Any]]:
        """
        Extract text from all PDFs in a directory (recursively).

        Args:
            directory: Path to directory containing PDF files.

        Returns:
            List of extraction results.
        """
        directory = Path(directory)
        pdf_files = list(directory.rglob("*.pdf"))

        if not pdf_files:
            logger.warning(f"No PDF files found in: {directory}")
            return []

        logger.info(f"Found {len(pdf_files)} PDF files in {directory}")

        results = []
        for pdf_file in sorted(pdf_files):
            try:
                # Infer bank name from parent directory
                bank_name = pdf_file.parent.name if pdf_file.parent != directory else None
                self.extract_and_save(str(pdf_file), bank_name=bank_name)
                results.append({
                    'file': str(pdf_file),
                    'status': 'success'
                })
            except Exception as e:
                logger.error(f"Failed to extract {pdf_file}: {e}")
                results.append({
                    'file': str(pdf_file),
                    'status': 'error',
                    'error': str(e)
                })

        success_count = sum(1 for r in results if r['status'] == 'success')
        logger.info(f"Extraction complete: {success_count}/{len(results)} successful")
        return results


# ---------- CLI Test ----------
if __name__ == "__main__":
    import sys

    extractor = PDFExtractor()

    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        result = extractor.extract_text(pdf_path)
        print(f"Extracted {result['page_count']} pages")
        print(f"Total characters: {len(result['full_text'])}")
        print(f"Extraction method: {result['extraction_method']}")
        print(f"\nFirst 500 characters:")
        print(result['full_text'][:500])
    else:
        # Try to extract all PDFs from data/raw
        results = extractor.extract_all("data/raw")
        if not results:
            print("No PDFs found. Place PDF files in data/raw/<BankName>/ directories.")
            print("Example: data/raw/SBI/SBI_Annual_Report_2023.pdf")
