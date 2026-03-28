from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime

@dataclass
class Article:
    title: str
    url: str
    source: str
    timestamp: datetime
    summary: str
    content: str = ""
    category: List[str] = field(default_factory=list)
    sentiment_score: float = 0.0
    sentiment_label: str = "neutral"
    tickers: List[str] = field(default_factory=list)
    catalysts: List[Dict] = field(default_factory=list)
    is_watchlist: bool = False
    impact_score: float = 0.0
    tags: List[str] = field(default_factory=list)

@dataclass
class TechnicalSignal:
    ticker: str
    timestamp: datetime
    close: float
    change_1d: float
    vol_ratio: float
    signals: List[str] = field(default_factory=list)
    trend_score: float = 0.0

@dataclass
class ScoredOpportunity:
    ticker: str
    combined_score: float
    news_score: float
    tech_score: float
    reasons: List[str]
    articles: List[Article]
    technical: Optional[TechnicalSignal] = None
    is_watchlist: bool = False
    urgency: str = "low" # low, medium, high, urgent
