"""Dash dashboard for MarketPulse.

The dashboard only reads the snapshot dictionary built by build_market_snapshot().
It does not call Yahoo Finance and does not compute any indicator.
"""

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

PAGE_STYLE = {"fontFamily": "Arial", "maxWidth": "1000px", "margin": "auto", "padding": "20px"}
TABLE_STYLE = {"borderCollapse": "collapse", "marginTop": "20px"}
CELL_STYLE = {"border": "1px solid #cccccc", "padding": "6px 12px", "textAlign": "center"}
MESSAGE_STYLE = {"color": "#b35900"}


def get_names(snapshot):
    """Return the instruments, then the benchmark at the end."""
    return snapshot["instruments"] + [snapshot["benchmark"]]


def format_percent(value):
    """Turn 0.52 into '52.0%'. Return '-' when there is no value."""
    if value is None:
        return "-"
    return f"{value:.1%}"


def format_number(value):
    """Turn 1.384 into '1.38'. Return '-' when there is no value."""
    if value is None:
        return "-"
    return f"{value:.2f}"


def make_figure(snapshot, selected):
    """Build the base 100 chart with only the selected lines."""
    figure = go.Figure()
    for name in get_names(snapshot):
        if name not in selected:
            continue
        points = snapshot["base_100"][name]
        dates = [point["date"] for point in points]
        values = [point["value"] for point in points]
        figure.add_trace(go.Scatter(x=dates, y=values, mode="lines", name=name))
    figure.update_layout(
        title="Base 100 comparison",
        xaxis_title="Date",
        yaxis_title="Value (base 100)",
    )
    return figure


def make_table_rows(snapshot):
    """Build one row per asset with the four indicators."""
    rows = []
    for name in get_names(snapshot):
        rows.append(
            {
                "Asset": name,
                "Return": format_percent(snapshot["returns"][name]),
                "Volatility": format_percent(snapshot["volatility"][name]),
                "Sharpe": format_number(snapshot["sharpe"][name]),
                # The benchmark has no relative performance against itself.
                "Relative to index": format_percent(snapshot["relative"].get(name)),
            }
        )
    return rows


def make_table(rows):
    """Turn the rows into a simple HTML table."""
    columns = list(rows[0].keys())
    header = html.Tr([html.Th(column, style=CELL_STYLE) for column in columns])
    body = [html.Tr([html.Td(row[column], style=CELL_STYLE) for column in columns]) for row in rows]
    return html.Table([html.Thead(header), html.Tbody(body)], style=TABLE_STYLE)


def make_messages(snapshot):
    """List the messages to show to the user."""
    messages = list(snapshot["warnings"])
    if snapshot["source"] == "cache":
        messages.append("The data comes from the local cache, saved in data/cache.")
    if snapshot["source"] == "sample":
        messages.append("Yahoo Finance did not answer, the sample data is used.")
    if snapshot["dropped_rows"] > 0:
        messages.append(f"{snapshot['dropped_rows']} rows were removed to keep common dates only.")
    return messages


def make_info(snapshot):
    """Write the data source and the period in one line."""
    return (
        f"Source: {snapshot['provider']} ({snapshot['source']}) | "
        f"Period: {snapshot['start']} to {snapshot['end']} | "
        f"{snapshot['lookback']}, {snapshot['interval']}"
    )


def create_app(snapshot):
    """Create the Dash app from a snapshot."""
    app = Dash(__name__)
    app.title = "MarketPulse"
    names = get_names(snapshot)

    app.layout = html.Div(
        [
            html.H1("MarketPulse"),
            html.P(
                f"{' and '.join(snapshot['instruments'])} compared with {snapshot['benchmark']}"
            ),
            html.P(make_info(snapshot)),
            html.Div(
                [html.P(message, style=MESSAGE_STYLE) for message in make_messages(snapshot)],
                id="messages",
            ),
            dcc.Checklist(
                id="asset-filter",
                options=names,
                value=names,
                inline=True,
                labelStyle={"marginRight": "15px"},
            ),
            dcc.Graph(id="price-chart"),
            make_table(make_table_rows(snapshot)),
        ],
        style=PAGE_STYLE,
    )

    @app.callback(Output("price-chart", "figure"), Input("asset-filter", "value"))
    def update_chart(selected):
        return make_figure(snapshot, selected)

    return app
