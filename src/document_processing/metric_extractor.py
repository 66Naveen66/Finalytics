"""
Financial Metric Extraction Module for FINALYTICS.

Extracts key banking metrics (ROA, ROE, GNPA, NNPA, NIM, CRAR, etc.)
from extracted text using regex patterns. Enhanced version of nlp/extractor.py
with additional metrics and multi-value support.
"""

import re
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MetricExtractor:
    """Extract financial metrics from text using regex patterns."""

    def __init__(self):
        # Extended patterns for Indian banking metrics
        self.patterns = {
            'ROA': [
                r'Return\s+on\s+(?:Average\s+)?Assets.*?(\d+\.?\d*)\s*%',
                r'ROA\s*[:\-–]?\s*(\d+\.?\d*)\s*%',
            ],
            'ROE': [
                r'Return\s+on\s+(?:Average\s+)?Equity.*?(\d+\.?\d*)\s*%',
                r'ROE\s*[:\-–]?\s*(\d+\.?\d*)\s*%',
            ],
            'GNPA': [
                r'Gross\s+NPA\s*(?:Ratio|%|ratio)?.*?(\d+\.?\d*)\s*%',
                r'GNPA\s*(?:Ratio|%)?.*?(\d+\.?\d*)\s*%',
            ],
            'NNPA': [
                r'Net\s+NPA\s*(?:Ratio|%|ratio)?.*?(\d+\.?\d*)\s*%',
                r'NNPA\s*(?:Ratio|%)?.*?(\d+\.?\d*)\s*%',
            ],
            'NIM': [
                r'Net\s+Interest\s+Margin.*?(\d+\.?\d*)\s*%',
                r'NIM\s*[:\-–]?\s*(\d+\.?\d*)\s*%',
            ],
            'CRAR': [
                r'Capital\s+Adequacy\s+Ratio.*?(\d+\.?\d*)\s*%',
                r'CRAR\s*[:\-–]?\s*(\d+\.?\d*)\s*%',
                r'CAR\s*[:\-–]?\s*(\d+\.?\d*)\s*%',
            ],
            'CASA': [
                r'CASA\s*(?:Ratio|%)?.*?(\d+\.?\d*)\s*%',
                r'Current\s+Account.*?Savings\s+Account.*?(\d+\.?\d*)\s*%',
            ],
            'Cost_to_Income': [
                r'Cost[\s\-]+to[\s\-]+Income\s*(?:Ratio)?.*?(\d+\.?\d*)\s*%',
            ],
            'Net_Profit': [
                r'Net\s+Profit\s*(?:of|was|at|:)?\s*(?:₹|Rs\.?|INR)?\s*([\d,]+\.?\d*)\s*(?:Cr|Crore|crore)',
            ],
            'Total_Assets': [
                r'Total\s+Assets\s*(?:of|was|at|:)?\s*(?:₹|Rs\.?|INR)?\s*([\d,]+\.?\d*)\s*(?:Cr|Crore|crore|Lakh Crore)',
            ],
        }

    def extract_metrics(self, text: str) -> Dict[str, Optional[float]]:
        """
        Extract financial metrics from text.

        Args:
            text: Text content from financial document.

        Returns:
            Dict mapping metric names to extracted values (None if not found).
        """
        metrics = {}

        for metric_name, patterns in self.patterns.items():
            value = None
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
                if match:
                    raw_value = match.group(1).replace(',', '')
                    try:
                        value = float(raw_value)
                    except ValueError:
                        continue
                    break
            metrics[metric_name] = value

        return metrics

    def extract_all_occurrences(self, text: str, metric_name: str) -> List[float]:
        """
        Extract ALL occurrences of a metric (useful for time-series in tables).

        Args:
            text: Text content.
            metric_name: Name of the metric to search for.

        Returns:
            List of all found values.
        """
        if metric_name not in self.patterns:
            logger.warning(f"Unknown metric: {metric_name}")
            return []

        values = []
        for pattern in self.patterns[metric_name]:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                try:
                    raw_value = match.group(1).replace(',', '')
                    values.append(float(raw_value))
                except ValueError:
                    continue

        return values

    def extract_from_file(self, text_file_path: str) -> Dict[str, Optional[float]]:
        """
        Extract metrics from a saved text file.

        Args:
            text_file_path: Path to extracted text file.

        Returns:
            Dict of extracted metrics.
        """
        with open(text_file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        return self.extract_metrics(text)

    def extract_from_pdf(self, pdf_path: str) -> Dict[str, Optional[float]]:
        """
        Convenience method: extract text from PDF, then extract metrics.

        Args:
            pdf_path: Path to PDF file.

        Returns:
            Dict of extracted metrics.
        """
        from .pdf_extractor import PDFExtractor

        extractor = PDFExtractor()
        result = extractor.extract_text(pdf_path)
        return self.extract_metrics(result['full_text'])

    def batch_extract(self, text_dir: str) -> List[Dict[str, Any]]:
        """
        Extract metrics from all text files in a directory.

        Args:
            text_dir: Directory containing extracted text files.

        Returns:
            List of dicts with filename and extracted metrics.
        """
        text_dir = Path(text_dir)
        results = []

        for text_file in sorted(text_dir.rglob("*_text.txt")):
            try:
                metrics = self.extract_from_file(str(text_file))
                results.append({
                    'file': str(text_file),
                    'bank': text_file.parent.name,
                    'metrics': metrics
                })
                found = {k: v for k, v in metrics.items() if v is not None}
                logger.info(f"{text_file.name}: found {len(found)} metrics")
            except Exception as e:
                logger.error(f"Failed to extract from {text_file}: {e}")

        return results


# ---------- CLI Test ----------
if __name__ == "__main__":
    extractor = MetricExtractor()

    sample_text = """
    The Bank's performance was strong with Return on Assets
    (ROA) at 0.91% and Return on Equity (ROE) at 13.23%.
    Asset quality improved with Gross NPA at 2.78% and
    Net NPA at 0.76%. Net Interest Margin was 3.12%.
    Capital Adequacy Ratio (CRAR) was robust at 16.8%.
    CASA ratio stood at 45.2%.
    The Bank reported a Net Profit of ₹50,232 Crore.
    Cost-to-Income Ratio improved to 52.3%.
    """

    metrics = extractor.extract_metrics(sample_text)
    print("Extracted Metrics:")
    print("-" * 40)
    for name, value in metrics.items():
        status = f"{value}" if value is not None else "Not Found"
        print(f"  {name:20s}: {status}")
