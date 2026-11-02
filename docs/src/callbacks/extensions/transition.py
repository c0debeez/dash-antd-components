from dash import Input, Output, State

from ...layouts.extensions.transition.layout import BUTTON_JS, THEME_JS, VISIBILITY_JS


def register_callbacks(app):
    app.clientside_callback(VISIBILITY_JS, Output("transition-presence", "visible"), Input("transition-visible", "checked"))
    app.clientside_callback(VISIBILITY_JS, Output("transition-collapse", "visible"), Input("transition-expanded", "checked"))
    app.clientside_callback(
        THEME_JS,
        Output("transition-provider", "theme"),
        Input("transition-theme-switch", "n_clicks"),
        State("transition-theme-switch", "clickedChecked"),
        State("transition-provider", "theme"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        "function(theme) { return theme === 'dark'; }",
        Output("transition-theme-switch", "checked"),
        Input("transition-theme-state", "theme"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        BUTTON_JS,
        Output("transition-button-provider", "theme"),
        Input("transition-theme-button", "n_clicks"),
        State("transition-button-provider", "theme"),
        prevent_initial_call=True,
    )
