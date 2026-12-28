import csv
import json
import logging
import time
from pathlib import Path

import yfinance as yf

logger = logging.getLogger(__name__)
YAHOO_SYMBOLS = {
    "NVDA": "NVDA",
    "MSFT": "MSFT",
    "SP500": "^GSPC",
}

CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "cache"
SAMPLE_FILE = Path(__file__).resolve().parents[2] / "data" / "sample" / "prices.csv"
CACHE_TTL_SECONDS = 24 * 60 * 60


def _download_yahoo_prices(symbol, canonical_ticker, period, interval):
    ticker = yf.Ticker(symbol)

    df = ticker.history(
        period=period,
        interval=interval,
        auto_adjust=True,
    )

    if df.empty:
        raise ValueError(f"No data available for {symbol}")

    df = df.sort_index()
    df = df.dropna(subset=["Open", "High", "Low", "Close", "Volume"])

    prices = []

    for date, row in df.iterrows():
        prices.append(
            {
                "date": date.strftime("%Y-%m-%d"),
                "ticker": canonical_ticker,
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"]),
            }
        )

    if not prices:
        raise ValueError(f"No valid data available for {symbol}")

    return prices


def _load_sample_prices(canonical_ticker):
    prices = []

    with SAMPLE_FILE.open("r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["ticker"] == canonical_ticker:
                prices.append(
                    {
                        "date": row["date"],
                        "ticker": row["ticker"],
                        "open": float(row["open"]),
                        "high": float(row["high"]),
                        "low": float(row["low"]),
                        "close": float(row["close"]),
                        "volume": int(row["volume"]),
                    }
                )

    if not prices:
        raise ValueError(f"No sample data for {canonical_ticker}")

    return prices


def fetch_yahoo_prices(
    symbol: str,
    canonical_ticker: str,
    period: str = "1y",
    interval: str = "1d",
) -> tuple[list[dict], str]:
    cache_file = CACHE_DIR / f"{canonical_ticker}_{period}_{interval}.json"

    cached_prices = None

    # Read the local cache if it exists.
    try:
        data = json.loads(cache_file.read_text(encoding="utf-8"))

        if isinstance(data, list) and data:
            cached_prices = data
            age = time.time() - cache_file.stat().st_mtime

            if age < CACHE_TTL_SECONDS:
                return cached_prices, "cache"

    except (OSError, ValueError):
        pass

    # Download fresh data from Yahoo Finance.
    try:
        prices = _download_yahoo_prices(symbol, canonical_ticker, period, interval)

    except Exception:
        logger.exception("Yahoo Finance download failed for %s", symbol)

        if cached_prices is not None:
            return cached_prices, "cache"

        return _load_sample_prices(canonical_ticker), "sample"

    # Save the new data locally.
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(prices), encoding="utf-8")

    except OSError:
        pass

    return prices, "live"
