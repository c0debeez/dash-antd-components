"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx, no_update

from ...layouts.feedback.alert.layout import removable_alert
from ...utils.i18n import localize_component


def register_callbacks(app):
    @app.callback(
        Output("alert-smooth-slot", "children"),
        Output("alert-smooth-reopen", "disabled"),
        Input("alert-smooth-notice", "n_after_close", allow_optional=True),
        Input("alert-smooth-reopen", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def restore_alert(closes, clicks, locale):
        if ctx.triggered_id == "alert-smooth-reopen" and clicks:
            notice = removable_alert()
            notice.key = f"alert-{clicks}"
            return localize_component(notice, locale), True
        if closes:
            return None, False
        return no_update, no_update

    @app.callback(
        Output("alert-fallback-message", "hidden"),
        Input("alert-fallback-fail", "n_clicks"),
        Input("alert-fallback-retry", "n_clicks"),
        prevent_initial_call=True,
    )
    def set_error_fallback(_, __):
        return ctx.triggered_id == "alert-fallback-retry"

    @app.callback(
        Output("alert-closable-output", "code"),
        Input("alert-closable", "n_close"),
        Input("alert-closable", "n_after_close"),
    )
    def show_alert_close_state(n_close, n_after_close):
        return f"n_close={n_close}\nn_after_close={n_after_close}"

    @app.callback(
        Output("alert-state-output", "code"),
        Input("alert-state", "n_close"),
        Input("alert-state", "n_after_close"),
    )
    def show_alert_state(n_close, n_after_close):
        return f"n_close={n_close}\nn_after_close={n_after_close}"
