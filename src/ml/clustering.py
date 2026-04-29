"""
Bank Clustering Module for FINALYTICS.

Groups banks into archetypes using KMeans:
- High Growth Performer
- Stable & Safe
- Risky / Under Pressure

Uses normalized financial features for fair comparison.
"""

import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

# Cluster profile templates (assigned based on centroid characteristics)
CLUSTER_PROFILES = {
    'HIGH_GROWTH': {
        'label': 'High Growth Performer',
        'icon': '🚀',
        'color': '#22c55e',
        'description': 'Strong profitability metrics with improving asset quality and high growth trajectory.',
    },
    'STABLE': {
        'label': 'Stable & Reliable',
        'icon': '🛡️',
        'color': '#3b82f6',
        'description': 'Consistent performance with moderate risk. Well-capitalized with steady returns.',
    },
    'RISKY': {
        'label': 'Under Pressure',
        'icon': '⚠️',
        'color': '#ef4444',
        'description': 'Elevated NPA levels, lower profitability, or declining key metrics. Requires monitoring.',
    },
}


class BankClusterer:
    """Cluster banks into archetypes using KMeans on financial features."""

    def __init__(self, n_clusters: int = 3):
        self.n_clusters = n_clusters
        self.model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.feature_names: List[str] = []
        self.cluster_mapping: Dict[int, str] = {}

    def fit_predict(
        self,
        X: np.ndarray,
        bank_names: List[str],
        feature_names: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        """
        Cluster banks and return labeled results.

        Args:
            X: Feature matrix (n_banks x n_features).
            bank_names: Bank names in same order as X rows.
            feature_names: Feature column names.

        Returns:
            Dict of bank_name -> cluster info.
        """
        if X.shape[0] < self.n_clusters:
            logger.warning(f"Not enough banks ({X.shape[0]}) for {self.n_clusters} clusters")
            return {}

        self.feature_names = feature_names
        X_scaled = self.scaler.fit_transform(X)
        labels = self.model.fit_predict(X_scaled)
        self.is_fitted = True

        # Map cluster IDs to meaningful profiles based on centroid analysis
        self._map_clusters(X, feature_names)

        # Build results
        results = {}
        for i, bank in enumerate(bank_names):
            cluster_id = labels[i]
            profile_key = self.cluster_mapping.get(cluster_id, 'STABLE')
            profile = CLUSTER_PROFILES[profile_key]

            # Distance to centroid (lower = more representative)
            centroid = self.model.cluster_centers_[cluster_id]
            distance = np.linalg.norm(X_scaled[i] - centroid)

            results[bank] = {
                'cluster_id': int(cluster_id),
                'profile': profile_key,
                'label': profile['label'],
                'icon': profile['icon'],
                'color': profile['color'],
                'description': profile['description'],
                'confidence': round(max(0, 1 - distance / 3), 2),
                'features': dict(zip(feature_names, X[i].round(2).tolist())),
            }

        logger.info(f"Clustered {len(bank_names)} banks into {self.n_clusters} groups")
        return results

    def _map_clusters(self, X: np.ndarray, feature_names: List[str]):
        """
        Map numeric cluster IDs to meaningful profile labels.
        Uses centroid analysis: cluster with highest GNPA = RISKY,
        highest ROA = HIGH_GROWTH, remaining = STABLE.
        """
        centroids = self.scaler.inverse_transform(self.model.cluster_centers_)

        gnpa_idx = feature_names.index('GNPA') if 'GNPA' in feature_names else None
        roa_idx = feature_names.index('ROA') if 'ROA' in feature_names else None

        # Score each cluster: high GNPA = risky, high ROA = growth
        cluster_scores = {}
        for c in range(self.n_clusters):
            score = 0
            if gnpa_idx is not None:
                score += centroids[c][gnpa_idx] * 2  # Penalize high GNPA
            if roa_idx is not None:
                score -= centroids[c][roa_idx] * 3  # Reward high ROA
            cluster_scores[c] = score

        # Sort: lowest score (best) = HIGH_GROWTH, highest = RISKY
        sorted_clusters = sorted(cluster_scores.items(), key=lambda x: x[1])

        profile_order = ['HIGH_GROWTH', 'STABLE', 'RISKY']
        self.cluster_mapping = {}
        for i, (cluster_id, _) in enumerate(sorted_clusters):
            if i < len(profile_order):
                self.cluster_mapping[cluster_id] = profile_order[i]

    def get_cluster_summary(self, results: Dict[str, Dict[str, Any]]) -> Dict[str, List[str]]:
        """Group banks by cluster label."""
        summary = {}
        for bank, info in results.items():
            label = info['label']
            if label not in summary:
                summary[label] = []
            summary[label].append(bank)
        return summary


# ---------- CLI Test ----------
if __name__ == "__main__":
    from feature_store import FeatureStore

    fs = FeatureStore()
    X, banks, features = fs.to_ml_matrix()

    clusterer = BankClusterer()
    results = clusterer.fit_predict(X, banks, features)

    print("Bank Clusters:")
    for bank, info in results.items():
        print(f"  {info['icon']} {bank:12s} → {info['label']} (confidence: {info['confidence']:.0%})")

    summary = clusterer.get_cluster_summary(results)
    print(f"\nCluster Summary: {summary}")
