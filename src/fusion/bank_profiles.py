"""
Bank Personality Profiles for FINALYTICS.

Classifies each bank into an archetype based on
financial metrics, risk score, and growth trajectory.
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


# Bank personality definitions
PERSONALITIES = {
    'STABLE_GIANT': {
        'name': 'Stable Giant',
        'icon': '🏛️',
        'color': '#3b82f6',
        'tagline': 'Large, resilient, and consistently profitable',
        'description': 'A well-established bank with a massive balance sheet, moderate growth, and strong systemic importance. Built for stability, not speed.',
    },
    'HIGH_GROWTH': {
        'name': 'High Growth Performer',
        'icon': '🚀',
        'color': '#22c55e',
        'tagline': 'Aggressive growth with strong execution',
        'description': 'Rapid improvement across profitability and asset quality. Outpacing peers on ROA, ROE, and NIM. Strong operational efficiency.',
    },
    'EFFICIENCY_KING': {
        'name': 'Efficiency King',
        'icon': '⚡',
        'color': '#a855f7',
        'tagline': 'Best-in-class operating efficiency',
        'description': 'Low cost-to-income ratio, high NIM, and superior capital allocation. Extracts maximum value from every rupee of assets.',
    },
    'TURNAROUND_STORY': {
        'name': 'Turnaround Story',
        'icon': '🔄',
        'color': '#f59e0b',
        'tagline': 'Recovering from past challenges',
        'description': 'Previously struggled with high NPAs or losses but showing significant improvement. Declining GNPA trend with rising profitability. Watch for sustained recovery.',
    },
    'UNDER_PRESSURE': {
        'name': 'Under Pressure',
        'icon': '⚠️',
        'color': '#ef4444',
        'tagline': 'Elevated risk, needs monitoring',
        'description': 'High NPA burden, weak profitability, or declining key ratios. May face regulatory scrutiny or capital adequacy concerns.',
    },
    'STEADY_PERFORMER': {
        'name': 'Steady Performer',
        'icon': '📊',
        'color': '#06b6d4',
        'tagline': 'Reliable middle-of-the-pack',
        'description': 'Consistent and predictable. No major red flags, no breakthrough performance. A safe, conservative institution.',
    },
}


class BankProfiler:
    """Classify banks into personality archetypes."""

    def classify(
        self,
        bank_name: str,
        current_metrics: Dict[str, float],
        historical_data: Optional[Dict[str, Dict[str, float]]] = None,
        risk_score: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Determine a bank's personality profile.

        Args:
            bank_name: Bank name.
            current_metrics: Latest year's metrics.
            historical_data: Optional multi-year data {year: {metric: value}}.
            risk_score: Optional pre-computed risk score (0-100).

        Returns:
            Personality profile dict.
        """
        scores = {p: 0 for p in PERSONALITIES}

        roa = current_metrics.get('ROA', 0)
        roe = current_metrics.get('ROE', 0)
        gnpa = current_metrics.get('GNPA', 3)
        crar = current_metrics.get('CRAR', 15)
        nim = current_metrics.get('NIM', 3)
        cost_income = current_metrics.get('Cost_to_Income', 50)
        casa = current_metrics.get('CASA', 40)

        # ── STABLE_GIANT ──
        if crar > 14 and gnpa < 4 and roa > 0.5:
            scores['STABLE_GIANT'] += 3
        if bank_name in ('SBI', 'BoB', 'PNB', 'Canara'):  # Public sector large banks
            scores['STABLE_GIANT'] += 2

        # ── HIGH_GROWTH ──
        if roa > 1.5:
            scores['HIGH_GROWTH'] += 3
        if roe > 15:
            scores['HIGH_GROWTH'] += 2
        if nim > 4:
            scores['HIGH_GROWTH'] += 2

        # Check growth trajectory
        if historical_data and len(historical_data) >= 2:
            sorted_years = sorted(historical_data.keys())
            old = historical_data[sorted_years[0]]
            new = historical_data[sorted_years[-1]]

            roa_change = (new.get('ROA', 0) - old.get('ROA', 0))
            gnpa_change = (new.get('GNPA', 0) - old.get('GNPA', 0))

            if roa_change > 0.5:
                scores['HIGH_GROWTH'] += 3
            if gnpa_change < -1.0:
                scores['HIGH_GROWTH'] += 2
                scores['TURNAROUND_STORY'] += 2

            # Turnaround detection
            if old.get('GNPA', 0) > 5 and gnpa < 3:
                scores['TURNAROUND_STORY'] += 5
            elif old.get('GNPA', 0) > 3 and gnpa_change < -0.5:
                scores['TURNAROUND_STORY'] += 3

        # ── EFFICIENCY_KING ──
        if cost_income < 42:
            scores['EFFICIENCY_KING'] += 3
        if nim > 4.5:
            scores['EFFICIENCY_KING'] += 2
        if casa > 45:
            scores['EFFICIENCY_KING'] += 1

        # ── UNDER_PRESSURE ──
        if gnpa > 5:
            scores['UNDER_PRESSURE'] += 4
        if roa < 0.4:
            scores['UNDER_PRESSURE'] += 3
        if crar < 12:
            scores['UNDER_PRESSURE'] += 3
        if risk_score and risk_score > 60:
            scores['UNDER_PRESSURE'] += 2

        # ── STEADY_PERFORMER ──
        if 0.5 <= roa <= 1.5 and 2 <= gnpa <= 4 and 13 <= crar <= 18:
            scores['STEADY_PERFORMER'] += 3

        # Pick the highest scoring personality
        best = max(scores, key=scores.get)

        profile = PERSONALITIES[best].copy()
        profile['personality_id'] = best
        profile['bank'] = bank_name
        profile['confidence'] = min(scores[best] / 10, 1.0)
        profile['scores'] = scores
        profile['key_metrics'] = {
            'ROA': f"{roa}%",
            'GNPA': f"{gnpa}%",
            'CRAR': f"{crar}%",
            'NIM': f"{nim}%",
        }

        return profile

    def classify_all(
        self,
        bank_data: Dict[str, Dict[str, Dict[str, float]]],
        risk_scores: Optional[Dict[str, int]] = None
    ) -> Dict[str, Dict[str, Any]]:
        """Classify all banks in the feature store."""
        results = {}
        for bank, years in bank_data.items():
            sorted_years = sorted(years.keys())
            if not sorted_years:
                continue

            latest = years[sorted_years[-1]]
            risk = risk_scores.get(bank) if risk_scores else None

            results[bank] = self.classify(
                bank_name=bank,
                current_metrics=latest,
                historical_data=years,
                risk_score=risk
            )

        return results


# ---------- CLI Test ----------
if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from src.ml.feature_store import FeatureStore

    fs = FeatureStore()
    profiler = BankProfiler()
    results = profiler.classify_all(fs.data)

    print("Bank Personalities:")
    for bank, profile in results.items():
        print(f"  {profile['icon']} {bank:12s} → {profile['name']} ({profile['confidence']:.0%})")
        print(f"    {profile['tagline']}")
