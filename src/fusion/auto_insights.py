"""
Auto Insight Engine for FINALYTICS.

Zero-input intelligence: automatically detects anomalies,
trends, and generates alerts from the feature store data.
No user query needed — the system proactively surfaces insights.
"""

from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class AutoInsightEngine:
    """
    Automatically generate insights from financial data.
    Runs on feature store data without any user input.
    """

    # Threshold configs for anomaly detection
    ANOMALY_THRESHOLDS = {
        'GNPA': {'danger': 5.0, 'warning': 3.0, 'direction': 'high_bad'},
        'NNPA': {'danger': 2.0, 'warning': 1.0, 'direction': 'high_bad'},
        'ROA':  {'danger': 0.3, 'warning': 0.6, 'direction': 'low_bad'},
        'ROE':  {'danger': 5.0, 'warning': 10.0, 'direction': 'low_bad'},
        'CRAR': {'danger': 10.0, 'warning': 12.0, 'direction': 'low_bad'},
        'NIM':  {'danger': 2.0, 'warning': 2.5, 'direction': 'low_bad'},
        'Cost_to_Income': {'danger': 65.0, 'warning': 55.0, 'direction': 'high_bad'},
    }

    # Significant YoY change thresholds (percentage points)
    TREND_THRESHOLDS = {
        'GNPA': 1.0,    # 1pp increase is significant
        'NNPA': 0.5,
        'ROA': 0.3,
        'ROE': 3.0,
        'NIM': 0.3,
        'CRAR': 1.0,
        'CASA': 3.0,
        'Cost_to_Income': 3.0,
    }

    def generate_all_insights(
        self,
        bank_data: Dict[str, Dict[str, Dict[str, float]]]
    ) -> Dict[str, Any]:
        """
        Generate all insights from complete feature store data.

        Args:
            bank_data: Full feature store dict {bank -> {year -> {metric: value}}}.

        Returns:
            Dict with anomalies, trends, top_insights, and bank-level alerts.
        """
        anomalies = []
        trends = []
        bank_alerts = {}

        for bank, years in bank_data.items():
            bank_alerts[bank] = []
            sorted_years = sorted(years.keys())

            # Get latest data
            latest_year = sorted_years[-1] if sorted_years else None
            if not latest_year:
                continue
            latest = years[latest_year]

            # 1. Anomaly detection on latest metrics
            bank_anomalies = self._detect_anomalies(bank, latest)
            anomalies.extend(bank_anomalies)
            bank_alerts[bank].extend(bank_anomalies)

            # 2. Trend detection across years
            if len(sorted_years) >= 2:
                bank_trends = self._detect_trends(bank, years, sorted_years)
                trends.extend(bank_trends)
                bank_alerts[bank].extend(bank_trends)

        # 3. Cross-bank comparisons (who's best/worst)
        cross_insights = self._cross_bank_analysis(bank_data)

        # 4. Rank and prioritize
        all_insights = anomalies + trends + cross_insights
        all_insights.sort(key=lambda x: {'CRITICAL': 0, 'WARNING': 1, 'INFO': 2, 'POSITIVE': 3}.get(x.get('severity', 'INFO'), 2))

        return {
            'anomalies': anomalies,
            'trends': trends,
            'cross_insights': cross_insights,
            'top_insights': all_insights[:10],
            'bank_alerts': bank_alerts,
            'total_count': len(all_insights),
        }

    def _detect_anomalies(
        self, bank: str, metrics: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        """Detect metric values outside acceptable ranges."""
        alerts = []

        for metric, thresholds in self.ANOMALY_THRESHOLDS.items():
            value = metrics.get(metric)
            if value is None:
                continue

            danger = thresholds['danger']
            warning = thresholds['warning']
            direction = thresholds['direction']

            if direction == 'high_bad':
                if value >= danger:
                    alerts.append({
                        'bank': bank,
                        'type': 'ANOMALY',
                        'severity': 'CRITICAL',
                        'metric': metric,
                        'value': value,
                        'threshold': danger,
                        'icon': '🔴',
                        'message': f"{bank}: {metric} at {value}% — critically high (threshold: {danger}%)",
                    })
                elif value >= warning:
                    alerts.append({
                        'bank': bank,
                        'type': 'ANOMALY',
                        'severity': 'WARNING',
                        'metric': metric,
                        'value': value,
                        'threshold': warning,
                        'icon': '🟡',
                        'message': f"{bank}: {metric} at {value}% — above warning level ({warning}%)",
                    })
            else:  # low_bad
                if value <= danger:
                    alerts.append({
                        'bank': bank,
                        'type': 'ANOMALY',
                        'severity': 'CRITICAL',
                        'metric': metric,
                        'value': value,
                        'threshold': danger,
                        'icon': '🔴',
                        'message': f"{bank}: {metric} at {value}% — critically low (threshold: {danger}%)",
                    })
                elif value <= warning:
                    alerts.append({
                        'bank': bank,
                        'type': 'ANOMALY',
                        'severity': 'WARNING',
                        'metric': metric,
                        'value': value,
                        'threshold': warning,
                        'icon': '🟡',
                        'message': f"{bank}: {metric} at {value}% — below comfort level ({warning}%)",
                    })

        return alerts

    def _detect_trends(
        self, bank: str,
        years_data: Dict[str, Dict[str, float]],
        sorted_years: List[str]
    ) -> List[Dict[str, Any]]:
        """Detect significant YoY trends over multiple years."""
        alerts = []

        for metric, threshold in self.TREND_THRESHOLDS.items():
            values = []
            for yr in sorted_years:
                v = years_data.get(yr, {}).get(metric)
                if v is not None:
                    values.append((yr, v))

            if len(values) < 2:
                continue

            # Check latest YoY change
            prev_year, prev_val = values[-2]
            curr_year, curr_val = values[-1]
            change = curr_val - prev_val

            if abs(change) >= threshold:
                # Determine if this is good or bad
                is_bad = False
                if metric in ('GNPA', 'NNPA', 'Cost_to_Income') and change > 0:
                    is_bad = True
                elif metric in ('ROA', 'ROE', 'NIM', 'CRAR', 'CASA') and change < 0:
                    is_bad = True

                # Check multi-year trend
                direction = 'rising' if change > 0 else 'declining'
                multi_year = self._check_multi_year_trend(values)

                severity = 'WARNING' if is_bad else 'POSITIVE'
                icon = '📉' if is_bad else '📈'

                msg = f"{bank}: {metric} {direction} ({prev_val} → {curr_val}, {change:+.2f}pp)"
                if multi_year:
                    msg += f" — {multi_year}-year consistent trend"
                    if is_bad:
                        severity = 'CRITICAL'
                        icon = '🔴'

                alerts.append({
                    'bank': bank,
                    'type': 'TREND',
                    'severity': severity,
                    'metric': metric,
                    'value': curr_val,
                    'change': round(change, 2),
                    'years': f"{prev_year}-{curr_year}",
                    'multi_year': multi_year,
                    'icon': icon,
                    'message': msg,
                })

        return alerts

    def _check_multi_year_trend(self, values: List[tuple]) -> int:
        """Check how many consecutive years the trend has been in the same direction."""
        if len(values) < 3:
            return 0

        count = 0
        for i in range(len(values) - 1, 0, -1):
            curr_change = values[i][1] - values[i-1][1]
            prev_change = values[i-1][1] - values[max(0, i-2)][1] if i >= 2 else curr_change
            if (curr_change > 0 and prev_change > 0) or (curr_change < 0 and prev_change < 0):
                count += 1
            else:
                break

        return count + 1 if count > 0 else 0

    def _cross_bank_analysis(
        self, bank_data: Dict[str, Dict[str, Dict[str, float]]]
    ) -> List[Dict[str, Any]]:
        """Generate cross-bank comparative insights."""
        insights = []

        # Get latest metrics for all banks
        latest = {}
        for bank, years in bank_data.items():
            sorted_years = sorted(years.keys())
            if sorted_years:
                latest[bank] = years[sorted_years[-1]]

        if len(latest) < 2:
            return insights

        # Best and worst for key metrics
        for metric, label_good, label_bad in [
            ('ROA', 'Most Profitable (ROA)', 'Least Profitable (ROA)'),
            ('GNPA', 'Best Asset Quality (GNPA)', 'Worst Asset Quality (GNPA)'),
            ('CRAR', 'Best Capitalized (CRAR)', 'Least Capitalized (CRAR)'),
            ('NIM', 'Highest NIM', 'Lowest NIM'),
        ]:
            values = [(b, m.get(metric)) for b, m in latest.items() if m.get(metric) is not None]
            if not values:
                continue

            if metric == 'GNPA':
                best = min(values, key=lambda x: x[1])
                worst = max(values, key=lambda x: x[1])
            else:
                best = max(values, key=lambda x: x[1])
                worst = min(values, key=lambda x: x[1])

            insights.append({
                'bank': best[0],
                'type': 'RANKING',
                'severity': 'POSITIVE',
                'metric': metric,
                'value': best[1],
                'icon': '🏆',
                'message': f"{label_good}: {best[0]} at {best[1]}%",
            })
            insights.append({
                'bank': worst[0],
                'type': 'RANKING',
                'severity': 'INFO',
                'metric': metric,
                'value': worst[1],
                'icon': '📊',
                'message': f"{label_bad}: {worst[0]} at {worst[1]}%",
            })

        return insights


# ---------- CLI Test ----------
if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from src.ml.feature_store import FeatureStore

    fs = FeatureStore()
    engine = AutoInsightEngine()
    results = engine.generate_all_insights(fs.data)

    print(f"Total insights: {results['total_count']}")
    print(f"Anomalies: {len(results['anomalies'])}")
    print(f"Trends: {len(results['trends'])}")
    print(f"\nTop Insights:")
    for insight in results['top_insights']:
        print(f"  {insight['icon']} [{insight['severity']:8s}] {insight['message']}")
