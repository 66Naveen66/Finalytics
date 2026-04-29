"""
Fusion Intelligence Engine for FINALYTICS.

The CORE INNOVATION: Combines financial metrics, market indicators,
and news signals into unified, explainable insights.

Capabilities:
- Detect inconsistencies between financials and market narrative
- Generate risk alerts (GNPA spike, ROE decline, price divergence)
- Produce structured insights: trend + reason + impact
- "Financial Lie Detector" — narrative vs metric mismatch detection
"""

import openai
from dotenv import load_dotenv
import os
from typing import Dict, List, Any, Optional
import logging

load_dotenv()
logger = logging.getLogger(__name__)


class FusionEngine:
    """
    Fuse financial data, market signals, and news into
    unified intelligence with AI-powered explanations.
    """

    def __init__(self, model: str = "gpt-4"):
        api_key = os.getenv('OPENAI_API_KEY')
        self.client = openai.OpenAI(api_key=api_key) if api_key else None
        self.model = model

    def generate_bank_profile(
        self,
        bank_name: str,
        financial_metrics: Dict[str, Any],
        market_signals: Dict[str, Any],
        news_articles: List[Dict[str, Any]],
        rag_context: str = ""
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive bank intelligence profile.

        Args:
            bank_name: Bank name.
            financial_metrics: Extracted metrics (ROA, GNPA, etc.).
            market_signals: Technical indicator signals.
            news_articles: Recent news with sentiment.
            rag_context: Optional RAG-retrieved context.

        Returns:
            Structured intelligence profile.
        """
        # Build alerts
        alerts = self._detect_alerts(bank_name, financial_metrics, market_signals, news_articles)

        # Build the profile without LLM first (works without API key)
        profile = {
            'bank': bank_name,
            'financial_summary': self._summarize_financials(financial_metrics),
            'market_summary': self._summarize_market(market_signals),
            'news_summary': self._summarize_news(news_articles),
            'alerts': alerts,
            'risk_score': self._calculate_risk_score(financial_metrics, market_signals, news_articles),
        }

        # If LLM available, add AI-generated narrative
        if self.client:
            profile['ai_insight'] = self._generate_ai_narrative(
                bank_name, financial_metrics, market_signals, news_articles, rag_context
            )
        else:
            profile['ai_insight'] = self._generate_rule_based_insight(
                bank_name, profile
            )

        return profile

    def _detect_alerts(
        self,
        bank_name: str,
        metrics: Dict[str, Any],
        signals: Dict[str, Any],
        news: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Detect risk and opportunity alerts."""
        alerts = []

        # Financial metric alerts
        gnpa = metrics.get('GNPA')
        if gnpa and gnpa > 5.0:
            alerts.append({
                'type': 'RISK',
                'severity': 'HIGH',
                'message': f"GNPA at {gnpa}% — significantly above industry average",
                'icon': '🔴'
            })
        elif gnpa and gnpa > 3.0:
            alerts.append({
                'type': 'RISK',
                'severity': 'MEDIUM',
                'message': f"GNPA at {gnpa}% — above comfort zone",
                'icon': '🟡'
            })

        roa = metrics.get('ROA')
        if roa and roa < 0.5:
            alerts.append({
                'type': 'RISK',
                'severity': 'MEDIUM',
                'message': f"ROA at {roa}% — low profitability on assets",
                'icon': '🟡'
            })
        elif roa and roa > 1.5:
            alerts.append({
                'type': 'OPPORTUNITY',
                'severity': 'LOW',
                'message': f"ROA at {roa}% — strong asset profitability",
                'icon': '🟢'
            })

        crar = metrics.get('CRAR')
        if crar and crar < 12.0:
            alerts.append({
                'type': 'RISK',
                'severity': 'HIGH',
                'message': f"CRAR at {crar}% — close to regulatory minimum (9%)",
                'icon': '🔴'
            })

        # Market signal alerts
        rsi = signals.get('RSI', {})
        if isinstance(rsi, dict) and rsi.get('signal') == 'OVERBOUGHT':
            alerts.append({
                'type': 'SIGNAL',
                'severity': 'MEDIUM',
                'message': f"RSI at {rsi.get('value', 'N/A')} — stock may be overbought",
                'icon': '⚠️'
            })
        elif isinstance(rsi, dict) and rsi.get('signal') == 'OVERSOLD':
            alerts.append({
                'type': 'OPPORTUNITY',
                'severity': 'MEDIUM',
                'message': f"RSI at {rsi.get('value', 'N/A')} — stock may be oversold (potential value)",
                'icon': '💡'
            })

        # News sentiment alerts
        neg_count = sum(1 for a in news if a.get('sentiment', {}).get('sentiment') == 'NEGATIVE')
        if neg_count >= 3:
            alerts.append({
                'type': 'RISK',
                'severity': 'MEDIUM',
                'message': f"{neg_count} negative news articles detected — sentiment turning bearish",
                'icon': '📰'
            })

        # MISMATCH DETECTION: Financial Lie Detector
        mismatches = self._detect_mismatches(metrics, signals, news)
        alerts.extend(mismatches)

        return alerts

    def _detect_mismatches(
        self,
        metrics: Dict[str, Any],
        signals: Dict[str, Any],
        news: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """
        Financial Lie Detector — detect inconsistencies
        between financials, market, and narrative.
        """
        mismatches = []

        # Strong financials but falling stock
        roa = metrics.get('ROA')
        macd = signals.get('MACD', {})
        if roa and roa > 1.0 and isinstance(macd, dict) and macd.get('signal') == 'BEARISH':
            mismatches.append({
                'type': 'MISMATCH',
                'severity': 'HIGH',
                'message': f"⚡ Mismatch: Strong ROA ({roa}%) but BEARISH market signal — investigate",
                'icon': '🔍'
            })

        # Good GNPA but negative news
        gnpa = metrics.get('GNPA')
        neg_count = sum(1 for a in news if a.get('sentiment', {}).get('sentiment') == 'NEGATIVE')
        if gnpa and gnpa < 2.0 and neg_count >= 2:
            mismatches.append({
                'type': 'MISMATCH',
                'severity': 'MEDIUM',
                'message': f"⚡ Mismatch: Healthy GNPA ({gnpa}%) but {neg_count} negative news articles",
                'icon': '🔍'
            })

        return mismatches

    def _summarize_financials(self, metrics: Dict[str, Any]) -> Dict[str, str]:
        """Create a structured financial summary."""
        summary = {}
        for key, value in metrics.items():
            if value is not None:
                if key in ('ROA', 'ROE', 'GNPA', 'NNPA', 'NIM', 'CRAR', 'CASA', 'Cost_to_Income'):
                    summary[key] = f"{value}%"
                elif key in ('Net_Profit', 'Total_Assets'):
                    summary[key] = f"₹{value:,.0f} Cr"
                else:
                    summary[key] = str(value)
        return summary

    def _summarize_market(self, signals: Dict[str, Any]) -> Dict[str, str]:
        """Summarize market signals for display."""
        summary = {}
        for key, value in signals.items():
            if isinstance(value, dict):
                summary[key] = value.get('signal', str(value.get('value', '')))
            else:
                summary[key] = str(value)
        return summary

    def _summarize_news(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize news sentiment distribution."""
        dist = {'POSITIVE': 0, 'NEGATIVE': 0, 'NEUTRAL': 0, 'RISK': 0}
        for a in articles:
            sent = a.get('sentiment', {}).get('sentiment', 'NEUTRAL')
            dist[sent] = dist.get(sent, 0) + 1

        top_headlines = [a.get('title', '') for a in articles[:5]]

        return {
            'total_articles': len(articles),
            'distribution': dist,
            'top_headlines': top_headlines,
        }

    def _calculate_risk_score(
        self,
        metrics: Dict[str, Any],
        signals: Dict[str, Any],
        news: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate an overall risk score (0-100) for the bank.
        0 = Very Low Risk, 100 = Very High Risk.
        """
        score = 50  # Start neutral

        # Financial factors
        gnpa = metrics.get('GNPA')
        if gnpa:
            if gnpa > 5: score += 20
            elif gnpa > 3: score += 10
            elif gnpa < 1.5: score -= 15

        roa = metrics.get('ROA')
        if roa:
            if roa > 1.5: score -= 10
            elif roa < 0.5: score += 10

        crar = metrics.get('CRAR')
        if crar:
            if crar < 12: score += 15
            elif crar > 16: score -= 10

        # Market factors
        rsi = signals.get('RSI', {})
        if isinstance(rsi, dict):
            if rsi.get('signal') == 'OVERBOUGHT': score += 5
            elif rsi.get('signal') == 'OVERSOLD': score += 5  # Risk of further decline

        # News factors
        neg_count = sum(1 for a in news if a.get('sentiment', {}).get('sentiment') == 'NEGATIVE')
        risk_count = sum(1 for a in news if a.get('sentiment', {}).get('sentiment') == 'RISK')
        score += neg_count * 3
        score += risk_count * 2

        score = max(0, min(100, score))

        if score < 30:
            label = 'LOW RISK'
            color = '#22c55e'
        elif score < 60:
            label = 'MODERATE RISK'
            color = '#f59e0b'
        else:
            label = 'HIGH RISK'
            color = '#ef4444'

        return {'score': score, 'label': label, 'color': color}

    def _generate_ai_narrative(
        self,
        bank_name: str,
        metrics: Dict,
        signals: Dict,
        news: List[Dict],
        rag_context: str
    ) -> str:
        """Generate AI-powered narrative combining all data sources."""
        prompt = f"""You are a senior equity research analyst. Generate a concise investment insight for {bank_name}.

FINANCIAL METRICS:
{self._summarize_financials(metrics)}

MARKET SIGNALS:
{self._summarize_market(signals)}

NEWS SENTIMENT:
{self._summarize_news(news)}

{f'ADDITIONAL CONTEXT FROM REPORTS: {rag_context[:1000]}' if rag_context else ''}

Generate a 3-paragraph insight covering:
1. **Current Position**: Financial health assessment with specific numbers
2. **Market View**: What the market is signaling and why
3. **Key Risks & Opportunities**: Forward-looking assessment

Be specific. Use numbers. Be concise. Maximum 200 words."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a senior equity research analyst at a top investment bank."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=400
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"AI narrative generation failed: {e}")
            return self._generate_rule_based_insight(bank_name, {
                'financial_summary': self._summarize_financials(metrics),
                'risk_score': self._calculate_risk_score(metrics, signals, news)
            })

    def _generate_rule_based_insight(
        self,
        bank_name: str,
        profile: Dict[str, Any]
    ) -> str:
        """Generate insight without LLM using rule-based logic."""
        risk = profile.get('risk_score', {})
        financials = profile.get('financial_summary', {})

        parts = [f"**{bank_name} Overview:**"]

        if financials:
            metric_str = ", ".join(f"{k}: {v}" for k, v in list(financials.items())[:5])
            parts.append(f"Key metrics — {metric_str}.")

        label = risk.get('label', 'UNKNOWN')
        score = risk.get('score', 'N/A')
        parts.append(f"Risk assessment: {label} (score: {score}/100).")

        alerts = profile.get('alerts', [])
        if alerts:
            alert_msgs = [a['message'] for a in alerts[:3]]
            parts.append("Notable alerts: " + "; ".join(alert_msgs))

        return " ".join(parts)

    def compare_banks(
        self,
        profiles: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate comparative analysis across multiple bank profiles.

        Args:
            profiles: Dict of {bank_name: profile_dict}.

        Returns:
            Comparative analysis with rankings.
        """
        rankings = {
            'risk': sorted(profiles.items(), key=lambda x: x[1].get('risk_score', {}).get('score', 50)),
            'best_roa': [],
            'best_gnpa': [],
        }

        # Rank by ROA (higher is better)
        roa_data = []
        for bank, profile in profiles.items():
            roa = None
            for k, v in profile.get('financial_summary', {}).items():
                if k == 'ROA':
                    try: roa = float(v.replace('%', ''))
                    except: pass
            if roa is not None:
                roa_data.append((bank, roa))
        rankings['best_roa'] = sorted(roa_data, key=lambda x: -x[1])

        # Rank by GNPA (lower is better)
        gnpa_data = []
        for bank, profile in profiles.items():
            gnpa = None
            for k, v in profile.get('financial_summary', {}).items():
                if k == 'GNPA':
                    try: gnpa = float(v.replace('%', ''))
                    except: pass
            if gnpa is not None:
                gnpa_data.append((bank, gnpa))
        rankings['best_gnpa'] = sorted(gnpa_data, key=lambda x: x[1])

        return {
            'rankings': rankings,
            'bank_count': len(profiles),
            'winner': rankings['risk'][0][0] if rankings['risk'] else None
        }


# ---------- CLI Test ----------
if __name__ == "__main__":
    engine = FusionEngine()

    profile = engine.generate_bank_profile(
        bank_name="SBI",
        financial_metrics={'ROA': 1.04, 'ROE': 20.3, 'GNPA': 2.78, 'NNPA': 0.76, 'CRAR': 16.8, 'NIM': 3.12},
        market_signals={'RSI': {'value': 55, 'signal': 'NEUTRAL'}, 'MACD': {'signal': 'BULLISH'}},
        news_articles=[
            {'title': 'SBI Q3 profit surges', 'sentiment': {'sentiment': 'POSITIVE'}},
            {'title': 'SBI NPA concerns mount', 'sentiment': {'sentiment': 'NEGATIVE'}},
        ]
    )

    print(f"Bank: {profile['bank']}")
    print(f"Risk Score: {profile['risk_score']}")
    print(f"Alerts: {len(profile['alerts'])}")
    for alert in profile['alerts']:
        print(f"  {alert['icon']} [{alert['severity']}] {alert['message']}")
    print(f"\nAI Insight:\n{profile['ai_insight']}")
