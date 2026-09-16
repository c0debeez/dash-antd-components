from dash import Input, Output, State

from ...layouts.extensions.x6.layout import DATA
from ...utils.i18n import localize_component, normalize_locale


def register_callbacks(app):
    app.clientside_callback(
        "(data, selectedData) => JSON.stringify({data, selectedData}, null, 2)",
        Output("x6-output", "code"),
        Input("x6-editor", "data"),
        Input("x6-editor", "selectedData"),
    )

    @app.callback(
        Output("x6-editor", "data"),
        Input("x6-reset", "n_clicks"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def reset_diagram(n_clicks, preferences):
        return localize_component(DATA, normalize_locale(preferences))
