"""
XGBoost Risk Prediction Model for FINALYTICS.

Trains a gradient-boosted model on bank financial features
to predict risk levels. Outputs risk probability, score,
and feature importance for explainability.
"""

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

# Risk thresholds for labeling training data
# Based on composite scoring: high GNPA + low ROA + low CRAR = high risk
RISK_WEIGHTS = {
    'GNPA': 0.30,      # Higher = riskier
    'NNPA': 0.15,      # Higher = riskier
    'ROA': -0.20,      # Higher = safer (negative weight)
    'ROE': -0.10,      # Higher = safer
    'NIM': -0.05,      # Higher = safer
    'CRAR': -0.10,     # Higher = safer
    'CASA': -0.05,     # Higher = safer
    'Cost_to_Income': 0.05,  # Higher = riskier
}


class RiskPredictor:
    """
    XGBoost-based risk prediction for Indian banks.
    Uses financial metrics to classify banks as LOW/MEDIUM/HIGH risk.
    """

    def __init__(self):
        self.model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=3,
            learning_rate=0.1,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names: List[str] = []
        self.label_map = {0: 'LOW', 1: 'MEDIUM', 2: 'HIGH'}

    def _generate_labels(self, X: np.ndarray, feature_names: List[str]) -> np.ndarray:
        """
        Generate risk labels from financial metrics using weighted scoring.
        This creates training labels automatically from the data.
        """
        scores = np.zeros(X.shape[0])

        for i, feat in enumerate(feature_names):
            weight = RISK_WEIGHTS.get(feat, 0)
            col = X[:, i]
            # Normalize column to 0-1 range
            col_min, col_max = col.min(), col.max()
            if col_max > col_min:
                normalized = (col - col_min) / (col_max - col_min)
            else:
                normalized = np.zeros_like(col)
            scores += weight * normalized

        # Convert scores to 3 classes (percentile-based)
        p33 = np.percentile(scores, 33)
        p66 = np.percentile(scores, 66)

        labels = np.zeros(len(scores), dtype=int)
        labels[scores > p66] = 2  # HIGH risk
        labels[(scores > p33) & (scores <= p66)] = 1  # MEDIUM risk
        # Rest stays 0 (LOW risk)

        return labels

    def train(self, X: np.ndarray, feature_names: List[str], labels: Optional[np.ndarray] = None):
        """
        Train the risk prediction model.

        Args:
            X: Feature matrix (n_banks x n_features).
            feature_names: List of feature column names.
            labels: Optional explicit labels (0/1/2). Auto-generated if None.
        """
        if X.shape[0] < 3:
            logger.warning("Not enough data to train (need >= 3 samples)")
            return

        self.feature_names = feature_names

        if labels is None:
            labels = self._generate_labels(X, feature_names)

        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, labels)
        self.is_trained = True

        accuracy = self.model.score(X_scaled, labels)
        logger.info(f"Risk model trained: {X.shape[0]} samples, accuracy={accuracy:.2%}")

    def predict(self, features: Dict[str, float]) -> Dict[str, Any]:
        """
        Predict risk for a single bank.

        Args:
            features: Dict of metric name -> value.

        Returns:
            Dict with risk_label, probability, score, feature_importance.
        """
        if not self.is_trained:
            # Fallback: rule-based prediction
            return self._rule_based_predict(features)

        # Build feature vector in correct order
        X = np.array([[features.get(f, 0) for f in self.feature_names]])
        X_scaled = self.scaler.transform(X)

        pred = self.model.predict(X_scaled)[0]
        proba = self.model.predict_proba(X_scaled)[0]

        # Feature importance
        importances = dict(zip(
            self.feature_names,
            self.model.feature_importances_.round(3)
        ))
        # Sort by importance
        importances = dict(sorted(importances.items(), key=lambda x: -x[1]))

        return {
            'risk_label': self.label_map[pred],
            'risk_score': int(pred),
            'probability': {
                'LOW': round(float(proba[0]), 3),
                'MEDIUM': round(float(proba[1]), 3),
                'HIGH': round(float(proba[2]), 3),
            },
            'confidence': round(float(max(proba)), 3),
            'feature_importance': importances,
        }

    def predict_batch(
        self, X: np.ndarray, bank_names: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        """Predict risk for multiple banks."""
        results = {}
        for i, bank in enumerate(bank_names):
            features = dict(zip(self.feature_names, X[i]))
            results[bank] = self.predict(features)
        return results

    def _rule_based_predict(self, features: Dict[str, float]) -> Dict[str, Any]:
        """Fallback rule-based prediction when model isn't trained."""
        score = 50

        gnpa = features.get('GNPA', 3)
        if gnpa > 5: score += 25
        elif gnpa > 3: score += 10
        elif gnpa < 1.5: score -= 15

        roa = features.get('ROA', 1)
        if roa > 1.5: score -= 15
        elif roa < 0.5: score += 15

        crar = features.get('CRAR', 15)
        if crar < 12: score += 20
        elif crar > 18: score -= 10

        score = max(0, min(100, score))

        if score < 33:
            label = 'LOW'
        elif score < 66:
            label = 'MEDIUM'
        else:
            label = 'HIGH'

        return {
            'risk_label': label,
            'risk_score': score,
            'probability': {'LOW': 0.33, 'MEDIUM': 0.34, 'HIGH': 0.33},
            'confidence': 0.6,
            'feature_importance': {'GNPA': 0.3, 'ROA': 0.25, 'CRAR': 0.2},
        }


# ---------- CLI Test ----------
if __name__ == "__main__":
    from feature_store import FeatureStore

    fs = FeatureStore()
    X, banks, features = fs.to_ml_matrix()

    model = RiskPredictor()
    model.train(X, features)

    results = model.predict_batch(X, banks)
    print("\nRisk Predictions:")
    for bank, pred in results.items():
        print(f"  {bank:12s}: {pred['risk_label']:6s} (confidence: {pred['confidence']:.0%})")
    print(f"\nFeature Importance: {results[banks[0]]['feature_importance']}")
