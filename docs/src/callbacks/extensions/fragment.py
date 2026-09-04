"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import uuid

from dash import Input, Output

import dash_antd_components as dac


def register_callbacks(app):
    @app.callback(
        Output("fragment-message-output", "children"),
        Input("fragment-message-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_fragment_message(_):
        return dac.Message("Hello, Ant Design!", type="info", key=str(uuid.uuid4()))

    app.clientside_callback(
        """(checked) => ({ algorithm: checked ? "dark" : "default" })""",
        Output("fragment-theme-provider", "theme"),
        Input("fragment-theme-switch", "checked"),
    )

    app.clientside_callback(
        """(token) => {
            if (!token) {
                return {
                    color: "rgba(0, 0, 0, 0.88)",
                    backgroundColor: "#ffffff",
                    border: "1px solid #d9d9d9",
                    borderRadius: 8,
                    boxShadow: "0 1px 2px 0 rgba(0, 0, 0, 0.03)",
                    padding: 24,
                    marginTop: 16
                };
            }
            return {
                color: token.colorText,
                backgroundColor: token.colorBgContainer,
                border: `1px solid ${token.colorBorder}`,
                borderRadius: token.borderRadiusLG,
                boxShadow: token.boxShadowTertiary,
                padding: token.paddingLG,
                marginTop: token.marginMD
            };
        }""",
        Output("fragment-theme-preview", "style"),
        Input("fragment-theme-token", "token"),
    )
