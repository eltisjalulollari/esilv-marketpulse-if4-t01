"""Start the MarketPulse dashboard.

Run it from the project folder with: python -m src.app.main
Then open http://127.0.0.1:8050 in a browser.
"""

from src.app.dashboard import create_app
from src.app.snapshot import build_market_snapshot


def main():
    snapshot = build_market_snapshot()
    app = create_app(snapshot)
    app.run(debug=False)


if __name__ == "__main__":
    main()
