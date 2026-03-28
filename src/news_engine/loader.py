import feedparser
import logging
from datetime import datetime
from typing import List
from src.models import Article

class NewsLoader:
    def __init__(self, feeds: List[str]):
        self.feeds = feeds

    def fetch_all(self) -> List[Article]:
        all_articles = []
        for url in self.feeds:
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries:
                    # Basic extraction
                    article = Article(
                        title=entry.get("title", ""),
                        url=entry.get("link", ""),
                        source=feed.feed.get("title", "Unknown Source"),
                        timestamp=datetime.now(), # Simplified for MVP
                        summary=entry.get("summary", "")
                    )
                    all_articles.append(article)
            except Exception as e:
                logging.error(f"Failed to fetch {url}: {e}")
        return all_articles