import logging
import os
import sys

# Robustness: Add the project root to sys.path to allow running as a script
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import pandas as pd
from src.config import RSS_FEEDS, DATA_DIR, WATCHLIST_PATH, DEFAULT_WATCHLIST
from src.news_engine.loader import NewsLoader
from src.news_engine.processor import NewsProcessor
from src.news_engine.intelligence import NewsIntelligence
from src.market_engine.technicals import TechnicalScanner
from src.intelligence.scorer import SignalScorer
from src.reporting.report_generator import ReportGenerator
from src.models import ScoredOpportunity

def load_watchlist():
    """Helper to load tickers from the configured watchlist path."""
    if os.path.exists(WATCHLIST_PATH):
        try:
            df = pd.read_csv(WATCHLIST_PATH)
            # Robustness: Check if 'ticker' column exists, otherwise assume first col
            if 'ticker' in df.columns:
                return df['ticker'].dropna().unique().tolist()
            else:
                return df.iloc[:, 0].dropna().unique().tolist()
        except Exception as e:
            logging.error(f"Could not load watchlist: {e}")
    # Fallback to defaults if file is missing
    return DEFAULT_WATCHLIST

def run_pipeline():
    # Configure logging to see output in your terminal
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    logging.info("Starting PIIS Full Pipeline...")
    
    # Initialize components
    watchlist = load_watchlist()
    logging.info(f"Monitoring {len(watchlist)} watchlist items.")
    
    loader = NewsLoader(RSS_FEEDS)
    processor = NewsProcessor()
    intel = NewsIntelligence(watchlist)
    scanner = TechnicalScanner()
    scorer = SignalScorer()
    reporter = ReportGenerator(output_dir=os.path.join(DATA_DIR, "reports"))

    # 1. News Pipeline
    raw_news = loader.fetch_all()
    clean_news = processor.deduplicate(raw_news)
    
    # 2. Opportunity Scoring Loop
    opps_by_ticker = {}
    tech_cache = {}  # Prevent redundant API calls for the same ticker

    for article in clean_news:
        processor.classify(article)
        intel.analyze_sentiment(article)
        intel.extract_entities(article)
        intel.detect_catalysts(article)
        
        for ticker in article.tickers:
            if ticker not in tech_cache:
                tech_cache[ticker] = scanner.scan_ticker(ticker)
            
            tech_data = tech_cache[ticker]
            
            # Skip tickers where market data is missing (false positives/aliases)
            # unless they are explicitly in the watchlist
            if not tech_data and ticker not in watchlist:
                continue
                
            final_score = scorer.calculate_combined_score(article, tech_data)
            
            # Create the Scored Opportunity object
            reasons = []
            if article.is_watchlist: reasons.append("watchlist")
            if article.impact_score > 0.5: reasons.append("catalyst")
            if tech_data and tech_data.signals: reasons.extend([s.lower() for s in tech_data.signals])
            
            if ticker not in opps_by_ticker:
                opps_by_ticker[ticker] = ScoredOpportunity(
                    ticker=ticker,
                    combined_score=final_score,
                    news_score=article.sentiment_score,
                    tech_score=tech_data.change_1d if tech_data else 0.0,
                    reasons=list(set(reasons)),
                    articles=[article],
                    technical=tech_data,
                    is_watchlist=ticker in watchlist,
                    urgency="high" if final_score > 2.0 else "medium"
                )
            else:
                # Aggregate: Keep the highest score, merge reasons and articles
                existing = opps_by_ticker[ticker]
                existing.combined_score = max(existing.combined_score, final_score)
                existing.reasons = list(set(existing.reasons + reasons))
                if article not in existing.articles:
                    existing.articles.append(article)

    # 3. Sort and Filter
    all_opps = list(opps_by_ticker.values())
    all_opps.sort(key=lambda x: x.combined_score, reverse=True)
    
    # 4. Generate Reports
    reporter.generate_all(all_opps, clean_news)
    logging.info("Pipeline Complete. Reports generated in data/reports/")

if __name__ == "__main__":
    run_pipeline()