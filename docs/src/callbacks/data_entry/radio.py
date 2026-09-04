"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx

import dash_antd_components as dac


def disabled():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Radio("Disabled", id="radio-disabled-off", checked=False, disabled=True),
                    dac.Radio("Disabled", id="radio-disabled-on", checked=True, disabled=True),
                ],
                gap="small",
            ),
            dac.Button("切换禁用状态", id="radio-toggle-disabled", type="primary"),
        ],
        vertical=True,
        gap="middle",
    )


def _vertical_options(value=1):
    return [
        {"value": 1, "style": {"height": 32, "lineHeight": "32px"}, "label": "Option A"},
        {"value": 2, "style": {"height": 32, "lineHeight": "32px"}, "label": "Option B"},
        {"value": 3, "style": {"height": 32, "lineHeight": "32px"}, "label": "Option C"},
        {
            "value": 4,
            "style": {"height": 32, "lineHeight": "32px"},
            "label": dac.Flex(
                [
                    "More...",
                    *(
                        [
                            dac.Input(
                                variant="filled",
                                placeholder="请输入",
                                style={"width": 120, "marginInlineStart": 12},
                            )
                        ]
                        if value == 4
                        else []
                    ),
                ],
                align="center",
            ),
        },
    ]


def register_callbacks(app):
    @app.callback(
        Output("radio-disabled-off", "disabled"),
        Output("radio-disabled-on", "disabled"),
        Input("radio-toggle-disabled", "n_clicks"),
        State("radio-disabled-off", "disabled"),
        prevent_initial_call=True,
    )
    def toggle_radio_disabled(_, disabled):
        return not disabled, not disabled

    @app.callback(Output("radio-vertical-control", "options"), Input("radio-vertical-control", "value"))
    def show_radio_more_input(value):
        return _vertical_options(value)

    @app.callback(
        Output("radio-object-style", "checked"),
        Output("radio-function-class", "checked"),
        Input("radio-object-style", "checked"),
        Input("radio-function-class", "checked"),
        prevent_initial_call=True,
    )
    def synchronize_semantic_radios(_, __):
        selected = ctx.triggered_id
        return selected == "radio-object-style", selected == "radio-function-class"

    @app.callback(
        Output("radio-state-output", "code"),
        Input("radio-state", "value"),
    )
    def show_radio_state(value):
        return f"value={value!r}"
