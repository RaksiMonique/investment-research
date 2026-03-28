import os

# Scraper Settings
RSS_FEEDS = [
    "https://feeds.finance.yahoo.com/rss/2.0/headline?s=AAPL,MSFT,GOOG,TSLA&region=US&lang=en-US",
    "https://www.cnbc.com/id/10000664/device/rss/rss.html", # Finance News
    "https://news.google.com/rss/search?q=stock+market+analysis&hl=en-US&gl=US&ceid=US:en"
]

# Weights for the Ranking Engine
WEIGHTS = {
    "watchlist_boost": 1.5,
    "catalyst_high": 0.8,
    "sentiment": 0.3,
    "volume_spike": 0.5,
    "breakout": 0.6
}

# Ticker Extraction Settings
TICKER_NOISE = {
    "NYSE", "NASDAQ", "SEC", "CEO", "CFO", "GDP", "CPI", "FED", "FOMC", "SPDR",
    "USA", "US", "UK", "EU", "CNBC", "CNN", "WSJ", "RSS", "ETF", "ARK", "ASDAQ",
    "REIT", "IPO", "SPAC", "PE", "EPS", "DCF", "GPT", "BULL", "BEAR", "INFO",
    "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC",
    "HOLD", "BUY", "SELL", "NEWS", "STOCK", "PRICE", "EST", "ET", "PT", "HA", "VQ", "GPU",
    "TQ", "QQ", "GU", "UQ", "OA", "VE", "JB", "ZSP", "EJL", "VVM", "MENV", "TBPN", "BVNK", "WIRE",
    "XIC", "DTOL", "UCLA", "JDIV", "AI"
}

TICKER_MAP = {
    "TSMC": "TSM",
    "CIBC": "CM",
    "GOOGLE": "GOOGL"
}

# Fallback tickers if watchlist.csv is missing
DEFAULT_WATCHLIST = ["AAPL", "TSLA", "NVDA"]

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
WATCHLIST_PATH = os.path.join(DATA_DIR, "watchlist.csv")