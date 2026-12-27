# Project scope

## Question

Did NVDA and MSFT do better or worse than the S&P 500 over the last year?

## What we compare

| Role | Name in the code | Yahoo symbol |
|---|---|---|
| Instrument | NVDA (Nvidia) | NVDA |
| Instrument | MSFT (Microsoft) | MSFT |
| Benchmark | SP500 (S&P 500) | ^GSPC |

- Period: 1 year
- Frequency: daily
- The Yahoo symbols are only used in `src/data/`. The rest of the code uses `NVDA`, `MSFT` and `SP500`.

## Data

- Source: Yahoo Finance through the `yfinance` library, with adjusted prices.
- Each row has the same format: `date`, `ticker`, `open`, `high`, `low`, `close`, `volume`.
- The data is saved in a local cache (`data/cache/`, not in Git) so we do not call Yahoo every time.
- If Yahoo does not answer, the app uses a small sample CSV in `data/sample/`.
- The app always shows where the data comes from: `live`, `cache` or `sample`.

## Indicators

We only keep the dates that exist for the three series. Then, for each series:

- Base 100: `close / first close * 100`. All lines start at 100, so we can compare them on one chart.
- Return over the period: `last close / first close - 1`.
- Annual volatility: standard deviation of the daily returns, times `sqrt(252)`.
- Sharpe ratio: mean of the daily returns divided by their standard deviation, times `sqrt(252)`. We use a risk-free rate of 0.
- Relative performance: return of the instrument minus return of the S&P 500.

## Dashboard

- One chart with the three lines in base 100.
- A table with the return, the volatility, the Sharpe ratio and the relative performance.
- A filter to choose which lines are shown.
- The data source and the period.
- A message if something went wrong, for example if the sample data is used.

The dashboard only reads the result of `build_market_snapshot()`. It does not call Yahoo and does not compute anything.

## Out of scope

- Live Bloomberg data.
- Intraday data.
- Buy or sell advice.

## Limits

- `^GSPC` is a price index, so it does not include dividends. The adjusted prices of NVDA and MSFT do include them. This makes the comparison a bit better for the two stocks.
- Yahoo is not an official API. It can be slow or return no data.
- The Sharpe ratio uses a risk-free rate of 0, which is a simplification.
- One year of data is short, so the results depend a lot on the period.
