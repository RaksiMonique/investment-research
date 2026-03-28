import os
import json
import csv
import pandas as pd
from datetime import datetime
from typing import List
from src.models import ScoredOpportunity, Article

class ReportGenerator:
    def __init__(self, output_dir: str, date_obj: datetime = None):
        self.output_dir = output_dir
        self.date_str = (date_obj or datetime.now()).strftime("%Y-%m-%d")
        
        # Ensure directories exist
        for sub in ['markdown', 'csv', 'json']:
            os.makedirs(os.path.join(output_dir, sub), exist_ok=True)

    def generate_all(self, opportunities: List[ScoredOpportunity], all_news: List[Article]):
        """Orchestrates the generation of all report types."""
        self.to_terminal(opportunities)
        self.to_markdown(opportunities, all_news)
        self.to_csv(opportunities)
        self.to_json(opportunities)

    def _get_signal_interpretation(self, reasons: List[str]) -> str:
        """Translates raw tags into human-readable investment context."""
        notes = []
        if "watchlist" in reasons: notes.append("Core holding/Watchlist priority.")
        if "catalyst" in reasons: notes.append("News-driven event.")
        if "unusual_volume" in reasons: notes.append("High conviction (Volume spike).")
        if "20d_breakout" in reasons: notes.append("Momentum breakout.")
        return " | ".join(notes) if notes else "Stable price action."

    def to_terminal(self, opps: List[ScoredOpportunity]):
        print(f"\n{'='*60}")
        print(f" PIIS DAILY BRIEFING - {self.date_str}")
        print(f" Legend: >2.0 High Priority | 1.0-2.0 Actionable | <1.0 Informational")
        print(f" Combined Score: (News Sentiment + Catalyst) + (Trend + Volume Alignment)")
        print(f"{'='*60}")
        
        # 1. Watchlist Highlights
        watchlist_hits = [o for o in opps if o.is_watchlist]
        if watchlist_hits:
            print(f"\n⭐ WATCHLIST ALERTS")
            for o in watchlist_hits[:5]:
                interpretation = self._get_signal_interpretation(o.reasons)
                print(f"  • {o.ticker:<6} | Score: {o.combined_score:>4.1f} | {interpretation}")

        # 2. Top Ranked
        print(f"\n🚀 TOP MARKET OPPORTUNITIES")
        for o in opps[:5]:
            interpretation = self._get_signal_interpretation(o.reasons)
            print(f"  [{o.ticker:<6}] Score: {o.combined_score:>4.1f} | {interpretation}")
            print(f"    Primary Catalyst: {o.articles[0].title[:75]}...")
            
        print(f"\n{'='*60}\n")

    def to_markdown(self, opps: List[ScoredOpportunity], all_news: List[Article]):
        md_path = os.path.join(self.output_dir, 'markdown', f"report_{self.date_str}.md")
        
        with open(md_path, 'w') as f:
            f.write(f"# 📈 Personal Investing Intelligence Briefing\n")
            f.write(f"**Date:** {self.date_str} | **Scope:** US Markets & Watchlist\n\n")
            
            f.write("## 💡 How to Read This Report\n")
            f.write("This report combines **Alternative Data** (News/Sentiment) with **Technical Analysis** to surface high-probability setups. "
                    "A higher **Score** indicates alignment between news catalysts and price action.\n\n"
                    "### 📊 Scoring Framework\n"
                    "- **Score > 2.0**: **High Conviction**. Significant news catalyst confirmed by strong technical price/volume action.\n"
                    "- **Score 1.0 - 2.0**: **Actionable**. Notable development in either news or technicals that warrants closer review.\n"
                    "- **Score < 1.0**: **Informational**. Items that are currently under-the-radar or have mixed signals.\n\n"
                    "**Methodology:** The system scans RSS feeds for keywords and sentiment, then cross-references tickers against "
                    "market data. A score is built by combining sentiment strength, catalyst severity, and technical confirmation "
                    "(like unusual volume or price breakouts). Watchlist items receive a priority 'boost' to ensure visibility.\n\n")
            
            # Section 1: Executive Summary
            f.write("## 🎯 Top Opportunities & Risks\n")
            f.write("| Ticker | Score | Context | Urgency |\n")
            f.write("| :--- | :--- | :--- | :--- |\n")
            for o in opps[:10]:
                context = self._get_signal_interpretation(o.reasons)
                f.write(f"| **{o.ticker}** | {o.combined_score} | {context} | {o.urgency.upper()} |\n")
            
            # Section 2: News + Technical Alignment
            f.write("\n## ⚡ High-Confidence Alignment (News + Price)\n")
            f.write("These tickers show 'Double Confirmation': Positive news supported by strong buying volume or price breakouts.\n\n")
            aligned = [o for o in opps if o.news_score > 0 and o.tech_score > 0]
            for o in aligned[:5]:
                f.write(f"### {o.ticker} (Score: {o.combined_score})\n")
                f.write(f"- **Technicals:** {', '.join(o.technical.signals) if o.technical else 'N/A'}\n")
                f.write(f"- **Primary News:** {o.articles[0].title if o.articles else 'N/A'}\n")
                f.write(f"- **Takeaway:** This ticker shows news catalysts aligning with price movement.\n\n")

            # Section 3: Macro Watch
            f.write("\n## 🌍 Macro & Sector Developments\n")
            macro_news = [n for n in all_news if "Macro" in n.category]
            for n in macro_news[:5]:
                f.write(f"- **{n.source}**: {n.title} [Read More]({n.url})\n")

            # Section 4: Investor Glossary
            f.write("\n---\n### 📚 Signal Glossary\n")
            f.write("- **Unusual Volume**: Trading activity is > 200% of the 20-day average. Suggests institutional entry/exit.\n")
            f.write("- **20D Breakout**: Price has cleared a 20-day high. Classic momentum entry signal.\n")
            f.write("- **Catalyst**: High-impact news like Earnings, M&A, or Regulatory shifts.\n")
            f.write("- **Watchlist**: Specifically tracked tickers. These receive priority ranking to ensure you never miss an update.\n")
            f.write("- **Sentiment Score**: An AI-driven score (-1 to +1) based on keyword tone in news flow.\n")

    def to_csv(self, opps: List[ScoredOpportunity]):
        csv_path = os.path.join(self.output_dir, 'csv', f"signals_{self.date_str}.csv")
        data = []
        for o in opps:
            data.append({
                "ticker": o.ticker,
                "score": o.combined_score,
                "urgency": o.urgency,
                "reasons": "; ".join(o.reasons),
                "watchlist": o.is_watchlist
            })
        pd.DataFrame(data).to_csv(csv_path, index=False)

    def to_json(self, opps: List[ScoredOpportunity]):
        json_path = os.path.join(self.output_dir, 'json', f"data_{self.date_str}.json")
        # Simplified export for MVP
        export_data = []
        for o in opps:
            # Create a serializable dictionary manually to avoid vars() side effects
            entry = {
                "ticker": o.ticker,
                "score": o.combined_score,
                "urgency": o.urgency,
                "technical": vars(o.technical) if o.technical else None,
                "articles": [a.title for a in o.articles] if o.articles else [],
                "reasons": o.reasons
            }
            export_data.append(entry)
            
        with open(json_path, 'w') as f:
            json.dump(export_data, f, indent=4, default=str)
