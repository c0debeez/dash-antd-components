"""Coordinate the main form and the modal's validated submissions."""

import json

from dash import Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

import dash_antd_components as dac


def register_provider_callbacks(app):
    @app.callback(
        Output("form-provider-modal", "open"),
        Output("form-provider-user", "fields"),
        Output("form-provider-basic", "fields"),
        Output("form-provider-users", "data"),
        Output("form-provider-user-list", "children"),
        Input("form-provider-add", "n_clicks"),
        Input("form-provider-modal", "n_cancel"),
        Input("form-provider-user", "n_submit"),
        State("form-provider-user", "values"),
        State("form-provider-users", "data"),
        prevent_initial_call=True,
    )
    def coordinate_users(_add, _cancel, submitted, values, users):
        reset = [{"name": [name], "value": None, "errors": []} for name in ("name", "age")]
        if ctx.triggered_id == "form-provider-add":
            return True, reset, no_update, no_update, no_update
        if ctx.triggered_id == "form-provider-modal":
            return False, reset, no_update, no_update, no_update
        if ctx.triggered_id != "form-provider-user" or not submitted:
            raise PreventUpdate
        if not values or not values.get("name") or values.get("age") is None:
            raise PreventUpdate
        users = [*(users or []), {"name": values["name"], "age": values["age"]}]
        rows = dac.Flex(
            [
                dac.Space(
                    [dac.Avatar(icon=dac.Icon(icon="user-outlined")), f"{user['name']} - {user['age']}"],
                    key=str(index),
                )
                for index, user in enumerate(users)
            ],
            vertical=True,
            gap=8,
        )
        return False, reset, [{"name": ["users"], "value": users}], users, rows

    @app.callback(
        Output("form-provider-output", "code"),
        Input("form-provider-basic", "n_submit"),
        State("form-provider-basic", "values"),
        prevent_initial_call=True,
    )
    def submit_group(submitted, values):
        if not submitted:
            raise PreventUpdate
        return json.dumps(values, ensure_ascii=False, indent=2)
