import yfinance as yf
import logging
import pandas as pd
from src.models import TechnicalSignal
from datetime import datetime

class TechnicalScanner:
    def scan_ticker(self, ticker: str) -> TechnicalSignal:
        try:
            # Use a Ticker object for more silent/structured access
            t = yf.Ticker(ticker)
            data = t.history(period="60d", interval="1d")
            
            if data.empty: return None
            
            # Calculations
            last_close = data['Close'].iloc[-1]
            prev_close = data['Close'].iloc[-2]
            # Exclude current bar from average to detect volume spikes accurately
            avg_vol = data['Volume'].iloc[:-1].tail(20).mean()
            curr_vol = data['Volume'].iloc[-1]
            
            change_1d = ((last_close - prev_close) / prev_close) * 100
            vol_ratio = curr_vol / avg_vol if avg_vol > 0 else 0.0
            
            signals = []
            if vol_ratio > 2.0: signals.append("UNUSUAL_VOLUME")
            if last_close > data['High'].tail(20).iloc[:-1].max(): signals.append("20D_BREAKOUT")
            return TechnicalSignal(
                ticker=ticker,
                timestamp=datetime.now(),
                close=float(last_close),
                change_1d=float(change_1d),
                vol_ratio=float(vol_ratio),
                signals=signals
            )
        except Exception as e:
            logging.error(f"Error scanning {ticker}: {e}")
            return None