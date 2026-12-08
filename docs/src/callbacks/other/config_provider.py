"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

from ...layouts.other.config_provider.layout import register_feedback_context


def register_callbacks(app):
    register_feedback_context(app)

    app.callback(
        Output("config-provider-locale", "locale"),
        Input("config-provider-locale-control", "value"),
    )(lambda value: value)

    app.callback(
        Output("config-provider-locale-confirm", "open"),
        Input("config-provider-locale-open", "n_clicks"),
        prevent_initial_call=True,
    )(lambda _: True)

    @app.callback(
        Output("config-provider-direction", "direction"),
        Output("config-provider-direction-cascader", "placement"),
        Input("config-provider-direction-control", "value"),
    )
    def change_direction(direction):
        return direction, "bottomRight" if direction == "rtl" else "bottomLeft"

    @app.callback(
        Output("config-provider-size", "componentSize"),
        Output("config-provider-size", "componentDisabled"),
        Input("config-provider-size-control", "value"),
        Input("config-provider-disabled-control", "value"),
    )
    def change_component_config(size, disabled):
        return size, disabled

    @app.callback(
        Output("config-provider-theme", "theme"),
        inputs={
            "color_primary": Input("config-provider-primary-color", "value"),
            "border_radius": Input("config-provider-border-radius", "value"),
            "button_color": Input("config-provider-button-color", "value"),
            "button_algorithm": Input("config-provider-button-algorithm", "value"),
        },
    )
    def change_theme(color_primary, border_radius, button_color, button_algorithm):
        return {
            "token": {
                "colorPrimary": color_primary or "#1677ff",
                "borderRadius": border_radius if border_radius is not None else 6,
            },
            "components": {
                "Button": {
                    "colorPrimary": button_color or "#00b96b",
                    "algorithm": bool(button_algorithm),
                }
            },
        }

    @app.callback(
        Output("config-provider-theme-token-state", "tokenKeys"),
        Input("config-provider-theme-token-keys", "value"),
    )
    def select_theme_tokens(token_keys):
        return token_keys or []

    @app.callback(
        Output("config-provider-theme-token-output", "code"),
        Input("config-provider-theme-token-state", "token"),
    )
    def show_theme_tokens(token):
        token = token or {}
        return "\n".join(f"{key}: {token[key]}" for key in sorted(token)) or "{}"
