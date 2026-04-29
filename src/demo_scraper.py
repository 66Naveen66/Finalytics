from scraper.simple_scraper import SimpleScraper
import os

def run_demo():
    print("Testing SimpleScraper...")
    
    # Target URL: Example - HDFC Bank Investor Relations (just main page for demo)
    # Using a generic financial news site or bank site for demonstration
    target_url = "https://www.rbi.org.in/" 
    
    scraper = SimpleScraper(base_url=target_url)
    scraper.setup_session()
    
    print(f"Fetching {target_url}...")
    content = scraper.fetch_page(target_url)
    
    if content:
        print("Page fetched successfully.")
        data = scraper.extract_data(content)
        
        output_path = "data/raw/rbi_demo.json"
        scraper.save_data(data, output_path)
        print(f"Extracted Title: {data.get('title')}")
    else:
        print("Failed to fetch page.")

if __name__ == "__main__":
    run_demo()
