"""Calculations for MarketPulse.

Every function works on canonical rows: {date, ticker, open, high, low, close, volume}.
Rows must be sorted by date. This file does not know where the prices come from.
"""

import math
import statistics

TRADING_DAYS = 252


def align_series(series):
    """Keep only the dates that exist in every series.

    series is a dictionary: {"NVDA": rows, "MSFT": rows, "SP500": rows}.
    The result has the same shape. Missing dates are removed, never filled.
    """
    if not series:
        return {}

    dates_per_series = [{row["date"] for row in rows} for rows in series.values()]
    common_dates = set.intersection(*dates_per_series)

    aligned = {}
    for name, rows in series.items():
        kept_rows = [row for row in rows if row["date"] in common_dates]
        aligned[name] = sorted(kept_rows, key=lambda row: row["date"])
    return aligned


def calculate_base_100(prices):
    """Rescale the closes so that the first one is 100."""
    if not prices:
        return []

    first_close = prices[0]["close"]
    return [{"date": row["date"], "value": row["close"] / first_close * 100} for row in prices]


def calculate_period_return(prices):
    """Return last close / first close - 1, as a decimal (0.52 means +52%)."""
    if not prices:
        return None
    return prices[-1]["close"] / prices[0]["close"] - 1


def calculate_daily_returns(prices):
    """Return the list of close / previous close - 1."""
    closes = [row["close"] for row in prices]
    return [closes[i] / closes[i - 1] - 1 for i in range(1, len(closes))]


def calculate_volatility(prices):
    """Return the annual volatility: std of the daily returns x sqrt(252)."""
    daily_returns = calculate_daily_returns(prices)
    # A sample standard deviation needs at least two values.
    if len(daily_returns) < 2:
        return None
    return statistics.stdev(daily_returns) * math.sqrt(TRADING_DAYS)


def calculate_sharpe(prices):
    """Return mean / std of the daily returns x sqrt(252), with a risk-free rate of 0."""
    daily_returns = calculate_daily_returns(prices)
    if len(daily_returns) < 2:
        return None

    std = statistics.stdev(daily_returns)
    # We cannot divide by zero. The small margin covers rounding errors.
    if std < 1e-12:
        return None
    return statistics.mean(daily_returns) / std * math.sqrt(TRADING_DAYS)


def calculate_relative_performance(r_instrument, r_benchmark):
    """Return the return of the instrument minus the return of the benchmark."""
    return r_instrument - r_benchmark
