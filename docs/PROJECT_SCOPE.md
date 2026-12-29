# Project scope

- Repository: https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01
- Group: IF4, group 1
- Team contact: to be confirmed
- Validation of the instruments and the index by the instructor: to be confirmed

## Team and roles

| Member | Main part | Files |
|---|---|---|
| Eltisja Lulollari | Project setup and CI, then the data layer | `.github/workflows/`, `src/data/`, `data/` |
| Loric Lefevre | Project scope, then the app and the dashboard | `docs/PROJECT_SCOPE.md`, `src/app/` |
| Philippe Lopes Figueira | Calculations and tests, then the delivery | `src/analytics/`, `README.md`, `scripts/run.sh` |

Each person writes the tests of their own part. Each task has one issue, one branch and one pull request, reviewed by another member.

## Question

Did NVDA and MSFT do better or worse than the S&P 500 over the last year?

The dashboard is for students or beginner investors who want to compare two well-known stocks with the market. It describes the past, it does not give advice.

## What we compare

| Role | Name in the code | Yahoo symbol | Exchange | Link with the index |
|---|---|---|---|---|
| Instrument | NVDA (Nvidia) | NVDA | NASDAQ | In the S&P 500 |
| Instrument | MSFT (Microsoft) | MSFT | NASDAQ | In the S&P 500 |
| Benchmark | SP500 (S&P 500) | ^GSPC | Index, not traded directly | Reference |

- Period: 1 year
- Frequency: daily
- The Yahoo symbols are only used in `src/data/`. The rest of the code uses `NVDA`, `MSFT` and `SP500`.

## Why these assets

- NVDA and MSFT are two of the largest companies in the S&P 500, both in tech. It makes sense to compare them to the index they belong to.
- They behaved quite differently, so the comparison is interesting: we expect NVDA to be much more volatile than MSFT.
- The S&P 500 is the usual benchmark for large US stocks.
- The three series are free on Yahoo Finance, with daily data.

## Data

- Source: Yahoo Finance through the `yfinance` library, with adjusted prices.
- Each row has the same format: `date`, `ticker`, `open`, `high`, `low`, `close`, `volume`.
- The data is saved in a local cache (`data/cache/`, not in Git) so we do not call Yahoo every time.
- If Yahoo does not answer, the app uses a small sample CSV in `data/sample/`.
- The app always shows where the data comes from: `live`, `cache` or `sample`.

### Closed days and missing dates

- The three series follow the US market calendar, so weekends and US holidays have no row.
- Rows with a missing price are removed when we download the data.
- We only keep the dates that exist for the three series. A missing price is never filled, because an invented price would change the returns and the volatility.
- The dashboard shows how many rows were removed.

## Indicators

For each series, on the common dates:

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

## How to run and test

The full procedure is in the [README](../README.md). In short:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
ruff check .
ruff format --check .
bash scripts/run.sh
```

The CI runs the same checks on every pull request.

## Backlog

The acceptance criteria are in each issue.

| Issue | Task | Developer | Reviewer |
|---|---|---|---|
| [#1](https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01/issues/1) | Project setup and CI | Eltisja | Loric |
| [#2](https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01/issues/2) | Project scope (this document) | Loric | Eltisja |
| [#4](https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01/issues/4) | Data layer: Yahoo, cache and sample CSV | Eltisja | Philippe |
| [#5](https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01/issues/5) | App: snapshot and Dash dashboard | Loric | Philippe |
| [#6](https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01/issues/6) | Analytics: base 100, return, volatility, Sharpe | Philippe | Eltisja |
| [#7](https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01/issues/7) | Delivery: README, run.sh, tags and v1.0.0 | Philippe | Loric |

Order: #1 and #2 first, then #4, #5 and #6 in parallel, then #7 at the end.
