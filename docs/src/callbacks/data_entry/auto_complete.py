"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import MATCH, Input, Output, State, html

import dash_antd_components as dac


def _repeat_options(search_text):
    if not search_text:
        return []
    return [{"value": search_text * repeat} for repeat in range(1, 4)]


def _register_certain_category_callback(app):
    @app.callback(
        Output("auto-complete-certain-input", "value"),
        Input("auto-complete-certain", "selectedValue"),
        prevent_initial_call=True,
    )
    def sync_certain_category_value(selected_value):
        return selected_value


def register_callbacks(app):
    _register_certain_category_callback(app)

    @app.callback(
        Output({"type": "auto-complete-basic", "index": MATCH}, "options"),
        Input({"type": "auto-complete-basic", "index": MATCH}, "searchValue"),
        prevent_initial_call=True,
    )
    def update_basic_options(search_text):
        return _repeat_options(search_text)

    @app.callback(
        Output("auto-complete-email", "options"),
        Input("auto-complete-email", "searchValue"),
        prevent_initial_call=True,
    )
    def update_email_options(value):
        if not value or "@" in value:
            return []
        return [{"label": f"{value}@{domain}", "value": f"{value}@{domain}"} for domain in ("gmail.com", "163.com", "qq.com")]

    @app.callback(
        Output({"type": "auto-complete-custom-input", "index": MATCH}, "options"),
        Input({"type": "auto-complete-custom-input", "index": MATCH}, "searchValue"),
        prevent_initial_call=True,
    )
    def update_custom_input_options(search_text):
        return _repeat_options(search_text)

    @app.callback(
        Output("auto-complete-uncertain", "options"),
        Input("auto-complete-uncertain", "searchValue"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def update_uncertain_options(query, preferences):
        if not query:
            return []
        is_english = (preferences or {}).get("locale") == "en-us"
        return [
            {
                "value": f"{query}{index}",
                "label": dac.Flex(
                    [
                        html.Span(
                            [
                                "Found " if is_english else "在 ",
                                query,
                                " on " if is_english else " 中找到 ",
                                dac.Link(
                                    f"{query}{index}",
                                    href=f"https://s.taobao.com/search?q={query}",
                                    target="_blank",
                                ),
                            ]
                        ),
                        html.Span(f"{100 + index * 23} results" if is_english else f"{100 + index * 23} 条结果"),
                    ],
                    justify="space-between",
                ),
            }
            for index in range(3)
        ]

    for example in ("status", "variant", "clear"):

        @app.callback(
            Output({"type": f"auto-complete-{example}", "index": MATCH}, "options"),
            Input({"type": f"auto-complete-{example}", "index": MATCH}, "searchValue"),
            prevent_initial_call=True,
        )
        def update_repeat_options(search_text):
            return _repeat_options(search_text)

    @app.callback(
        Output("auto-complete-state-output", "code"),
        inputs={
            "value": Input("auto-complete-state", "value"),
            "search_value": Input("auto-complete-state", "searchValue"),
            "selected_value": Input("auto-complete-state", "selectedValue"),
        },
    )
    def show_auto_complete_state(value, search_value, selected_value):
        return f"value={value!r}\nsearchValue={search_value!r}\nselectedValue={selected_value!r}"
