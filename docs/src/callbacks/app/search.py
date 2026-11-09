"""Documentation search callbacks."""

from dash import ClientsideFunction, Input, Output, State


def register_callbacks(app) -> None:
    # Locale callbacks may return no_update at startup; initialize the hint independently.
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="searchShortcut"),
        Output("search-query", "suffix"),
        Input("search-query", "id"),
        State("search-query", "suffix"),
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="searchResults"),
        Output("search-results", "items"),
        Output("search-results", "activeKey"),
        Output("search-results", "selectedKeys"),
        Output("search-results-panel", "hidden"),
        Input("search-query", "value"),
        Input("locale", "data"),
        State("search-results", "items"),
        State("search-results", "activeKey"),
        State("navigation-index", "data"),
        State("sidebar-labels", "data"),
        State("chrome-labels", "data"),
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="openSearchResult"),
        Output("location", "href"),
        Output("search-query", "value"),
        Input("search-results", "n_clicks"),
        State("search-results", "activeKey"),
        State("navigation-index", "data"),
        prevent_initial_call=True,
    )
