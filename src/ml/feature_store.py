"""
Feature Store for FINALYTICS ML Pipeline.

Builds and manages structured financial datasets for ML models.
Stores per-bank, per-year feature vectors: ROE, GNPA, CAR, NIM, etc.
"""

import pandas as pd
import numpy as np
import json
import os
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

# Default feature columns used across all ML models
FEATURE_COLUMNS = ['ROA', 'ROE', 'GNPA', 'NNPA', 'NIM', 'CRAR', 'CASA', 'Cost_to_Income']

# Sample data for 10 Indian banks (realistic values for demonstration)
# In production, this would be populated from RAG-extracted metrics
SAMPLE_BANK_DATA = {
    'SBI':      {'2022': {'ROA': 0.67, 'ROE': 13.92, 'GNPA': 3.97, 'NNPA': 1.02, 'NIM': 3.12, 'CRAR': 13.83, 'CASA': 45.3, 'Cost_to_Income': 55.6},
                 '2023': {'ROA': 0.96, 'ROE': 20.32, 'GNPA': 2.78, 'NNPA': 0.67, 'NIM': 3.58, 'CRAR': 14.68, 'CASA': 43.8, 'Cost_to_Income': 52.3},
                 '2024': {'ROA': 1.04, 'ROE': 21.53, 'GNPA': 2.24, 'NNPA': 0.57, 'NIM': 3.43, 'CRAR': 14.28, 'CASA': 40.7, 'Cost_to_Income': 53.1}},
    'HDFC':     {'2022': {'ROA': 1.92, 'ROE': 16.37, 'GNPA': 1.17, 'NNPA': 0.32, 'NIM': 4.00, 'CRAR': 18.90, 'CASA': 47.5, 'Cost_to_Income': 41.2},
                 '2023': {'ROA': 1.97, 'ROE': 16.81, 'GNPA': 1.12, 'NNPA': 0.27, 'NIM': 3.67, 'CRAR': 19.30, 'CASA': 45.2, 'Cost_to_Income': 40.9},
                 '2024': {'ROA': 1.94, 'ROE': 16.45, 'GNPA': 1.24, 'NNPA': 0.33, 'NIM': 3.46, 'CRAR': 18.80, 'CASA': 38.2, 'Cost_to_Income': 42.1}},
    'ICICI':    {'2022': {'ROA': 1.84, 'ROE': 15.67, 'GNPA': 3.60, 'NNPA': 0.76, 'NIM': 3.96, 'CRAR': 19.16, 'CASA': 48.0, 'Cost_to_Income': 38.5},
                 '2023': {'ROA': 2.15, 'ROE': 17.65, 'GNPA': 2.55, 'NNPA': 0.48, 'NIM': 4.90, 'CRAR': 18.34, 'CASA': 45.8, 'Cost_to_Income': 37.8},
                 '2024': {'ROA': 2.36, 'ROE': 18.78, 'GNPA': 2.16, 'NNPA': 0.42, 'NIM': 4.53, 'CRAR': 16.33, 'CASA': 43.6, 'Cost_to_Income': 38.2}},
    'Axis':     {'2022': {'ROA': 0.84, 'ROE': 10.84, 'GNPA': 2.82, 'NNPA': 0.73, 'NIM': 3.47, 'CRAR': 18.54, 'CASA': 44.7, 'Cost_to_Income': 46.8},
                 '2023': {'ROA': 1.05, 'ROE': 14.24, 'GNPA': 2.02, 'NNPA': 0.39, 'NIM': 4.02, 'CRAR': 17.64, 'CASA': 44.2, 'Cost_to_Income': 44.3},
                 '2024': {'ROA': 1.76, 'ROE': 18.61, 'GNPA': 1.43, 'NNPA': 0.31, 'NIM': 4.07, 'CRAR': 16.63, 'CASA': 42.5, 'Cost_to_Income': 43.5}},
    'Kotak':    {'2022': {'ROA': 2.12, 'ROE': 13.47, 'GNPA': 2.34, 'NNPA': 0.64, 'NIM': 4.62, 'CRAR': 22.69, 'CASA': 60.5, 'Cost_to_Income': 44.9},
                 '2023': {'ROA': 2.25, 'ROE': 14.82, 'GNPA': 1.78, 'NNPA': 0.37, 'NIM': 5.33, 'CRAR': 22.36, 'CASA': 52.5, 'Cost_to_Income': 46.2},
                 '2024': {'ROA': 2.27, 'ROE': 14.82, 'GNPA': 1.39, 'NNPA': 0.34, 'NIM': 5.22, 'CRAR': 22.33, 'CASA': 49.5, 'Cost_to_Income': 47.1}},
    'BoB':      {'2022': {'ROA': 0.37, 'ROE': 7.38, 'GNPA': 6.61, 'NNPA': 1.72, 'NIM': 2.81, 'CRAR': 15.68, 'CASA': 38.4, 'Cost_to_Income': 49.3},
                 '2023': {'ROA': 0.62, 'ROE': 14.35, 'GNPA': 3.79, 'NNPA': 0.89, 'NIM': 3.16, 'CRAR': 16.36, 'CASA': 40.1, 'Cost_to_Income': 47.8},
                 '2024': {'ROA': 0.88, 'ROE': 17.80, 'GNPA': 2.92, 'NNPA': 0.68, 'NIM': 3.18, 'CRAR': 16.31, 'CASA': 39.3, 'Cost_to_Income': 46.5}},
    'PNB':      {'2022': {'ROA': 0.18, 'ROE': 4.10, 'GNPA': 11.78, 'NNPA': 4.80, 'NIM': 2.79, 'CRAR': 14.50, 'CASA': 44.2, 'Cost_to_Income': 54.8},
                 '2023': {'ROA': 0.37, 'ROE': 8.80, 'GNPA': 7.73, 'NNPA': 1.98, 'NIM': 3.00, 'CRAR': 15.50, 'CASA': 43.4, 'Cost_to_Income': 53.0},
                 '2024': {'ROA': 0.56, 'ROE': 12.58, 'GNPA': 5.73, 'NNPA': 0.96, 'NIM': 2.97, 'CRAR': 15.97, 'CASA': 41.2, 'Cost_to_Income': 51.2}},
    'Canara':   {'2022': {'ROA': 0.43, 'ROE': 10.14, 'GNPA': 7.51, 'NNPA': 2.65, 'NIM': 2.80, 'CRAR': 14.90, 'CASA': 33.2, 'Cost_to_Income': 50.1},
                 '2023': {'ROA': 0.67, 'ROE': 17.18, 'GNPA': 5.35, 'NNPA': 1.73, 'NIM': 2.98, 'CRAR': 16.28, 'CASA': 33.0, 'Cost_to_Income': 48.2},
                 '2024': {'ROA': 0.93, 'ROE': 21.39, 'GNPA': 4.23, 'NNPA': 1.27, 'NIM': 3.02, 'CRAR': 16.52, 'CASA': 32.8, 'Cost_to_Income': 46.8}},
    'IndusInd': {'2022': {'ROA': 1.41, 'ROE': 13.07, 'GNPA': 2.35, 'NNPA': 0.71, 'NIM': 4.20, 'CRAR': 18.42, 'CASA': 42.0, 'Cost_to_Income': 43.5},
                 '2023': {'ROA': 1.55, 'ROE': 14.32, 'GNPA': 1.98, 'NNPA': 0.62, 'NIM': 4.28, 'CRAR': 17.93, 'CASA': 41.3, 'Cost_to_Income': 43.8},
                 '2024': {'ROA': 1.58, 'ROE': 14.87, 'GNPA': 1.92, 'NNPA': 0.57, 'NIM': 4.25, 'CRAR': 17.67, 'CASA': 39.8, 'Cost_to_Income': 44.2}},
    'YES_Bank': {'2022': {'ROA': 0.19, 'ROE': 2.36, 'GNPA': 13.93, 'NNPA': 4.52, 'NIM': 2.40, 'CRAR': 17.40, 'CASA': 31.0, 'Cost_to_Income': 62.0},
                 '2023': {'ROA': 0.35, 'ROE': 4.07, 'GNPA': 2.20, 'NNPA': 0.56, 'NIM': 2.60, 'CRAR': 17.90, 'CASA': 30.8, 'Cost_to_Income': 65.4},
                 '2024': {'ROA': 0.42, 'ROE': 4.83, 'GNPA': 1.73, 'NNPA': 0.43, 'NIM': 2.50, 'CRAR': 18.10, 'CASA': 30.5, 'Cost_to_Income': 67.2}},
}


class FeatureStore:
    """
    Manages structured financial feature data for ML models.
    Data can come from RAG-extracted metrics or the built-in sample dataset.
    """

    def __init__(self, data_path: str = "data/features"):
        self.data_path = data_path
        os.makedirs(data_path, exist_ok=True)
        self.data: Dict[str, Dict[str, Dict[str, float]]] = {}
        self._load_or_init()

    def _load_or_init(self):
        """Load saved features or initialize from sample data."""
        filepath = os.path.join(self.data_path, "feature_store.json")
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                self.data = json.load(f)
            logger.info(f"Loaded feature store: {len(self.data)} banks")
        else:
            self.data = SAMPLE_BANK_DATA
            self.save()
            logger.info("Initialized feature store with sample data")

    def save(self):
        """Persist feature store to disk."""
        filepath = os.path.join(self.data_path, "feature_store.json")
        with open(filepath, 'w') as f:
            json.dump(self.data, f, indent=2)

    def update_bank(self, bank: str, year: str, metrics: Dict[str, float]):
        """Add or update metrics for a bank-year pair."""
        if bank not in self.data:
            self.data[bank] = {}
        self.data[bank][year] = metrics
        self.save()
        logger.info(f"Updated {bank}/{year}: {list(metrics.keys())}")

    def get_bank(self, bank: str) -> Dict[str, Dict[str, float]]:
        """Get all years for a bank."""
        return self.data.get(bank, {})

    def get_bank_year(self, bank: str, year: str) -> Dict[str, float]:
        """Get a specific bank-year feature vector."""
        return self.data.get(bank, {}).get(year, {})

    def get_latest(self, bank: str) -> Dict[str, float]:
        """Get the most recent year's features for a bank."""
        years = self.data.get(bank, {})
        if not years:
            return {}
        latest_year = max(years.keys())
        return years[latest_year]

    def get_all_banks(self) -> List[str]:
        """List all banks in the store."""
        return list(self.data.keys())

    def get_all_years(self, bank: str) -> List[str]:
        """List all years for a bank."""
        return sorted(self.data.get(bank, {}).keys())

    def to_dataframe(self, year: Optional[str] = None) -> pd.DataFrame:
        """
        Convert feature store to a pandas DataFrame.

        Args:
            year: If specified, only include data for that year.
                  If None, uses the latest year for each bank.

        Returns:
            DataFrame with banks as rows and metrics as columns.
        """
        rows = []
        for bank in self.data:
            if year:
                metrics = self.get_bank_year(bank, year)
            else:
                metrics = self.get_latest(bank)
            if metrics:
                row = {'Bank': bank}
                row.update(metrics)
                rows.append(row)

        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.set_index('Bank')
        return df

    def to_ml_matrix(self, year: Optional[str] = None) -> tuple:
        """
        Get feature matrix ready for ML models.

        Returns:
            (X: np.ndarray, bank_names: list, feature_names: list)
        """
        df = self.to_dataframe(year)
        if df.empty:
            return np.array([]), [], []

        # Use only standard feature columns that exist
        available = [c for c in FEATURE_COLUMNS if c in df.columns]
        X = df[available].fillna(0).values
        return X, df.index.tolist(), available

    def get_trend(self, bank: str, metric: str) -> List[Dict[str, Any]]:
        """Get YoY trend for a specific metric."""
        bank_data = self.data.get(bank, {})
        trend = []
        for year in sorted(bank_data.keys()):
            val = bank_data[year].get(metric)
            if val is not None:
                trend.append({'year': year, 'value': val})
        return trend


# ---------- CLI Test ----------
if __name__ == "__main__":
    fs = FeatureStore()
    print(f"Banks: {fs.get_all_banks()}")
    print(f"\nSBI latest: {fs.get_latest('SBI')}")
    print(f"\nDataFrame:\n{fs.to_dataframe()}")

    X, banks, features = fs.to_ml_matrix()
    print(f"\nML matrix: shape={X.shape}, banks={banks}")
