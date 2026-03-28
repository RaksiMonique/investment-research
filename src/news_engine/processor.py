import re
from typing import List
from src.models import Article

class NewsProcessor:
    def clean(self, text: str) -> str:
        """Removes HTML and standardizes whitespace."""
        text = re.sub(r'<.*?>', '', text)
        return " ".join(text.split())

    def deduplicate(self, articles: List[Article]) -> List[Article]:
        """Deduplication using normalized title keys."""
        unique_articles = {}
        for art in articles:
            # Create a 'fingerprint' of the title
            clean_title = re.sub(r'\W+', '', art.title).lower()
            if clean_title not in unique_articles:
                unique_articles[clean_title] = art
        return list(unique_articles.values())

    def classify(self, article: Article):
        """Rules-based classification (MVP)."""
        keywords = {
            "Earnings": ["earnings", "eps", "quarterly", "revenue"],
            "M&A": ["merger", "acquisition", "buyout", "takeover"],
            "Macro": ["fed", "inflation", "cpi", "interest rates", "central bank"],
            "Legal": ["lawsuit", "investigation", "sec", "regulation"]
        }
        text = (article.title + " " + article.summary).lower()
        for cat, words in keywords.items():
            if any(w in text for w in words):
                article.category.append(cat)