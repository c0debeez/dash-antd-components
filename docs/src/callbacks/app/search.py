"""Documentation search callbacks."""

from dash import Input, Output, State, no_update

from ...layouts.app.chrome import search_items
from ...utils.catalog import PAGES_BY_KEY
from ...utils.i18n import normalize_locale, text
from ...utils.locale_patch import localized_patch


def register_callbacks(app) -> None:
    @app.callback(
        Output("search-results", "items"),
        Output("search-results", "activeKey"),
        Output("search-results", "selectedKeys"),
        Output("search-results-panel", "hidden"),
        Input("search-query", "value"),
        Input("locale", "data"),
        State("search-results", "items"),
        State("search-results", "activeKey"),
    )
    def search_results(value, locale_value, previous_items, active_key):
        locale = normalize_locale(locale_value)
        items = search_items(app, locale, value or "")
        if not items:
            empty_items = [{"key": "__empty", "label": text("search_empty", locale), "disabled": True}]
            return (
                localized_patch(previous_items, empty_items),
                "__empty",
                [],
                not bool(value),
            )
        keys = {item["key"] for group in items for item in group["children"]}
        selected_key = active_key if active_key in keys else items[0]["children"][0]["key"]
        return localized_patch(previous_items, items), selected_key, [selected_key], not bool(value)

    @app.callback(
        Output("location", "href"),
        Output("search-query", "value"),
        Input("search-results", "n_clicks"),
        State("search-results", "activeKey"),
        prevent_initial_call=True,
    )
    def open_search_result(_, active_key):
        if active_key not in PAGES_BY_KEY:
            return no_update, no_update
        return app.get_relative_path(f"/components/{active_key}"), ""
