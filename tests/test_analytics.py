import math

import pytest

from src.analytics.metrics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
    calculate_sharpe,
    calculate_volatility,
)


def make_prices(closes, ticker="NVDA"):
    """Build simple rows, one per day, from a list of closes."""
    return [
        {"date": f"2026-01-{day:02d}", "ticker": ticker, "close": close}
        for day, close in enumerate(closes, start=1)
    ]


def test_align_series_keeps_only_common_dates():
    nvda = make_prices([100.0, 110.0, 120.0], "NVDA")
    msft = make_prices([200.0, 210.0, 220.0], "MSFT")
    sp500 = make_prices([50.0, 51.0, 52.0], "SP500")
    del msft[1]  # MSFT has no price on 2026-01-02

    aligned = align_series({"NVDA": nvda, "MSFT": msft, "SP500": sp500})

    for rows in aligned.values():
        assert [row["date"] for row in rows] == ["2026-01-01", "2026-01-03"]
    # The prices are the original ones, nothing is invented.
    assert [row["close"] for row in aligned["NVDA"]] == [100.0, 120.0]


def test_align_series_without_common_date():
    nvda = make_prices([100.0, 110.0])
    aligned = align_series({"NVDA": nvda[:1], "MSFT": nvda[1:]})
    assert aligned == {"NVDA": [], "MSFT": []}


def test_base_100():
    result = calculate_base_100(make_prices([50.0, 55.0, 45.0]))
    assert result[0] == {"date": "2026-01-01", "value": 100.0}
    assert [point["value"] for point in result] == pytest.approx([100.0, 110.0, 90.0])


def test_period_return():
    assert calculate_period_return(make_prices([100.0, 80.0, 152.0])) == pytest.approx(0.52)


def test_volatility():
    # Daily returns: +10% then -10%. Mean = 0, sample std = sqrt(0.02).
    prices = make_prices([100.0, 110.0, 99.0])
    assert calculate_volatility(prices) == pytest.approx(math.sqrt(0.02) * math.sqrt(252))


def test_sharpe():
    # Daily returns: +10% then +20%. Mean = 0.15, sample std = sqrt(0.005).
    prices = make_prices([100.0, 110.0, 132.0])
    assert calculate_sharpe(prices) == pytest.approx(0.15 / math.sqrt(0.005) * math.sqrt(252))


def test_sharpe_when_std_is_zero():
    assert calculate_sharpe(make_prices([100.0, 100.0, 100.0])) is None


def test_not_enough_prices():
    assert calculate_base_100([]) == []
    assert calculate_period_return([]) is None
    assert calculate_volatility(make_prices([100.0, 110.0])) is None
    assert calculate_sharpe(make_prices([100.0, 110.0])) is None


def test_relative_performance():
    assert calculate_relative_performance(0.52, 0.21) == pytest.approx(0.31)
