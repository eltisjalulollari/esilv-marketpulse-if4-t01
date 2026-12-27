import yfinance as yf


def fetch_yahoo_prices(
    symbol: str,
    canonical_ticker: str,
    period: str = "1y",
    interval: str = "1d",
) -> tuple[list[dict], str]:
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

    return prices, "live"
