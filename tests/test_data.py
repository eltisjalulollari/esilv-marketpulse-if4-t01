import json
import os
import time
from unittest.mock import Mock

import pandas as pd

from src.data import yahoo_provider as provider


def test_live_data(monkeypatch, tmp_path):
    monkeypatch.setattr(provider, "CACHE_DIR", tmp_path)

    # Fake Yahoo Finance response.
    df = pd.DataFrame(
        {
            "Open": [100.0, 105.0, 110.0],
            "High": [110.0, 115.0, 120.0],
            "Low": [95.0, 100.0, 105.0],
            "Close": [105.0, 110.0, None],
            "Volume": [1000, 2000, 3000],
        },
        index=pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"]),
    )

    fake_ticker = Mock()
    fake_ticker.history.return_value = df

    monkeypatch.setattr(provider.yf, "Ticker", Mock(return_value=fake_ticker))

    prices, source = provider.fetch_yahoo_prices(provider.YAHOO_SYMBOLS["SP500"], "SP500")

    assert source == "live"
    assert len(prices) == 2
    assert prices[0]["ticker"] == "SP500"
    assert prices[0]["date"] == "2026-01-02"
    assert prices[0]["close"] == 105.0

    fake_ticker.history.assert_called_once_with(
        period="1y",
        interval="1d",
        auto_adjust=True,
    )

    assert (tmp_path / "SP500_1y_1d.json").exists()


def test_fresh_cache(monkeypatch, tmp_path):
    monkeypatch.setattr(provider, "CACHE_DIR", tmp_path)

    prices = [{"ticker": "NVDA", "close": 100.0}]
    cache_file = tmp_path / "NVDA_1y_1d.json"
    cache_file.write_text(json.dumps(prices))

    download = Mock()
    monkeypatch.setattr(provider, "_download_yahoo_prices", download)

    result, source = provider.fetch_yahoo_prices("NVDA", "NVDA")

    assert source == "cache"
    assert result == prices
    download.assert_not_called()


def test_expired_cache_when_yahoo_fails(monkeypatch, tmp_path):
    monkeypatch.setattr(provider, "CACHE_DIR", tmp_path)

    prices = [{"ticker": "MSFT", "close": 200.0}]
    cache_file = tmp_path / "MSFT_1y_1d.json"
    cache_file.write_text(json.dumps(prices))

    # Make the cache two days old.
    old_time = time.time() - 48 * 60 * 60
    os.utime(cache_file, (old_time, old_time))

    download = Mock(side_effect=ValueError("Yahoo unavailable"))
    monkeypatch.setattr(provider, "_download_yahoo_prices", download)

    result, source = provider.fetch_yahoo_prices("MSFT", "MSFT")

    assert source == "cache"
    assert result == prices
    download.assert_called_once()


def test_sample_fallback(monkeypatch, tmp_path):
    monkeypatch.setattr(provider, "CACHE_DIR", tmp_path)

    download = Mock(side_effect=ValueError("Yahoo unavailable"))
    monkeypatch.setattr(provider, "_download_yahoo_prices", download)

    dates = []

    for symbol, ticker in [
        ("NVDA", "NVDA"),
        ("MSFT", "MSFT"),
        (provider.YAHOO_SYMBOLS["SP500"], "SP500"),
    ]:
        prices, source = provider.fetch_yahoo_prices(symbol, ticker)

        assert source == "sample"
        assert len(prices) == 30
        assert all(row["ticker"] == ticker for row in prices)
        assert all(row["close"] > 0 for row in prices)

        dates.append([row["date"] for row in prices])

    assert dates[0] == dates[1] == dates[2]
