import os
import json
import pytest
import pandas as pd
from types import SimpleNamespace
from src.reporting.report_generator import ReportGenerator

@pytest.fixture
def mock_opportunity():
    """Creates a dummy ScoredOpportunity object using SimpleNamespace."""
    return SimpleNamespace(
        ticker="AAPL",
        combined_score=85,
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
    """Creates a dummy Article object for macro news."""
    return SimpleNamespace(
        title="Fed Raises Rates",
        source="WSJ",
        url="https://wsj.com",
        category=["Macro", "Economy"]
    )

def test_report_generator_initialization(tmp_path):
    """Test if directories are created correctly."""
    output_dir = str(tmp_path)
    ReportGenerator(output_dir)
    
    for sub in ['markdown', 'csv', 'json']:
        assert os.path.isdir(os.path.join(output_dir, sub))

def test_generate_all_creates_files(tmp_path, mock_opportunity, mock_article):
    """Verify that all report formats are generated."""
    output_dir = str(tmp_path)
    generator = ReportGenerator(output_dir)
    
    generator.generate_all([mock_opportunity], [mock_article])
    
    date_str = generator.date_str
    assert os.path.exists(os.path.join(output_dir, 'markdown', f"report_{date_str}.md"))
    assert os.path.exists(os.path.join(output_dir, 'csv', f"signals_{date_str}.csv"))
    assert os.path.exists(os.path.join(output_dir, 'json', f"data_{date_str}.json"))

def test_csv_content_accuracy(tmp_path, mock_opportunity):
    """Verify the data inside the generated CSV is correct."""
    output_dir = str(tmp_path)
    generator = ReportGenerator(output_dir)
    
    generator.to_csv([mock_opportunity])
    
    csv_path = os.path.join(output_dir, 'csv', f"signals_{generator.date_str}.csv")
    df = pd.read_csv(csv_path)
    
    assert len(df) == 1
    assert df.iloc[0]['ticker'] == "AAPL"
    assert df.iloc[0]['score'] == 85
    # Verify the join logic for reasons
    assert "Strong Earnings; Golden Cross" in df.iloc[0]['reasons']
    assert df.iloc[0]['watchlist'] == True

def test_json_content_serialization(tmp_path, mock_opportunity):
    """Ensure JSON serialization handles nested objects/lists correctly."""
    output_dir = str(tmp_path)
    generator = ReportGenerator(output_dir)
    
    generator.to_json([mock_opportunity])
    
    json_path = os.path.join(output_dir, 'json', f"data_{generator.date_str}.json")
    with open(json_path, 'r') as f:
        data = json.load(f)
        
    assert len(data) == 1
    assert data[0]['ticker'] == "AAPL"
    # Verify technicals were flattened to a dict via vars()
    assert isinstance(data[0]['technical'], dict)
    # Verify articles were flattened to titles
    assert data[0]['articles'] == ["Apple hits new record"]

def test_terminal_output(tmp_path, mock_opportunity, capsys):
    """Verify that the terminal briefing prints correctly using capsys."""
    output_dir = str(tmp_path)
    generator = ReportGenerator(output_dir)
    
    generator.to_terminal([mock_opportunity])
    
    captured = capsys.readouterr()
    assert "PIIS DAILY BRIEFING" in captured.out
    assert "AAPL   | Score: 85.0" in captured.out
    assert "WATCHLIST ALERTS" in captured.out
    assert "Legend: >2.0 High Priority" in captured.out
    assert "Combined Score:" in captured.out
    # Verify urgency/tags
    assert "Strong Earnings" in captured.out