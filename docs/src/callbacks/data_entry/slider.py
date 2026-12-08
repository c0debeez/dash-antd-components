"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx, html

import dash_antd_components as dac


def reverse():
    return dac.Flex(
        [
            dac.Slider(id="slider-reverse-single", defaultValue=30, reverse=True),
            dac.Slider(id="slider-reverse-range", range=True, defaultValue=[20, 50], reverse=True),
            dac.Flex(
                [
                    html.Span("反向："),
                    dac.Switch(id="slider-reverse-switch", size="small", checked=True),
                ],
                align="center",
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
        style={"width": "100%"},
    )


def register_callbacks(app):
    @app.callback(
        Output("slider-basic-single", "disabled"),
        Output("slider-basic-range", "disabled"),
        Input("slider-basic-disabled", "checked"),
    )
    def toggle_slider_disabled(disabled):
        return disabled, disabled

    @app.callback(
        Output("slider-integer", "value"),
        Output("slider-integer-input", "value"),
        Input("slider-integer", "value"),
        Input("slider-integer-input", "value"),
    )
    def synchronize_integer_slider(slider_value, input_value):
        value = input_value if ctx.triggered_id == "slider-integer-input" else slider_value
        return value, value

    @app.callback(
        Output("slider-decimal", "value"),
        Output("slider-decimal-input", "value"),
        Input("slider-decimal", "value"),
        Input("slider-decimal-input", "value"),
    )
    def synchronize_decimal_slider(slider_value, input_value):
        value = input_value if ctx.triggered_id == "slider-decimal-input" else slider_value
        return value, value

    @app.callback(
        Output("slider-icon-low", "style"),
        Output("slider-icon-high", "style"),
        Input("slider-icon-control", "value"),
    )
    def update_slider_icons(value):
        low_color = "var(--ant-color-primary)" if (value or 0) < 10 else "var(--ant-color-text-quaternary)"
        high_color = "var(--ant-color-primary)" if (value or 0) >= 10 else "var(--ant-color-text-quaternary)"
        return {"color": low_color, "fontSize": 18}, {
            "color": high_color,
            "fontSize": 18,
        }

    @app.callback(
        Output("slider-events-output", "code"),
        Input("slider-events", "value"),
        Input("slider-events", "completeValue"),
        Input("slider-events-range", "value"),
        Input("slider-events-range", "completeValue"),
    )
    def show_slider_events(value, complete_value, range_value, range_complete):
        return f"value={value!r}\ncompleteValue={complete_value!r}\nrange={range_value!r}\nrangeComplete={range_complete!r}"

    @app.callback(
        Output("slider-reverse-single", "reverse"),
        Output("slider-reverse-range", "reverse"),
        Input("slider-reverse-switch", "checked"),
    )
    def toggle_slider_reverse(reverse):
        return reverse, reverse

    @app.callback(
        Output("slider-disabled-handles", "disabled"),
        Input("slider-disabled-handles-control", "value"),
    )
    def disable_slider_handles(disabled_indexes):
        disabled = set(disabled_indexes or [])
        return [index in disabled for index in range(3)]
