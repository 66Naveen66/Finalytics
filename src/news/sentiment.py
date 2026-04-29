"""
News Sentiment Classification for FINALYTICS.

Classifies banking news articles into positive, negative, neutral,
and risk categories using keyword-based heuristics.
"""

import re
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class SentimentClassifier:
    """Classify news sentiment using keyword/pattern matching."""

    def __init__(self):
        # Positive indicator keywords
        self.positive_keywords = [
            r'\bprofit\s+(?:rises?|grows?|jumps?|surges?|increases?)',
            r'\brecord\s+(?:profit|high|earnings)',
            r'\bstrong\s+(?:results?|performance|growth)',
            r'\bupgrade[ds]?\b', r'\boutperform',
            r'\bdividend\s+(?:declared|announced|hike)',
            r'\bnpa\s+(?:declines?|improves?|falls?|reduces?)',
            r'\bgrowth\b', r'\brally\b', r'\bbullish\b',
            r'\bbeat\s+estimates?\b', r'\bexpansion\b',
            r'\bimprove[ds]?\b', r'\bright\s+issue\b',
        ]

        # Negative indicator keywords
        self.negative_keywords = [
            r'\bprofit\s+(?:falls?|drops?|declines?|slumps?)',
            r'\bloss(?:es)?\b', r'\bdefault\b',
            r'\bnpa\s+(?:rises?|increases?|surges?)',
            r'\bdowngrade[ds]?\b', r'\bunderperform',
            r'\bfraud\b', r'\bscam\b', r'\bpenalt(?:y|ies)\b',
            r'\bfine[ds]?\b', r'\brestructur',
            r'\bstress(?:ed)?\s+(?:assets?|loans?)',
            r'\bbearish\b', r'\bslump\b', r'\bcrash\b',
            r'\bwriteoff\b', r'\bwrite[\-\s]off\b',
            r'\brbi\s+(?:action|penalty|ban|restriction)',
        ]

        # Risk indicator keywords
        self.risk_keywords = [
            r'\brisk\b', r'\bconcern\b', r'\bwarning\b',
            r'\bvolatil', r'\buncertain', r'\bcaution\b',
            r'\binvestigation\b', r'\bprobe\b',
            r'\bregulat(?:ory|ion)\s+(?:action|scrutiny|issue)',
            r'\bliquidity\s+(?:crunch|concerns?|issues?)',
            r'\bcredit\s+(?:risk|concerns?)',
            r'\basset\s+quality\s+(?:concern|issue|worsen)',
        ]

    def classify(self, text: str) -> Dict[str, Any]:
        """
        Classify a news article's sentiment.

        Args:
            text: Article title + summary combined.

        Returns:
            Dict with sentiment label, confidence, and matched keywords.
        """
        text_lower = text.lower()

        pos_matches = self._count_matches(text_lower, self.positive_keywords)
        neg_matches = self._count_matches(text_lower, self.negative_keywords)
        risk_matches = self._count_matches(text_lower, self.risk_keywords)

        pos_count = len(pos_matches)
        neg_count = len(neg_matches)
        risk_count = len(risk_matches)

        total = pos_count + neg_count + risk_count

        if total == 0:
            return {
                'sentiment': 'NEUTRAL',
                'confidence': 0.5,
                'positive_signals': [],
                'negative_signals': [],
                'risk_signals': [],
                'color': '#808080'
            }

        # Determine dominant sentiment
        if neg_count > pos_count and neg_count >= risk_count:
            sentiment = 'NEGATIVE'
            confidence = min(neg_count / max(total, 1), 1.0)
            color = '#ef4444'
        elif risk_count > pos_count and risk_count > neg_count:
            sentiment = 'RISK'
            confidence = min(risk_count / max(total, 1), 1.0)
            color = '#f59e0b'
        elif pos_count > 0:
            sentiment = 'POSITIVE'
            confidence = min(pos_count / max(total, 1), 1.0)
            color = '#22c55e'
        else:
            sentiment = 'NEUTRAL'
            confidence = 0.5
            color = '#808080'

        return {
            'sentiment': sentiment,
            'confidence': round(confidence, 2),
            'positive_signals': pos_matches,
            'negative_signals': neg_matches,
            'risk_signals': risk_matches,
            'color': color
        }

    def _count_matches(self, text: str, patterns: List[str]) -> List[str]:
        """Count keyword matches and return matched terms."""
        matches = []
        for pattern in patterns:
            found = re.findall(pattern, text, re.IGNORECASE)
            matches.extend(found)
        return matches

    def classify_articles(
        self,
        articles: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Classify sentiment for a list of news articles.

        Args:
            articles: List of article dicts with 'title' and 'summary'.

        Returns:
            Articles with added 'sentiment' field.
        """
        for article in articles:
            text = f"{article.get('title', '')} {article.get('summary', '')}"
            article['sentiment'] = self.classify(text)
        return articles

    def get_sentiment_distribution(
        self,
        articles: List[Dict[str, Any]]
    ) -> Dict[str, int]:
        """Count articles by sentiment type."""
        dist = {'POSITIVE': 0, 'NEGATIVE': 0, 'NEUTRAL': 0, 'RISK': 0}
        for article in articles:
            sent = article.get('sentiment', {}).get('sentiment', 'NEUTRAL')
            dist[sent] = dist.get(sent, 0) + 1
        return dist


# ---------- CLI Test ----------
if __name__ == "__main__":
    classifier = SentimentClassifier()

    test_headlines = [
        "SBI Q3 profit surges 84% to record high on strong loan growth",
        "HDFC Bank NPA rises sharply, asset quality concerns mount",
        "RBI warns banks about liquidity risk amid global uncertainty",
        "Axis Bank declares dividend of Rs 12 per share",
        "Indian banking sector outlook remains stable: Moody's",
    ]

    for headline in test_headlines:
        result = classifier.classify(headline)
        print(f"[{result['sentiment']:8s}] {headline}")
