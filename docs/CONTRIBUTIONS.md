# Contributions

Each person wrote their own section.

## Eltisja Lulollari

- Started by setting up the project (issue #1, PR #3): created the folders, added the dependencies, configured Ruff and set up the GitHub Actions CI.
- Worked on the data part (issue #4, PR #9): retrieved prices from Yahoo Finance for NVDA, MSFT and SP500, added a local cache and a CSV fallback.
- Wrote unit tests to check the data retrieval, cache and offline fallback.
- Had some issues with Anaconda and pytest, which I fixed by using python -m pytest. Also fixed Ruff errors after opening my PR.
- Tested the three assets with real data and made sure all 5 local tests and both CI checks passed before merging.
- Reviewed Loric's project scope (PR #8) and Philippe's analytics code (PR #10). Asked Loric to add some missing elements from the project requirements.
- One limitation is that the offline CSV contains only 30 trading days instead of a full year.
- Tested the full project on a clean clone on macOS with Python 3.14.8. Installed the dependencies, passed all 26 tests and Ruff checks, and successfully launched the dashboard with live data using scripts/run.sh.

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
