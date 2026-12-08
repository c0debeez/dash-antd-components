"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx

import dash_antd_components as dac

USER_LIST = ["U", "Lucy", "Tom", "Edward"]

COLOR_LIST = ["#f56a00", "#7265e6", "#ffbf00", "#00a2ae"]

GAP_LIST = [4, 3, 2, 1]


def register_callbacks(app):
    @app.callback(
        Output("avatar-overflow-group", "children"),
        Output("avatar-overflow-group", "max"),
        Input("avatar-overflow-count", "value"),
        Input("avatar-overflow-switch", "checked"),
    )
    def update_avatar_overflow(count, include_overflow):
        total = min(10, max(2, int(count or 4)))
        limit = 2 if include_overflow and total > 3 else 3
        avatars = [dac.Avatar(chr(65 + index), style={"backgroundColor": "#1677ff"}) for index in range(total)]
        return avatars, {"count": limit}

    @app.callback(
        Output("avatar-dynamic", "children"),
        Output("avatar-dynamic", "style"),
        Output("avatar-dynamic", "gap"),
        prevent_initial_call=True,
        inputs={
            "_": Input("avatar-change-user", "n_clicks"),
            "__": Input("avatar-change-gap", "n_clicks"),
            "user": State("avatar-dynamic", "children"),
            "style": State("avatar-dynamic", "style"),
            "gap": State("avatar-dynamic", "gap"),
        },
    )
    def change_avatar(_, __, user, style, gap):
        style = dict(style or {})
        if ctx.triggered_id == "avatar-change-user":
            index = (USER_LIST.index(user) + 1) % len(USER_LIST)
            style["backgroundColor"] = COLOR_LIST[index]
            return USER_LIST[index], style, gap
        index = (GAP_LIST.index(gap) + 1) % len(GAP_LIST)
        return user, style, GAP_LIST[index]

    @app.callback(
        Output("avatar-state-output", "code"),
        Input("avatar-state", "n_clicks"),
        Input("avatar-state", "n_error"),
    )
    def show_avatar_state(n_clicks, n_error):
        return f"n_clicks={n_clicks or 0}\nn_error={n_error or 0}"
