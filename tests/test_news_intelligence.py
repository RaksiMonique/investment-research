import pytest
from types import SimpleNamespace
from src.news_engine.intelligence import NewsIntelligence

@pytest.fixture
def intel():
    return NewsIntelligence(watchlist_tickers=["AAPL", "TSLA"])

@pytest.fixture
def sample_article():
    return SimpleNamespace(
        title="TSMC beats estimates and raises guidance",
        summary="The company saw massive growth in AI chips. NASDAQ trading remains volatile.",
        tickers=[],
        is_watchlist=False,
        sentiment_score=0,
        sentiment_label="",
        catalysts=[],
        impact_score=0.0
    )

def test_sentiment_analysis(intel, sample_article):
    intel.analyze_sentiment(sample_article)
    # "beats" and "growth" are bullish. 2/3 = 0.66
    assert sample_article.sentiment_score > 0
    assert sample_article.sentiment_label == "bullish"

def test_ticker_extraction_and_mapping(intel, sample_article):
    intel.extract_entities(sample_article)
    
    # TSMC should be mapped to TSM
    assert "TSM" in sample_article.tickers
    # NASDAQ should be filtered out by noise list
    assert "NASDAQ" not in sample_article.tickers
    assert "ASDAQ" not in sample_article.tickers

def test_watchlist_detection(intel):
    article = SimpleNamespace(
        title="New update for AAPL",
        summary="Apple is doing well.",
        tickers=[],
        is_watchlist=False
    )
    intel.extract_entities(article)
    assert "AAPL" in article.tickers
    assert article.is_watchlist is True

def test_catalyst_detection(intel, sample_article):
    # Need to initialize catalysts list as SimpleNamespace doesn't do it automatically
    sample_article.catalysts = []
    intel.detect_catalysts(sample_article)
    
    # "beats estimates" and "raises guidance" should trigger Earnings Surprise
    assert len(sample_article.catalysts) > 0
    assert sample_article.catalysts[0]["type"] == "Earnings Surprise"
    assert sample_article.impact_score == 1.0