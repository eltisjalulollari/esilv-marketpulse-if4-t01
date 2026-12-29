# MarketPulse

MarketPulse is a small Python and Dash app. It answers one question: did NVDA and MSFT do better or worse than the S&P 500 over the last year?

Team: Eltisja Lulollari, Loric Lefevre, Philippe Lopes Figueira (IF4 group 1).

The full project scope is in [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

## What the dashboard shows

- A base 100 chart with NVDA, MSFT and SP500, and a filter to choose the lines.
- A table with the return, the annual volatility, the Sharpe ratio and the performance relative to the index.
- The period and the source of the data, with a message when the cache or the sample data is used.

## Dashboard preview

![MarketPulse dashboard](docs/dashboard.png)

## Installation

You need Git and Python 3.12.

```bash
git clone https://github.com/eltisjalulollari/esilv-marketpulse-if4-t01.git
cd esilv-marketpulse-if4-t01
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows with Git Bash, use `python -m venv .venv` and `source .venv/Scripts/activate`.

## Run the app

```bash
bash scripts/run.sh
```

Then open http://127.0.0.1:8050 in a browser. Press Ctrl+C in the terminal to stop the app.

You can also start it without the script: `python -m src.app.main`.

## Run the tests

```bash
pytest -q
ruff check .
ruff format --check .
```

The tests use fake prices, so they work without internet. The CI runs the same commands on every pull request.

## Data source

The daily prices come from Yahoo Finance, through the `yfinance` library. They are adjusted for splits and dividends. The app looks for them in this order:

1. **cache**: the prices saved in `data/cache/`, if they are less than 24 hours old.
2. **live**: Yahoo Finance.
3. **old cache**: if Yahoo Finance does not answer, the prices saved before, even if they are more than 24 hours old.
4. **sample**: if there is no cache at all, the small file `data/sample/prices.csv`.

To force a new download, delete the `data/cache/` folder.

## Project structure

```text
src/data/         download, cache and sample data
src/analytics/    date alignment and indicators
src/app/          snapshot, dashboard and start of the app
tests/            tests of the three parts
data/sample/      sample prices used when Yahoo does not answer
scripts/run.sh    starts the app
docs/             project scope
```

## Versions

After each merge on `main`, a GitHub Action runs the CI again. If it passes, it reads the PR titles and adds a tag: `feat:` gives a new minor version and `fix:` gives a new patch version. The final `v1.0.0` tag is added by hand.

## Limits

- Yahoo Finance is not an official API. It can be slow or return no data.
- The sample file only has 30 trading days, so its indicators are not comparable with a full year.
- `^GSPC` is a price index without dividends, while the prices of NVDA and MSFT include them. This helps the two stocks a little.
- The Sharpe ratio uses a risk-free rate of 0.
- One year is short, so the results depend a lot on the period. They are not investment advice.
