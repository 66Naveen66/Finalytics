from nlp.extractor import FinancialMetricExtractor

def run_test():
    extractor = FinancialMetricExtractor()
    
    sample_text = """
    The bank reported a Net Profit of ₹ 10,000 Cr.
    This translates to a Return on Assets (ROA) of 2.1%.
    Return on Equity (ROE) stood at 18.5%.
    Gross NPA ratio improved to 1.2% while Net NPA was 0.3%.
    Capital Adequacy Ratio (CRAR) was robust at 16.8%.
    """
    
    print("Testing NLP Metric Extraction on Sample Text:")
    metrics = extractor.extract_metrics(sample_text)
    
    print(metrics)
    
    expected = {
        "ROA": 2.1,
        "ROE": 18.5,
        "GNPA": 1.2,
        "NNPA": 0.3,
        "CRAR": 16.8,
        "CASA": None 
    }
    
    # Simple assertion-like check
    for k, v in expected.items():
        if metrics.get(k) == v:
            print(f"[PASS] {k}: {v}")
        else:
            print(f"[FAIL] {k}: expected {v}, got {metrics.get(k)}")

if __name__ == "__main__":
    run_test()
