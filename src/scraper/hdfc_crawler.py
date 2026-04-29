from .playwright_scraper import PlaywrightScraper
from bs4 import BeautifulSoup
from typing import Dict, Any, List

class HDFCScraper(PlaywrightScraper):
    """
    Specialized Scraper for HDFC Bank Investor Relations page.
    """
    
    BASE_URL = "https://www.hdfcbank.com/personal/about-us/investor-relations/financial-results"

    def extract_data(self, html_content: str) -> Dict[str, Any]:
        """
        Extracts financial results links and key text from HDFC Bank's page.
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        title = soup.title.string if soup.title else "No Title"
        
        # Extract links to Financial Results PDFs or pages
        # This selector is hypothetical and needs adjustment based on actual site structure
        # Often these links are inside specific containers.
        report_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)
            if "Financial Results" in text or "Annual Report" in text:
                report_links.append({"text": text, "url": href})
        
        # extracting main content text
        main_content = soup.get_text(separator=' ', strip=True)[:5000] # limiting size
        
        return {
            "bank": "HDFC Bank",
            "title": title,
            "financial_reports": report_links,
            "content_snippet": main_content
        }
