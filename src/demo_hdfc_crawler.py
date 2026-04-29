from scraper.hdfc_crawler import HDFCScraper
import os

def run_hdfc_crawler():
    print("Starting HDFC Bank Crawler...")
    url = HDFCScraper.BASE_URL
    
    scraper = HDFCScraper(base_url=url)
    
    print(f"Fetching {url}... (This may take a moment)")
    content = scraper.fetch_page(url)
    
    if content:
        print("Page fetched successfully.")
        data = scraper.extract_data(content)
        
        output_path = "data/raw/hdfc_financials.json"
        scraper.save_data(data, output_path)
        
        print(f"Extracted Title: {data.get('title')}")
        print(f"Found {len(data.get('financial_reports', []))} financial report links.")
        for link in data.get('financial_reports', [])[:5]:
            print(f" - {link['text']}: {link['url']}")
    else:
        print("Failed to fetch page.")

if __name__ == "__main__":
    run_hdfc_crawler()
