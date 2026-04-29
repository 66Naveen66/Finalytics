"""
News Fetcher Module for FINALYTICS.

Fetches real-time banking news using Google News RSS feeds.
Parses, deduplicates, and maps news to specific banks.
"""

import feedparser
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from html import unescape
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Bank name patterns for mapping news to banks
BANK_PATTERNS = {
    'SBI': [r'\bSBI\b', r'State Bank of India', r'\bSBIN\b'],
    'HDFC': [r'\bHDFC\s*Bank\b', r'\bHDFCBANK\b', r'\bHDFC\b'],
    'ICICI': [r'\bICICI\s*Bank\b', r'\bICICIBANK\b', r'\bICICI\b'],
    'Axis': [r'\bAxis\s*Bank\b', r'\bAXISBANK\b'],
    'Kotak': [r'\bKotak\b', r'Kotak Mahindra', r'\bKOTAKBANK\b'],
    'BoB': [r'Bank of Baroda', r'\bBOB\b', r'\bBANKBARODA\b'],
    'PNB': [r'\bPNB\b', r'Punjab National Bank'],
    'Canara': [r'Canara Bank', r'\bCANBK\b'],
    'IndusInd': [r'IndusInd\s*Bank', r'\bINDUSINDBK\b'],
    'YES_Bank': [r'YES\s*Bank', r'\bYESBANK\b'],
}


class NewsFetcher:
    """Fetch and parse banking news from RSS feeds."""

    def __init__(self):
        self.base_url = "https://news.google.com/rss/search"
        self.cache: Dict[str, List[Dict]] = {}

    def fetch_bank_news(
        self,
        bank_name: str,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Fetch recent news for a specific bank.

        Args:
            bank_name: Bank name (e.g., 'SBI').
            max_results: Maximum articles to return.

        Returns:
            List of news article dicts.
        """
        search_queries = {
            'SBI': 'State Bank of India OR SBI bank',
            'HDFC': 'HDFC Bank',
            'ICICI': 'ICICI Bank',
            'Axis': 'Axis Bank',
            'Kotak': 'Kotak Mahindra Bank',
            'BoB': 'Bank of Baroda',
            'PNB': 'Punjab National Bank PNB',
            'Canara': 'Canara Bank',
            'IndusInd': 'IndusInd Bank',
            'YES_Bank': 'YES Bank',
        }

        query = search_queries.get(bank_name, bank_name)
        return self._fetch_rss(query, bank_name, max_results)

    def fetch_sector_news(self, max_results: int = 15) -> List[Dict[str, Any]]:
        """Fetch general Indian banking sector news."""
        return self._fetch_rss(
            "Indian banking sector OR RBI bank regulation",
            "Sector",
            max_results
        )

    def _fetch_rss(
        self,
        query: str,
        tag: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """Fetch and parse Google News RSS feed."""
        url = f"{self.base_url}?q={query.replace(' ', '+')}&hl=en-IN&gl=IN&ceid=IN:en"

        try:
            feed = feedparser.parse(url)
            articles = []

            for entry in feed.entries[:max_results]:
                # Clean HTML from title and summary
                title = self._clean_html(entry.get('title', ''))
                summary = self._clean_html(entry.get('summary', ''))

                # Parse publish date
                published = entry.get('published', '')
                try:
                    pub_date = datetime(*entry.published_parsed[:6]) if entry.get('published_parsed') else None
                except Exception:
                    pub_date = None

                # Extract source name
                source = entry.get('source', {}).get('title', 'Unknown')

                # Detect which banks are mentioned
                mentioned_banks = self._detect_banks(title + ' ' + summary)

                articles.append({
                    'title': title,
                    'summary': summary,
                    'link': entry.get('link', ''),
                    'published': published,
                    'pub_date': pub_date,
                    'source': source,
                    'tag': tag,
                    'mentioned_banks': mentioned_banks,
                })

            logger.info(f"Fetched {len(articles)} articles for '{tag}'")
            return articles

        except Exception as e:
            logger.error(f"Failed to fetch news for '{tag}': {e}")
            return []

    def _clean_html(self, text: str) -> str:
        """Remove HTML tags and decode entities."""
        text = re.sub(r'<[^>]+>', '', text)
        text = unescape(text)
        return text.strip()

    def _detect_banks(self, text: str) -> List[str]:
        """Detect which banks are mentioned in text."""
        found = []
        for bank, patterns in BANK_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    found.append(bank)
                    break
        return found

    def fetch_all_banks_news(
        self,
        bank_names: List[str],
        max_per_bank: int = 5
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Fetch news for multiple banks."""
        all_news = {}
        for bank in bank_names:
            all_news[bank] = self.fetch_bank_news(bank, max_results=max_per_bank)
        return all_news


# ---------- CLI Test ----------
if __name__ == "__main__":
    fetcher = NewsFetcher()

    news = fetcher.fetch_bank_news("SBI", max_results=5)
    print(f"Found {len(news)} articles for SBI:")
    for article in news:
        print(f"  [{article['source']}] {article['title']}")
        print(f"    Banks mentioned: {article['mentioned_banks']}")
