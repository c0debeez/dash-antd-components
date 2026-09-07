"""Documentation search callbacks."""

from dash import Input, Output, State, no_update

from ...layouts.app.chrome import _search_items
from ...utils.catalog import PAGES_BY_KEY
from ...utils.i18n import normalize_locale, text


def register_callbacks(app) -> None:
    @app.callback(
        Output("usage-search-results", "items"),
        Output("usage-search-results", "activeKey"),
        Output("usage-search-results", "selectedKeys"),
        Output("usage-search-results-panel", "hidden"),
        Input("usage-search-query", "value"),
        Input("usage-locale", "data"),
    )
    def search_results(value, locale_value):
        locale = normalize_locale(locale_value)
        items = _search_items(app, locale, value or "")
        if not items:
            return (
                [{"key": "__empty", "label": text("search_empty", locale), "disabled": True}],
                "__empty",
                [],
                not bool(value),
            )
        first_key = items[0]["children"][0]["key"]
        return items, first_key, [first_key], not bool(value)

    @app.callback(
        Output("usage-location", "href"),
        Output("usage-search-query", "value"),
        Input("usage-search-results", "n_clicks"),
        State("usage-search-results", "activeKey"),
        prevent_initial_call=True,
    )
    def open_search_result(_, active_key):
        if active_key not in PAGES_BY_KEY:
            return no_update, no_update
        return app.get_relative_path(f"/components/{active_key}"), ""
