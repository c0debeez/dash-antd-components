"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
from inspect import getsource

from dash import Input, Output, State, ctx, no_update

from ...utils.i18n import localize_component, normalize_locale

NUMERIC_TOOLTIP_JS = r"""function (value, blur, previous, placeholder) {
    const client = window.dash_clientside;
    const valid = /^-?\d*(?:\.\d*)?$/.test(value ?? '');
    let next = valid ? (value ?? '') : (previous ?? '');
    if (client.callback_context.triggered_prop_ids?.['input-numeric-tooltip.n_blur'] ||
        client.callback_context.triggered?.some(item => item.prop_id === 'input-numeric-tooltip.n_blur')) {
        next = next.replace(/\.$/, '');
        next = /^-?$/.test(next) ? '' : next.replace(/^(-?)0+(?=\d)/, '$1');
    }
    const format = new Intl.NumberFormat(document.documentElement.lang || navigator.language);
    const [integer, fraction] = next.replace(/^-/, '').split('.');
    const decimal = format.formatToParts(0.1).find(part => part.type === 'decimal').value;
    const formatted = (next.startsWith('-') ? '-' : '') +
        (integer ? format.format(BigInt(integer)) : '') +
        (fraction === undefined ? '' : decimal + fraction);
    return [next === value ? client.no_update : next, next, formatted || placeholder];
}"""


def register_numeric_tooltip(app):
    app.clientside_callback(
        NUMERIC_TOOLTIP_JS,
        Output("input-numeric-tooltip", "value"),
        Output("input-numeric-tooltip-accepted", "data"),
        Output("input-numeric-tooltip-popup", "title"),
        Input("input-numeric-tooltip", "value"),
        Input("input-numeric-tooltip", "n_blur"),
        State("input-numeric-tooltip-accepted", "data"),
        State("input-numeric-tooltip", "placeholder"),
    )


TOOLTIP_CALLBACK = (
    f"NUMERIC_TOOLTIP_JS = {NUMERIC_TOOLTIP_JS!r}\n\n" + getsource(register_numeric_tooltip) + "\nregister_numeric_tooltip(app)"
)


def register_callbacks(app):
    register_numeric_tooltip(app)

    @app.callback(
        Output("input-search-output", "code"),
        prevent_initial_call=True,
        inputs={
            "basic_searches": Input("input-search-basic", "searchValue"),
            "clear_searches": Input("input-search-clear", "searchValue"),
            "addon_searches": Input("input-search-addon", "searchValue"),
            "button_searches": Input("input-search-button", "searchValue"),
            "large_searches": Input("input-search-large", "searchValue"),
            "basic_source": State("input-search-basic", "searchSource"),
            "clear_source": State("input-search-clear", "searchSource"),
            "addon_source": State("input-search-addon", "searchSource"),
            "button_source": State("input-search-button", "searchSource"),
            "large_source": State("input-search-large", "searchSource"),
        },
    )
    def show_search_state(
        basic_searches,
        clear_searches,
        addon_searches,
        button_searches,
        large_searches,
        basic_source,
        clear_source,
        addon_source,
        button_source,
        large_source,
    ):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update
        index = {
            "input-search-basic": 0,
            "input-search-clear": 1,
            "input-search-addon": 2,
            "input-search-button": 3,
            "input-search-large": 4,
        }[triggered_id]
        search_value = [basic_searches, clear_searches, addon_searches, button_searches, large_searches][index]
        source = [basic_source, clear_source, addon_source, button_source, large_source][index]
        return f"searchValue={search_value!r}\nsearchSource={source!r}"

    @app.callback(
        Output("input-password-controlled", "visible"),
        Output("input-password-toggle", "children"),
        prevent_initial_call=True,
        inputs={
            "_": Input("input-password-controlled", "visible"),
            "__": Input("input-password-toggle", "n_clicks"),
            "visible": State("input-password-controlled", "visible"),
            "preferences": State("preferences", "data"),
        },
    )
    def control_password_visibility(_, __, visible, preferences):
        if ctx.triggered_id == "input-password-toggle":
            visible = not visible
        locale = normalize_locale(preferences)
        return visible, localize_component("隐藏" if visible else "显示", locale)

    app.clientside_callback(
        """
        function (start, end, all, preventScroll) {
            const target = document.getElementById("input-focus-target");
            if (!target) {
                return dash_clientside.no_update;
            }
            const trigger = dash_clientside.callback_context.triggered_id;
            if (trigger === "input-focus-prevent-scroll") {
                target.focus({preventScroll: true});
                return "prevent-scroll";
            }
            target.focus();
            const cursor = trigger === "input-focus-start"
                ? 0
                : trigger === "input-focus-end"
                    ? target.value.length
                    : null;
            if (cursor !== null) {
                target.setSelectionRange(cursor, cursor);
            } else {
                target.select();
            }
            return trigger;
        }
        """,
        Output("input-focus-target", "data-focus-action"),
        Input("input-focus-start", "n_clicks"),
        Input("input-focus-end", "n_clicks"),
        Input("input-focus-all", "n_clicks"),
        Input("input-focus-prevent-scroll", "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("input-state-output", "code"),
        inputs={
            "value": Input("input-state-basic", "value"),
            "n_submit": Input("input-state-basic", "n_submit"),
            "n_blur": Input("input-state-basic", "n_blur"),
            "otp_value": Input("input-state-otp", "value"),
            "input_values": Input("input-state-otp", "inputValues"),
        },
    )
    def show_input_state(value, n_submit, n_blur, otp_value, input_values):
        return json.dumps(
            {
                "value": value,
                "n_submit": n_submit,
                "n_blur": n_blur,
                "otpValue": otp_value,
                "inputValues": input_values,
            },
            ensure_ascii=False,
            indent=2,
        )
