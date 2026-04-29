"""
Scenario Engine for FINALYTICS (Aladdin-style).

What-if simulation for macroeconomic scenarios:
- Interest rate changes
- Market crash
- Inflation spike
- Credit tightening

Computes per-bank impact on key metrics based on
sensitivity coefficients derived from banking sector research.
"""

import numpy as np
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


# Bank-type sensitivity profiles
# Public banks are more rate-sensitive, private banks more market-sensitive
BANK_SENSITIVITY = {
    'SBI':      {'type': 'public_large', 'rate_sens': 0.8, 'market_sens': 0.6, 'credit_sens': 0.7},
    'HDFC':     {'type': 'private_large', 'rate_sens': 0.5, 'market_sens': 0.7, 'credit_sens': 0.4},
    'ICICI':    {'type': 'private_large', 'rate_sens': 0.5, 'market_sens': 0.8, 'credit_sens': 0.5},
    'Axis':     {'type': 'private_large', 'rate_sens': 0.6, 'market_sens': 0.7, 'credit_sens': 0.5},
    'Kotak':    {'type': 'private_mid', 'rate_sens': 0.4, 'market_sens': 0.6, 'credit_sens': 0.3},
    'BoB':      {'type': 'public_large', 'rate_sens': 0.9, 'market_sens': 0.5, 'credit_sens': 0.8},
    'PNB':      {'type': 'public_large', 'rate_sens': 0.9, 'market_sens': 0.5, 'credit_sens': 0.9},
    'Canara':   {'type': 'public_large', 'rate_sens': 0.85, 'market_sens': 0.5, 'credit_sens': 0.8},
    'IndusInd': {'type': 'private_mid', 'rate_sens': 0.6, 'market_sens': 0.8, 'credit_sens': 0.6},
    'YES_Bank': {'type': 'private_weak', 'rate_sens': 0.7, 'market_sens': 0.9, 'credit_sens': 0.9},
}

# Scenario definitions with impact coefficients
SCENARIOS = {
    'rate_hike': {
        'name': 'Interest Rate Hike',
        'description': 'RBI increases repo rate',
        'icon': '📈',
        'impacts': {
            'NIM': {'direction': 'up', 'magnitude': 0.15},      # NIM improves
            'GNPA': {'direction': 'up', 'magnitude': 0.08},     # Stress on borrowers
            'ROA': {'direction': 'mixed', 'magnitude': 0.05},   # Short-term pressure
            'CASA': {'direction': 'down', 'magnitude': 0.03},   # Deposits shift to FD
        }
    },
    'rate_cut': {
        'name': 'Interest Rate Cut',
        'description': 'RBI decreases repo rate',
        'icon': '📉',
        'impacts': {
            'NIM': {'direction': 'down', 'magnitude': 0.12},
            'GNPA': {'direction': 'down', 'magnitude': 0.05},
            'ROA': {'direction': 'up', 'magnitude': 0.04},
            'CASA': {'direction': 'up', 'magnitude': 0.02},
        }
    },
    'market_crash': {
        'name': 'Market Crash (-20%)',
        'description': 'Broad market decline of 20%',
        'icon': '💥',
        'impacts': {
            'ROA': {'direction': 'down', 'magnitude': 0.15},
            'ROE': {'direction': 'down', 'magnitude': 0.20},
            'GNPA': {'direction': 'up', 'magnitude': 0.15},
            'CRAR': {'direction': 'down', 'magnitude': 0.05},
        }
    },
    'inflation_spike': {
        'name': 'Inflation Spike (+3%)',
        'description': 'CPI inflation rises above 7%',
        'icon': '🔥',
        'impacts': {
            'NIM': {'direction': 'up', 'magnitude': 0.08},
            'GNPA': {'direction': 'up', 'magnitude': 0.10},
            'Cost_to_Income': {'direction': 'up', 'magnitude': 0.06},
            'ROA': {'direction': 'down', 'magnitude': 0.06},
        }
    },
    'credit_tightening': {
        'name': 'Credit Tightening',
        'description': 'RBI tightens lending norms',
        'icon': '🔒',
        'impacts': {
            'GNPA': {'direction': 'down', 'magnitude': 0.08},
            'NIM': {'direction': 'down', 'magnitude': 0.05},
            'ROE': {'direction': 'down', 'magnitude': 0.10},
        }
    },
}


class ScenarioEngine:
    """Simulate macroeconomic scenarios and compute per-bank impact."""

    def __init__(self):
        self.scenarios = SCENARIOS
        self.sensitivities = BANK_SENSITIVITY

    def get_available_scenarios(self) -> List[Dict[str, str]]:
        """Return list of available scenarios."""
        return [
            {'id': k, 'name': v['name'], 'description': v['description'], 'icon': v['icon']}
            for k, v in self.scenarios.items()
        ]

    def simulate(
        self,
        scenario_id: str,
        bank_metrics: Dict[str, Dict[str, float]],
        intensity: float = 1.0
    ) -> Dict[str, Dict[str, Any]]:
        """
        Run a scenario simulation on given bank metrics.

        Args:
            scenario_id: One of the SCENARIOS keys.
            bank_metrics: Dict of bank_name -> {metric: value}.
            intensity: Multiplier for scenario intensity (0.5 = mild, 2.0 = severe).

        Returns:
            Dict of bank_name -> impact analysis.
        """
        scenario = self.scenarios.get(scenario_id)
        if not scenario:
            logger.error(f"Unknown scenario: {scenario_id}")
            return {}

        results = {}
        for bank, metrics in bank_metrics.items():
            sensitivity = self.sensitivities.get(bank, {
                'type': 'unknown', 'rate_sens': 0.5, 'market_sens': 0.5, 'credit_sens': 0.5
            })

            # Determine which sensitivity to use
            if 'rate' in scenario_id:
                bank_sens = sensitivity['rate_sens']
            elif 'market' in scenario_id or 'crash' in scenario_id:
                bank_sens = sensitivity['market_sens']
            else:
                bank_sens = sensitivity['credit_sens']

            # Calculate impacts per metric
            metric_impacts = {}
            overall_risk_change = 0

            for metric, impact in scenario['impacts'].items():
                current_val = metrics.get(metric, 0)
                if current_val == 0:
                    continue

                magnitude = impact['magnitude'] * bank_sens * intensity
                direction = impact['direction']

                if direction == 'up':
                    new_val = current_val * (1 + magnitude)
                    change_pct = magnitude * 100
                elif direction == 'down':
                    new_val = current_val * (1 - magnitude)
                    change_pct = -magnitude * 100
                else:  # mixed
                    new_val = current_val * (1 + magnitude * 0.3)
                    change_pct = magnitude * 0.3 * 100

                # Risk-increasing metrics
                if metric in ('GNPA', 'NNPA', 'Cost_to_Income') and change_pct > 0:
                    overall_risk_change += abs(change_pct) * 0.3
                elif metric in ('ROA', 'ROE', 'CRAR', 'NIM') and change_pct < 0:
                    overall_risk_change += abs(change_pct) * 0.2

                metric_impacts[metric] = {
                    'current': round(current_val, 2),
                    'projected': round(new_val, 2),
                    'change_pct': round(change_pct, 1),
                    'direction': '↑' if change_pct > 0 else '↓',
                }

            # Risk assessment
            if overall_risk_change > 5:
                risk_impact = 'HIGH'
                risk_color = '#ef4444'
            elif overall_risk_change > 2:
                risk_impact = 'MEDIUM'
                risk_color = '#f59e0b'
            else:
                risk_impact = 'LOW'
                risk_color = '#22c55e'

            results[bank] = {
                'bank': bank,
                'bank_type': sensitivity.get('type', 'unknown'),
                'sensitivity': round(bank_sens, 2),
                'metric_impacts': metric_impacts,
                'overall_risk_change': round(overall_risk_change, 1),
                'risk_impact': risk_impact,
                'risk_color': risk_color,
                'narrative': self._generate_narrative(bank, scenario, metric_impacts, risk_impact),
            }

        # Sort by risk impact (highest first)
        results = dict(sorted(results.items(), key=lambda x: -x[1]['overall_risk_change']))
        return results

    def _generate_narrative(
        self,
        bank: str,
        scenario: Dict,
        impacts: Dict[str, Dict],
        risk_level: str
    ) -> str:
        """Generate human-readable impact summary."""
        parts = [f"Under {scenario['name']}:"]

        for metric, impact in impacts.items():
            direction = 'increases' if impact['direction'] == '↑' else 'decreases'
            parts.append(
                f"{metric} {direction} by {abs(impact['change_pct']):.1f}% "
                f"({impact['current']} → {impact['projected']})"
            )

        parts.append(f"Overall risk impact: {risk_level}")
        return " | ".join(parts)


# ---------- CLI Test ----------
if __name__ == "__main__":
    from feature_store import FeatureStore

    fs = FeatureStore()
    engine = ScenarioEngine()

    # Get latest metrics for all banks
    bank_metrics = {}
    for bank in fs.get_all_banks():
        bank_metrics[bank] = fs.get_latest(bank)

    # Simulate rate hike
    print("=== SCENARIO: Interest Rate Hike ===\n")
    results = engine.simulate('rate_hike', bank_metrics, intensity=1.0)
    for bank, result in results.items():
        print(f"  {bank:12s}: Risk={result['risk_impact']:6s} | {result['narrative'][:80]}...")

    print("\n=== SCENARIO: Market Crash ===\n")
    results = engine.simulate('market_crash', bank_metrics, intensity=1.5)
    for bank, result in results.items():
        print(f"  {bank:12s}: Risk={result['risk_impact']:6s} | Risk change: +{result['overall_risk_change']:.1f}%")
