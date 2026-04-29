import re
from typing import Dict, Any, List

class FinancialMetricExtractor:
    """
    Extracts financial metrics from text or HTML using regex and heuristics.
    """

    def __init__(self):
        # Common patterns for financial metrics
        self.patterns = {
            "ROA": r"(?i)Return on Assets.*?(\d+\.?\d*)%",
            "ROE": r"(?i)Return on Equity.*?(\d+\.?\d*)%",
            "GNPA": r"(?i)Gross NPA.*?(\d+\.?\d*)%",
            "NNPA": r"(?i)Net NPA.*?(\d+\.?\d*)%",
            "CRAR": r"(?i)Capital Adequacy Ratio.*?(\d+\.?\d*)%",
            "CASA": r"(?i)CASA.*?(\d+\.?\d*)%",
        }

    def extract_metrics(self, text: str) -> Dict[str, Any]:
        """
        Extracts metrics based on defined patterns.
        """
        extracted_data = {}
        for metric, pattern in self.patterns.items():
            match = re.search(pattern, text)
            if match:
                extracted_data[metric] = float(match.group(1))
            else:
                extracted_data[metric] = None
        
        return extracted_data

    def extract_tables(self, html_content: str) -> List[Any]:
        """
        Extracts tables from HTML (placeholder for more complex logic).
        """
        # In a real implementation, use pandas.read_html or BeautifulSoup to parse tables
        return []
