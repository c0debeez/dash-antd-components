"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from typing import Any, cast

from dash import Input, Output, ctx

import dash_antd_components as dac


def register_callbacks(app):
    @app.callback(
        Output("space-base-message", "children"),
        Input("space-base-confirm", "n_confirm"),
        Input("space-base-confirm", "n_cancel"),
        prevent_initial_call=True,
    )
    def show_space_confirmation(n_confirm, n_cancel):
        triggered_props = cast(dict[str, Any], ctx.triggered_prop_ids)
        if "space-base-confirm.n_confirm" in triggered_props:
            return dac.Message(f"已确认，n_confirm: {n_confirm}", type="success", key=f"confirm-{n_confirm}")
        return dac.Message(f"已取消，n_cancel: {n_cancel}", key=f"cancel-{n_cancel}")

    app.clientside_callback(
        """function (size, customSize) {
            const customized = size === "customize";
            return [customized ? customSize : size, customized ? {} : { display: "none" }];
        }""",
        Output("space-size-preview", "size"),
        Output("space-custom-size", "style"),
        Input("space-size-control", "value"),
        Input("space-custom-size", "value"),
    )
