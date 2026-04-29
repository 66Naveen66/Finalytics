import requests
from bs4 import BeautifulSoup
from typing import Dict, Any
import json
import os
from .base import BaseScraper

class SimpleScraper(BaseScraper):
    """
    A simple scraper using requests and BeautifulSoup for static pages.
    """

    def setup_session(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
        })

    def fetch_page(self, url: str) -> str:
        if not hasattr(self, 'session'):
            self.setup_session()
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return ""

    def extract_data(self, html_content: str) -> Dict[str, Any]:
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Example extraction logic - to be refined based on target site structure
        title = soup.title.string if soup.title else "No Title"
        text_content = soup.get_text(separator=' ', strip=True)
        
        return {
            "title": title,
            "content": text_content,
            "html": html_content[:1000] # Storing snippet for debugging
        }

    def save_data(self, data: Dict[str, Any], filepath: str):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Data saved to {filepath}")
