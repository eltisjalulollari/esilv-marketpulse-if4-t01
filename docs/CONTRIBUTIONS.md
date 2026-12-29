# Contributions

Each person wrote their own section.

## Eltisja Lulollari

- Set up the project structure, dependencies, Ruff and GitHub Actions CI (issue #1, PR #3).
- Built the data layer (issue #4, PR #9): Yahoo Finance prices, local cache, offline CSV and unit tests. Fixed a few Python environment and CI issues along the way.
- Reviewed PR #8 (project scope) and PR #10 (analytics). Asked Loric to complete some missing project requirements.
- Tested the project on a clean clone with Python 3.14.8. All 26 tests and Ruff checks passed, and the dashboard ran with live data.
- Period return is calculated as the last price / first price - 1. One limitation is that the offline CSV only covers 30 trading days.

## Loric Lefevre

- Wrote the project scope (docs/PROJECT_SCOPE.md, issue #2, PR #8).
- Built the app part (issue #5, PR #11): src/app/snapshot.py puts the data and the calculations together, src/app/dashboard.py shows the chart, the table and the messages, src/app/main.py starts the app. I also wrote the tests in tests/test_app.py.
- Fixed the cache message after Philippe's review.
- Reviewed PR #3 (setup and CI) and PR #12 (README, run.sh and automatic tags). On PR #12 I asked to run the CI before creating the tag, like in TD13.

## Philippe Lopes Figueira

- Built the analytics part (issue #6, PR #10): src/analytics/metrics.py aligns the dates and computes the base 100, the return, the volatility, the Sharpe ratio and the relative performance. The tests are in tests/test_analytics.py.
- Did the delivery (issue #7, PR #12): README, scripts/run.sh and release.yml, which adds the version tags automatically.
- After Loric's review, changed the release workflow so the tag is only created if the CI passes.
- Reviewed PR #9 (data layer) and PR #11 (dashboard). On PR #11 I noticed that the cache message was wrong when the cache is still fresh.
