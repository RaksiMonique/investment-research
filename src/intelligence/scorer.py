from src.models import Article, TechnicalSignal
from src.config import WEIGHTS

class SignalScorer:
    def calculate_combined_score(self, article: Article, tech: TechnicalSignal = None):
        score = 0.0
        
        # News contribution
        score += article.sentiment_score * WEIGHTS["sentiment"]
        if article.is_watchlist: score *= WEIGHTS["watchlist_boost"]
        if article.impact_score > 0.5: score += WEIGHTS["catalyst_high"]
        
        # Technical contribution
        if tech:
            if "UNUSUAL_VOLUME" in tech.signals: score += WEIGHTS["volume_spike"]
            if "20D_BREAKOUT" in tech.signals: score += WEIGHTS["breakout"]
            if tech.change_1d > 3.0: score += 0.3
            
        return round(score, 2)