"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import ALL, Input, Output, State, ctx, no_update

from ...utils.i18n import normalize_locale

OPEN_JS = """
function (nClicks) {
    return nClicks ? true : dash_clientside.no_update;
}
"""


def register_callbacks(app):
    register_open_and_resize_callbacks(app)
    register_loading_and_profile_callbacks(app)
    register_button_and_state_callbacks(app)


def register_open_and_resize_callbacks(app):
    open_pairs = [
        ("drawer-basic-open", "drawer-basic"),
        ("drawer-placement-open", "drawer-placement"),
        ("drawer-resizable-open", "drawer-resizable"),
        ("drawer-current-open", "drawer-current"),
        ("drawer-parent-open", "drawer-parent"),
        ("drawer-child-open", "drawer-child"),
        ("drawer-mask-blur-open", "drawer-mask-blur"),
        ("drawer-mask-dimmed-open", "drawer-mask-dimmed"),
        ("drawer-mask-none-open", "drawer-mask-none"),
        ("drawer-closable-open", "drawer-closable"),
        ("drawer-style-open", "drawer-style"),
        ("drawer-style-fn-open", "drawer-style-fn"),
        ("drawer-state-open", "drawer-state"),
    ]
    for button_id, drawer_id in open_pairs:
        app.clientside_callback(
            OPEN_JS,
            Output(drawer_id, "open"),
            Input(button_id, "n_clicks"),
            prevent_initial_call=True,
        )

    @app.callback(Output("drawer-placement", "placement"), Input("drawer-placement-control", "value"))
    def update_drawer_placement(value):
        return value

    @app.callback(Output("drawer-resizable", "placement"), Input("drawer-resizable-placement", "value"))
    def update_resizable_drawer_placement(value):
        return value

    @app.callback(
        Output("drawer-resizable-output", "code"),
        Output("drawer-resizable-inner", "code"),
        inputs={
            "size": Input("drawer-resizable", "drawerSize"),
            "starts": Input("drawer-resizable", "n_resize_start"),
            "ends": Input("drawer-resizable", "n_resize_end"),
            "locale": State("locale", "data"),
        },
    )
    def show_resize_state(size, starts, ends, locale):
        text = f"drawerSize={size!r}\nn_resize_start={starts}\nn_resize_end={ends}"
        status = f"Current size: {size!r}" if normalize_locale(locale) == "en-us" else f"当前尺寸：{size!r}"
        return text, status


def register_loading_and_profile_callbacks(app):
    @app.callback(
        Output("drawer-loading", "open"),
        Output("drawer-loading", "loading"),
        Output("drawer-loading-timer", "disabled"),
        Output("drawer-loading-timer", "n_intervals"),
        Input("drawer-loading-open", "n_clicks"),
        Input("drawer-loading-reload", "n_clicks"),
        Input("drawer-loading", "n_close"),
        Input("drawer-loading-timer", "n_intervals"),
        prevent_initial_call=True,
    )
    def update_drawer_loading(_, reloads, __, ticks):
        if ctx.triggered_id == "drawer-loading-open":
            return True, True, False, 0
        if ctx.triggered_id == "drawer-loading-reload" and reloads:
            return no_update, True, False, 0
        if ctx.triggered_id == "drawer-loading-timer" and ticks:
            return no_update, False, True, no_update
        if ctx.triggered_id == "drawer-loading":
            return False, False, True, 0
        return (no_update,) * 4

    @app.callback(
        Output("drawer-profile", "open"),
        Output("drawer-profile-name", "children"),
        Input({"type": "drawer-profile-open", "name": ALL}, "n_clicks"),
        prevent_initial_call=True,
    )
    def open_profile(clicks):
        if not any(clicks) or not isinstance(ctx.triggered_id, dict):
            return no_update, no_update
        return True, ctx.triggered_id["name"]


def register_button_and_state_callbacks(app):
    @app.callback(
        Output("drawer-size", "open"),
        Input("drawer-size-open", "n_clicks"),
        Input("drawer-size-cancel", "n_clicks"),
        Input("drawer-size-ok", "n_clicks"),
        prevent_initial_call=True,
    )
    def control_size_drawer(open_clicks, cancel_clicks, ok_clicks):
        if not ctx.triggered[0]["value"]:
            return no_update
        return ctx.triggered_id == "drawer-size-open"

    @app.callback(
        Output("drawer-extra", "open"),
        prevent_initial_call=True,
        inputs={
            "_open": Input("drawer-extra-open", "n_clicks"),
            "_cancel": Input("drawer-extra-cancel", "n_clicks"),
            "_ok": Input("drawer-extra-ok", "n_clicks"),
        },
    )
    def control_extra_drawer(_open, _cancel, _ok):
        return ctx.triggered_id == "drawer-extra-open"

    @app.callback(
        Output("drawer-form", "open"),
        prevent_initial_call=True,
        inputs={
            "_open": Input("drawer-form-open", "n_clicks"),
            "_cancel": Input("drawer-form-cancel", "n_clicks"),
            "_submit": Input("drawer-form-submit", "n_clicks"),
        },
    )
    def control_form_drawer(_open, _cancel, _submit):
        return ctx.triggered_id == "drawer-form-open"

    @app.callback(Output("drawer-size", "size"), Input("drawer-size-control", "value"))
    def update_drawer_size(value):
        return value

    @app.callback(
        Output("drawer-state-output", "code"),
        inputs={
            "opened": Input("drawer-state", "open"),
            "closes": Input("drawer-state", "n_close"),
            "size": Input("drawer-state", "drawerSize"),
            "ends": Input("drawer-state", "n_resize_end"),
        },
    )
    def show_drawer_state(opened, closes, size, ends):
        return f"open={opened!r}\nn_close={closes}\ndrawerSize={size!r}\nn_resize_end={ends}"
