from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseScraper(ABC):
    """
    Abstract base class for all web scrapers.
    """
    
    def __init__(self, base_url: str):
        self.base_url = base_url

    @abstractmethod
    def fetch_page(self, url: str) -> str:
        """
        Fetches the content of a page.
        """
        pass

    @abstractmethod
    def extract_data(self, html_content: str) -> Dict[str, Any]:
        """
        Extracts structured data from HTML content.
        """
        pass

    @abstractmethod
    def save_data(self, data: Dict[str, Any], filepath: str):
        """
        Saves the extracted data to a file.
        """
        pass
