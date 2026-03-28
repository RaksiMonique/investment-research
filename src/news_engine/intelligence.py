import re
from typing import List
from src.models import Article
from src.config import TICKER_NOISE, TICKER_MAP

class NewsIntelligence:
    def __init__(self, watchlist_tickers: List[str]):
        self.watchlist = [t.upper() for t in watchlist_tickers]
        
    def analyze_sentiment(self, article: Article):
        bullish = ["beat", "raise", "upgrade", "growth", "buy", "profit"]
        bearish = ["miss", "cut", "downgrade", "loss", "sell", "decline"]
        
        text = (article.title + " " + article.summary).lower()
        score = 0
        score += sum(1 for w in bullish if w in text)
        score -= sum(1 for w in bearish if w in text)
        
        # Normalize score based on hits, avoiding division by zero
        denominator = max(1, sum(1 for w in bullish + bearish if w in text))
        article.sentiment_score = max(-1.0, min(1.0, score / denominator))
        article.sentiment_label = "bullish" if score > 0 else "bearish" if score < 0 else "neutral"

    def extract_entities(self, article: Article):
        """Detects Tickers using $TICKER or UPPERCASE patterns."""
        text = article.title + " " + article.summary
        
        # Improved Regex: Ensure we match the WHOLE word to avoid clipping (e.g., NASDAQ -> ASDAQ)
        # Now matches 1-5 letters (to catch 'V', 'T', etc.) but only as distinct words.
        found_tickers = re.findall(r'\b\$?([A-Z]{2,5})\b', text)
        
        # Filter out noise unless the ticker is explicitly in our watchlist
        # Also apply mapping for known aliases
        raw_valid = {t for t in found_tickers if t not in TICKER_NOISE or t in self.watchlist}
        valid_tickers = {TICKER_MAP.get(t, t) for t in raw_valid}
        article.tickers = list(valid_tickers)
        
        # Check if any are in our watchlist
        if any(t in self.watchlist for t in article.tickers):
            article.is_watchlist = True

    def detect_catalysts(self, article: Article):
        catalyst_map = {
            "Earnings Surprise": ["beats estimates", "raises guidance"],
            "M&A Alert": ["acquisition", "merger agreement"],
            "FDA/Regulatory": ["approval", "clearance", "rejected"]
        }
        text = (article.title + " " + article.summary).lower()
        for name, phrases in catalyst_map.items():
            if any(p in text for p in phrases):
                article.catalysts.append({"type": name, "impact": "high"})
                article.impact_score = 1.0