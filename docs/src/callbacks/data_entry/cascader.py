"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import Input, Output, State, no_update

from ...utils.i18n import localize_component, normalize_locale


def register_lazy_callback(app):
    @app.callback(
        Output("cascader-lazy", "options"),
        Output("cascader-lazy-output", "children"),
        prevent_initial_call=True,
        inputs={
            "selected_options": Input("cascader-lazy", "loadedOptions"),
            "loadedNode": State("cascader-lazy", "loadedOptions"),
            "options": State("cascader-lazy", "options"),
            "locale": State("locale", "data"),
        },
    )
    def load_cascader_options(selected_options, loadedNode, options, locale):
        if not selected_options:
            return no_update, no_update
        target = selected_options[-1]
        if target.get("isLeaf") or target.get("children"):
            return no_update, no_update
        time.sleep(0.5)
        target_value = target.get("value")
        updated = [dict(option) for option in options]
        english = normalize_locale(locale) == "en-us"
        for option in updated:
            if option.get("value") == target_value:
                option["children"] = [
                    {
                        "label": f"{option['label']} Dynamic option 1" if english else f"{option['label']} 动态选项 1",
                        "value": "dynamic1",
                    },
                    {
                        "label": f"{option['label']} Dynamic option 2" if english else f"{option['label']} 动态选项 2",
                        "value": "dynamic2",
                    },
                ]
        message = (
            f"Loaded {target.get('label')}, {loadedNode} times"
            if english
            else f"已加载 {target.get('label')}，累计加载 {loadedNode} 次"
        )
        return updated, message


def register_callbacks(app):
    register_lazy_callback(app)

    @app.callback(
        Output("cascader-custom-trigger-text", "children"),
        Input("cascader-custom-trigger", "selectedOptions"),
        State("locale", "data"),
    )
    def update_custom_trigger(selected_options, locale):
        if not selected_options:
            return localize_component("未选择", locale)
        return ", ".join(str(localize_component(option.get("label", ""), locale)) for option in selected_options)

    @app.callback(Output("cascader-placement", "placement"), Input("cascader-placement-control", "value"))
    def update_cascader_placement(value):
        return value

    @app.callback(
        Output("cascader-panel-single", "disabled"),
        Output("cascader-panel-multiple", "disabled"),
        Input("cascader-panel-disabled", "checked"),
    )
    def update_cascader_panel_disabled(disabled):
        return disabled, disabled

    @app.callback(
        Output("cascader-state-output", "code"),
        inputs={
            "value": Input("cascader-state", "value"),
            "selected_options": Input("cascader-state", "selectedOptions"),
            "search_value": Input("cascader-state", "searchValue"),
            "open_": Input("cascader-state", "open"),
        },
    )
    def show_cascader_state(value, selected_options, search_value, open_):
        return f"value={value!r}\nselectedOptions={selected_options!r}\nsearchValue={search_value!r}\nopen={open_!r}"
