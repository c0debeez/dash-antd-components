"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ...utils.i18n import normalize_locale

ASYNC_USERS = [
    {
        "login": "afc163",
        "avatar": "https://github.com/afc163.png?size=40",
    },
    {
        "login": "zombieJ",
        "avatar": "https://github.com/zombieJ.png?size=40",
    },
    {
        "login": "yesmeck",
        "avatar": "https://github.com/yesmeck.png?size=40",
    },
    {
        "login": "MadCcc",
        "avatar": "https://github.com/MadCcc.png?size=40",
    },
]


def register_callbacks(app):
    @app.callback(
        Output("mentions-async-control", "options"),
        Input("mentions-async-control", "searchValue"),
        State("mentions-async-control", "searchValue"),
        prevent_initial_call=True,
        running=[(Output("mentions-async-control", "loading"), True, False)],
    )
    def load_mention_users(_, query):
        if not query:
            return []
        time.sleep(0.35)
        query = query.casefold()
        return [
            {
                "value": user["login"],
                "label": dac.Flex(
                    [
                        dac.Avatar(src=user["avatar"], size=20),
                        html.Span(user["login"]),
                    ],
                    align="center",
                    gap="small",
                ),
            }
            for user in ASYNC_USERS
            if query in user["login"].casefold()
        ]

    @app.callback(
        Output("mentions-form-output", "code"),
        prevent_initial_call=True,
        inputs={
            "n_submit": Input("mentions-form", "n_submit"),
            "_": Input("mentions-form", "n_finish_failed"),
            "values": State("mentions-form", "values"),
            "errors": State("mentions-form", "errorFields"),
            "locale": State("locale", "data"),
        },
    )
    def show_mention_form_result(n_submit, _, values, errors, locale):
        english = normalize_locale(locale) == "en-us"
        if ctx.triggered_id == "mentions-form" and n_submit:
            return f"Submitted successfully: {values!r}" if english else f"提交成功：{values!r}"
        return f"Validation failed: {errors!r}" if english else f"校验失败：{errors!r}"

    @app.callback(
        Output("mentions-form-coders", "value"),
        Output("mentions-form-bio", "value"),
        Input("mentions-form-reset", "n_clicks"),
        prevent_initial_call=True,
    )
    def reset_mention_form(_):
        return "", ""

    @app.callback(
        Output("mentions-prefix-control", "options"),
        Input("mentions-prefix-control", "searchValue"),
        State("mentions-prefix-control", "searchPrefix"),
    )
    def update_mention_prefix_options(_, prefix):
        values = {
            "@": ["afc163", "zombieJ", "yesmeck"],
            "#": ["1.0", "2.0", "3.0"],
        }.get(prefix, [])
        return [{"value": value, "label": value} for value in values]

    @app.callback(
        Output("mentions-clear-default", "value"),
        Output("mentions-clear-custom", "value"),
        Output("mentions-clear-rows", "value"),
        prevent_initial_call=True,
        inputs={
            "_": Input("mentions-clear-default", "value"),
            "__": Input("mentions-clear-custom", "value"),
            "___": Input("mentions-clear-rows", "value"),
            "default_value": State("mentions-clear-default", "value"),
            "custom_value": State("mentions-clear-custom", "value"),
            "rows_value": State("mentions-clear-rows", "value"),
        },
    )
    def synchronize_clearable_mentions(_, __, ___, default_value, custom_value, rows_value):
        values = {
            "mentions-clear-default": default_value,
            "mentions-clear-custom": custom_value,
            "mentions-clear-rows": rows_value,
        }
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update, no_update, no_update
        value = values[triggered_id]
        return value, value, value

    @app.callback(
        Output("mentions-state-output", "code"),
        inputs={
            "value": Input("mentions-state-control", "value"),
            "search_value": Input("mentions-state-control", "searchValue"),
            "search_prefix": Input("mentions-state-control", "searchPrefix"),
            "selected_option": Input("mentions-state-control", "selectedOption"),
            "selected_prefix": Input("mentions-state-control", "selectedPrefix"),
            "resize_info": Input("mentions-state-control", "resizeInfo"),
            "n_blur": Input("mentions-state-control", "n_blur"),
            "n_submit": Input("mentions-state-control", "n_submit"),
        },
    )
    def show_mention_state(
        value,
        search_value,
        search_prefix,
        selected_option,
        selected_prefix,
        resize_info,
        n_blur,
        n_submit,
    ):
        return (
            f"value={value!r}\n"
            f"searchValue={search_value!r}\n"
            f"searchPrefix={search_prefix!r}\n"
            f"selectedOption={selected_option!r}\n"
            f"selectedPrefix={selected_prefix!r}\n"
            f"resizeInfo={resize_info!r}\n"
            f"n_blur={n_blur}\n"
            f"n_submit={n_submit}"
        )
