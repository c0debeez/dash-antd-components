"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    def register_open_callback(tour_id: str, button_id: str):
        @app.callback(
            Output(tour_id, "open"),
            Output(tour_id, "current"),
            Input(button_id, "n_clicks"),
            prevent_initial_call=True,
        )
        def open_tour(_):
            return True, 0

    for tour_id, button_id in (
        ("tour-basic", "tour-basic-start"),
        ("tour-non-modal", "tour-non-modal-start"),
        ("tour-placement", "tour-placement-start"),
        ("tour-mask", "tour-mask-start"),
        ("tour-indicators", "tour-indicators-start"),
        ("tour-actions", "tour-actions-start"),
    ):
        register_open_callback(tour_id, button_id)

    @app.callback(
        Output("tour-gap", "open"),
        Output("tour-gap", "current"),
        Output("tour-gap", "gap"),
        prevent_initial_call=True,
        inputs={
            "n_clicks": Input("tour-gap-start", "n_clicks"),
            "radius": Input("tour-gap-radius", "value"),
            "offset": Input("tour-gap-offset", "value"),
        },
    )
    def update_gap_tour(n_clicks, radius, offset):
        return bool(n_clicks), 0, {"radius": radius, "offset": offset}

    @app.callback(
        Output("tour-semantic-object", "open"),
        Output("tour-semantic-object", "current"),
        Output("tour-semantic-function", "open"),
        Output("tour-semantic-function", "current"),
        Input("tour-semantic-object-start", "n_clicks"),
        Input("tour-semantic-function-start", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_semantic_tour(object_clicks, function_clicks):
        from dash import ctx

        triggered = ctx.triggered_id
        return (
            triggered == "tour-semantic-object-start",
            0,
            triggered == "tour-semantic-function-start",
            0,
        )

    @app.callback(
        Output("tour-state", "open"),
        Output("tour-state", "current"),
        Input("tour-state-start", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_state_tour(_):
        return True, 0

    @app.callback(
        Output("tour-state-output", "code"),
        inputs={
            "opened": Input("tour-state", "open"),
            "current": Input("tour-state", "current"),
            "n_close": Input("tour-state", "n_close"),
            "n_finish": Input("tour-state", "n_finish"),
        },
    )
    def show_tour_state(opened, current, n_close, n_finish):
        return f"open={opened!r}\ncurrent={current!r}\nn_close={n_close or 0}\nn_finish={n_finish or 0}"
