import pytest

from src.app import snapshot as snapshot_module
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


def test_message_when_cache_is_used():
    snapshot = make_fake_snapshot()
    snapshot["source"] = "cache"
    messages = make_messages(snapshot)
    assert len(messages) == 1
    assert "cache" in messages[0]
    # The cache can be fresh, so we must not say that Yahoo failed.
    assert "did not answer" not in messages[0]


def test_app_can_be_created():
    app = create_app(make_fake_snapshot())
    assert app.layout is not None


# Tests for build_market_snapshot(). Yahoo is replaced by fake prices.

FAKE_CLOSES = {
    "NVDA": [100.0, 110.0, 120.0],
    "MSFT": [100.0, 105.0, 110.0],
    "SP500": [100.0, 102.0, 104.0],
}
FAKE_DATES = ["2026-01-02", "2026-01-05", "2026-01-06"]


def make_rows(ticker, dates, closes):
    rows = []
    for date, close in zip(dates, closes, strict=True):
        rows.append(
            {
                "date": date,
                "ticker": ticker,
                "open": close,
                "high": close,
                "low": close,
                "close": close,
                "volume": 1000,
            }
        )
    return rows


def fake_fetch(symbol, canonical_ticker, period="1y", interval="1d"):
    return make_rows(canonical_ticker, FAKE_DATES, FAKE_CLOSES[canonical_ticker]), "live"


def test_snapshot_has_all_keys(monkeypatch):
    monkeypatch.setattr(snapshot_module, "fetch_yahoo_prices", fake_fetch)
    snapshot = snapshot_module.build_market_snapshot()
    assert set(snapshot.keys()) == set(make_fake_snapshot().keys())


def test_snapshot_values(monkeypatch):
    monkeypatch.setattr(snapshot_module, "fetch_yahoo_prices", fake_fetch)
    snapshot = snapshot_module.build_market_snapshot()
    assert snapshot["source"] == "live"
    assert snapshot["start"] == "2026-01-02"
    assert snapshot["end"] == "2026-01-06"
    assert snapshot["lookback"] == "1 year"
    assert snapshot["returns"]["NVDA"] == pytest.approx(0.20)
    assert snapshot["relative"]["NVDA"] == pytest.approx(0.20 - 0.04)
    assert snapshot["base_100"]["MSFT"][-1]["value"] == pytest.approx(110.0)
    assert snapshot["warnings"] == []
    assert snapshot["dropped_rows"] == 0


def test_snapshot_with_sample_data(monkeypatch):
    def fake_fetch_sample(symbol, canonical_ticker, period="1y", interval="1d"):
        rows, _ = fake_fetch(symbol, canonical_ticker)
        if canonical_ticker == "MSFT":
            return rows, "sample"
        return rows, "live"

    monkeypatch.setattr(snapshot_module, "fetch_yahoo_prices", fake_fetch_sample)
    snapshot = snapshot_module.build_market_snapshot()
    assert snapshot["source"] == "sample"
    assert len(snapshot["warnings"]) == 1
    # The sample is short, so we must not say "1 year".
    assert snapshot["lookback"] == "3 trading days"


def test_snapshot_counts_dropped_rows(monkeypatch):
    def fake_fetch_missing_date(symbol, canonical_ticker, period="1y", interval="1d"):
        if canonical_ticker == "MSFT":
            # MSFT has no price on 2026-01-05.
            return make_rows("MSFT", ["2026-01-02", "2026-01-06"], [100.0, 110.0]), "live"
        return fake_fetch(symbol, canonical_ticker)

    monkeypatch.setattr(snapshot_module, "fetch_yahoo_prices", fake_fetch_missing_date)
    snapshot = snapshot_module.build_market_snapshot()
    # NVDA and SP500 each lose the date 2026-01-05.
    assert snapshot["dropped_rows"] == 2
    assert len(snapshot["base_100"]["NVDA"]) == 2


def test_snapshot_without_common_dates(monkeypatch):
    def fake_fetch_other_dates(symbol, canonical_ticker, period="1y", interval="1d"):
        if canonical_ticker == "MSFT":
            return make_rows("MSFT", ["2026-02-02"], [100.0]), "live"
        return fake_fetch(symbol, canonical_ticker)

    monkeypatch.setattr(snapshot_module, "fetch_yahoo_prices", fake_fetch_other_dates)
    with pytest.raises(ValueError):
        snapshot_module.build_market_snapshot()
