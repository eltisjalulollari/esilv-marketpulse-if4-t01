from src.app.dashboard import (
    create_app,
    format_percent,
    make_figure,
    make_messages,
    make_table_rows,
)


def make_fake_snapshot():
    """Small snapshot with the same keys as build_market_snapshot()."""
    return {
        "provider": "Yahoo Finance via yfinance",
        "source": "live",
        "lookback": "1 year",
        "interval": "Daily",
        "start": "2026-01-02",
        "end": "2026-01-05",
        "warnings": [],
        "dropped_rows": 0,
        "instruments": ["NVDA", "MSFT"],
        "benchmark": "SP500",
        "base_100": {
            "NVDA": [
                {"date": "2026-01-02", "value": 100.0},
                {"date": "2026-01-05", "value": 152.0},
            ],
            "MSFT": [
                {"date": "2026-01-02", "value": 100.0},
                {"date": "2026-01-05", "value": 134.0},
            ],
            "SP500": [
                {"date": "2026-01-02", "value": 100.0},
                {"date": "2026-01-05", "value": 121.0},
            ],
        },
        "returns": {"NVDA": 0.52, "MSFT": 0.34, "SP500": 0.21},
        "volatility": {"NVDA": 0.38, "MSFT": 0.24, "SP500": 0.19},
        "sharpe": {"NVDA": 1.38, "MSFT": 1.42, "SP500": 1.21},
        "relative": {"NVDA": 0.31, "MSFT": 0.13},
    }


def test_format_percent():
    assert format_percent(0.52) == "52.0%"
    assert format_percent(None) == "-"


def test_figure_has_one_line_per_selected_asset():
    snapshot = make_fake_snapshot()
    figure = make_figure(snapshot, ["NVDA", "MSFT", "SP500"])
    assert len(figure.data) == 3


def test_filter_keeps_only_selected_lines():
    snapshot = make_fake_snapshot()
    figure = make_figure(snapshot, ["NVDA"])
    assert len(figure.data) == 1
    assert figure.data[0].name == "NVDA"


def test_table_has_benchmark_last_without_relative():
    rows = make_table_rows(make_fake_snapshot())
    assert len(rows) == 3
    assert rows[0]["Return"] == "52.0%"
    assert rows[-1]["Asset"] == "SP500"
    assert rows[-1]["Relative to index"] == "-"


def test_no_message_when_data_is_live():
    assert make_messages(make_fake_snapshot()) == []


def test_message_when_sample_data_is_used():
    snapshot = make_fake_snapshot()
    snapshot["source"] = "sample"
    messages = make_messages(snapshot)
    assert len(messages) == 1
    assert "sample" in messages[0]


def test_app_can_be_created():
    app = create_app(make_fake_snapshot())
    assert app.layout is not None
