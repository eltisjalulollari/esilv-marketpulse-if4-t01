"""Build the snapshot dictionary read by the dashboard.

This file puts the data layer and the analytics together.
The dashboard only reads the dictionary returned by build_market_snapshot().
"""

from src.analytics.metrics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
    calculate_sharpe,
    calculate_volatility,
)
from src.data.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices

INSTRUMENTS = ["NVDA", "MSFT"]
BENCHMARK = "SP500"
PERIOD_LABELS = {"1y": "1 year"}
INTERVAL_LABELS = {"1d": "Daily"}


def get_main_source(sources):
    """Return the weakest source: sample, then cache, then live."""
    if "sample" in sources:
        return "sample"
    if "cache" in sources:
        return "cache"
    return "live"


def build_market_snapshot(period="1y", interval="1d"):
    """Download the prices, compute the indicators and return the shared dictionary."""
    names = INSTRUMENTS + [BENCHMARK]

    # 1. Get the prices of each asset and remember where they come from.
    series = {}
    sources = {}
    for name in names:
        prices, source = fetch_yahoo_prices(YAHOO_SYMBOLS[name], name, period, interval)
        series[name] = prices
        sources[name] = source

    # 2. Keep only the dates that exist for every asset.
    aligned = align_series(series)
    if not aligned[BENCHMARK]:
        raise ValueError("The assets have no common dates.")

    rows_before = sum(len(rows) for rows in series.values())
    rows_after = sum(len(rows) for rows in aligned.values())

    warnings = []
    if len(set(sources.values())) > 1:
        details = ", ".join(f"{name} {sources[name]}" for name in names)
        warnings.append(f"The assets do not all use the same source: {details}.")

    # The sample file is much shorter than one year, so show its real length.
    source = get_main_source(sources.values())
    lookback = PERIOD_LABELS.get(period, period)
    if source == "sample":
        lookback = f"{len(aligned[BENCHMARK])} trading days"

    # 3. Compute the indicators.
    returns = {name: calculate_period_return(aligned[name]) for name in names}
    relative = {
        name: calculate_relative_performance(returns[name], returns[BENCHMARK])
        for name in INSTRUMENTS
    }

    return {
        "provider": "Yahoo Finance via yfinance",
        "source": source,
        "lookback": lookback,
        "interval": INTERVAL_LABELS.get(interval, interval),
        "start": aligned[BENCHMARK][0]["date"],
        "end": aligned[BENCHMARK][-1]["date"],
        "warnings": warnings,
        "dropped_rows": rows_before - rows_after,
        "instruments": INSTRUMENTS,
        "benchmark": BENCHMARK,
        "base_100": {name: calculate_base_100(aligned[name]) for name in names},
        "returns": returns,
        "volatility": {name: calculate_volatility(aligned[name]) for name in names},
        "sharpe": {name: calculate_sharpe(aligned[name]) for name in names},
        "relative": relative,
    }
