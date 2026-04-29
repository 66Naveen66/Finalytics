from playwright.sync_api import sync_playwright
from typing import Dict, Any
import json
import os
from .base import BaseScraper
import time

class PlaywrightScraper(BaseScraper):
    """
    A scraper using Playwright for dynamic pages.
    """

    def fetch_page(self, url: str) -> str:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, wait_until="networkidle")
                # Wait for any dynamic content if needed
                time.sleep(2) 
                content = page.content()
                browser.close()
                return content
        except Exception as e:
            print(f"Error fetching {url} with Playwright: {e}")
            return ""

    def extract_data(self, html_content: str) -> Dict[str, Any]:
        # Implement specific extraction logic here, or use BeautifulSoup on the returned HTML
        # For now, return basic info
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        
        title = soup.title.string if soup.title else "No Title"
        text_content = soup.get_text(separator=' ', strip=True)

        return {
            "title": title,
            "content": text_content,
            "html_snippet": html_content[:2000] 
        }

    def save_data(self, data: Dict[str, Any], filepath: str):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Data saved to {filepath}")
