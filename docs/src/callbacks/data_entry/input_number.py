"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac


def disabled():
    return dac.Flex(
        [
            dac.InputNumber(
                id="input-number-disabled",
                min=1,
                max=10,
                defaultValue=3,
                disabled=True,
            ),
            dac.Button(
                "切换禁用状态",
                id="input-number-disabled-toggle",
                type="primary",
            ),
        ],
        vertical=True,
        gap="middle",
        align="flex-start",
    )


def register_callbacks(app):
    @app.callback(
        Output("input-number-disabled", "disabled"),
        Input("input-number-disabled-toggle", "n_clicks"),
        State("input-number-disabled", "disabled"),
        prevent_initial_call=True,
    )
    def toggle_input_number_disabled(_, disabled):
        return not disabled

    @app.callback(
        Output("input-number-wheel-output", "code"),
        Input("input-number-wheel", "value"),
        Input("input-number-wheel", "stepInfo"),
    )
    def show_wheel_state(value, step_info):
        return f"value={value!r}\nstepInfo={step_info!r}"

    app.clientside_callback(
        """
        function (start, end, all, preventScroll) {
            var triggered = dash_clientside.callback_context.triggered[0];
            if (!triggered) {
                return dash_clientside.no_update;
            }
            var buttonId = triggered.prop_id.split(".")[0];
            var input = document.querySelector("#input-number-focus input");
            if (!input) {
                return dash_clientside.no_update;
            }
            input.focus({preventScroll: buttonId === "input-number-focus-prevent"});
            var cursor = buttonId.endsWith("-start") ? "start" :
                buttonId.endsWith("-end") ? "end" :
                buttonId.endsWith("-all") ? "all" : null;
            if (cursor && typeof input.setSelectionRange === "function") {
                var length = input.value.length;
                try {
                    input.setSelectionRange(
                        cursor === "end" ? length : 0,
                        cursor === "all" ? length : (cursor === "end" ? length : 0)
                    );
                } catch (_) {}
            }
            var preferences = JSON.parse(localStorage.getItem("usage-preferences") || "null");
            return preferences && preferences.locale === "en-us" ? "Focused" : "已聚焦";
        }
        """,
        Output("input-number-focus-result", "children"),
        Input("input-number-focus-start", "n_clicks"),
        Input("input-number-focus-end", "n_clicks"),
        Input("input-number-focus-all", "n_clicks"),
        Input("input-number-focus-prevent", "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(Output("input-number-keyboard", "keyboard"), Input("input-number-keyboard-toggle", "checked"))
    def toggle_input_number_keyboard(checked):
        return checked

    @app.callback(
        Output("input-number-out-of-range", "value"),
        Input("input-number-out-of-range-reset", "n_clicks"),
        prevent_initial_call=True,
    )
    def reset_out_of_range(_):
        return 99

    @app.callback(
        Output("input-number-state-output", "code"),
        Input("input-number-state", "value"),
        Input("input-number-state", "n_submit"),
        Input("input-number-state", "n_blur"),
        Input("input-number-state", "stepValue"),
        Input("input-number-state", "stepInfo"),
    )
    def show_input_number_state(value, n_submit, n_blur, step_value, step_info):
        return f"value={value!r}\nn_submit={n_submit}\nn_blur={n_blur}\nstepValue={step_value!r}\nstepInfo={step_info!r}"
