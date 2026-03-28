import pytest
from types import SimpleNamespace
from src.news_engine.intelligence import NewsIntelligence
from src.market_engine.technicals import TechnicalScanner

@pytest.fixture
def mock_opportunity():
    """Global fixture for a dummy ScoredOpportunity object."""
    return SimpleNamespace(
        ticker="AAPL",
        combined_score=85.0,
        reasons=["Strong Earnings", "Golden Cross", "High Volume"],
        is_watchlist=True,
        urgency="High",
        news_score=0.8,
        tech_score=0.7,
        technical=SimpleNamespace(signals=["RSI Oversold", "MACD Bullish"]),
        articles=[
            SimpleNamespace(
                title="Apple hits new record",
                source="Reuters",
                url="https://example.com"
            )
        ]
    )

@pytest.fixture
def mock_article():
    """Global fixture for a dummy Article object."""
    return SimpleNamespace(
        title="Fed Raises Rates",
        source="WSJ",
        url="https://wsj.com",
        category=["Macro", "Economy"]
    )

@pytest.fixture
def intel():
    """Global fixture for the NewsIntelligence engine."""
    return NewsIntelligence(watchlist_tickers=["AAPL", "TSLA"])

@pytest.fixture
def sample_article():
    """Global fixture for a raw Article structure used in intelligence tests."""
    return SimpleNamespace(
        title="TSMC beats estimates and raises guidance",
        summary="The company saw massive growth in AI chips.",
        tickers=[],
        is_watchlist=False,
        sentiment_score=0.0,
        sentiment_label="",
        catalysts=[],
        impact_score=0.0
    )

@pytest.fixture
def scanner():
    """Global fixture for the TechnicalScanner."""
    return TechnicalScanner()