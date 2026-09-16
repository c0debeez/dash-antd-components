from dash import Input, Output, State

from ...layouts.extensions.g6.layout import DATA, scene_case
from ...utils.g6 import localize_g6_data
from ...utils.i18n import localize_component, normalize_locale


def register_callbacks(app):
    app.clientside_callback(
        "(clickData, selectedData) => JSON.stringify({clickData, selectedData}, null, 2)",
        Output("g6-output", "code"),
        Input("g6-events", "clickData"),
        Input("g6-events", "selectedData"),
    )

    @app.callback(
        Output("g6-events", "data"),
        Input("g6-update", "n_clicks"),
        State("usage-locale", "data"),
        prevent_initial_call=True,
    )
    def update_graph(n_clicks, locale):
        if n_clicks % 2 == 0:
            data = DATA
        else:
            visible = {node["id"] for node in DATA["nodes"][:8]}
            data = {
                "nodes": DATA["nodes"][:8],
                "edges": [edge for edge in DATA["edges"] if edge["source"] in visible and edge["target"] in visible],
            }
        return localize_g6_data(data, normalize_locale(locale))

    @app.callback(
        Output("g6-scenario-graph", "data"),
        Output("g6-scenario-graph", "options"),
        Input("g6-scenario-control", "value"),
        State("usage-locale", "data"),
    )
    def update_g6_scenario(value, locale):
        data, options = scene_case(value)
        normalized_locale = normalize_locale(locale)
        return localize_component(localize_g6_data(data, normalized_locale), normalized_locale), localize_component(
            options, normalized_locale
        )
