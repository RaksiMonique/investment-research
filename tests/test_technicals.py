import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
from src.market_engine.technicals import TechnicalScanner

@pytest.fixture
def scanner():
    return TechnicalScanner()

@patch('yfinance.Ticker')
def test_scan_ticker_signals(mock_ticker, scanner):
    # Create dummy price data
    # 21 days of data to satisfy the 20-day moving average/max requirements
    dates = pd.date_range(end='2024-01-01', periods=25)
    
    # Simulate a breakout: Last price (150) is higher than previous 20-day high (140)
    # Simulate unusual volume: Last volume (2000) is > 2x average (500)
    data = pd.DataFrame({
        'Open': [100]*25,
        'High': [140]*24 + [150],
        'Low': [90]*25,
        'Close': [135]*24 + [145],
        'Volume': [500]*24 + [2000]
    }, index=dates)
    
    # Mock the yfinance Ticker object and its history method
    mock_instance = MagicMock()
    mock_instance.history.return_value = data
    mock_ticker.return_value = mock_instance

    signal = scanner.scan_ticker("AAPL")

    assert signal is not None
    assert "UNUSUAL_VOLUME" in signal.signals
    assert "20D_BREAKOUT" in signal.signals
    assert signal.vol_ratio == 4.0 # 2000 / 500

@patch('yfinance.Ticker')
def test_scan_ticker_empty_data(mock_ticker, scanner):
    mock_instance = MagicMock()
    mock_instance.history.return_value = pd.DataFrame() # Empty
    mock_ticker.return_value = mock_instance

    assert scanner.scan_ticker("INVALID") is None