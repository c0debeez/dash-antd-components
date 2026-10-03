"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx

import dash_antd_components as dac

from ...layouts.data_entry.checkbox.layout import checkbox_class_names
from ...utils.i18n import localize_component, normalize_locale

PLAIN_OPTIONS = ["Apple", "Pear", "Orange"]


def check_all():
    return dac.Flex(
        [
            dac.Checkbox(
                "全选",
                id="checkbox-check-all",
                checked=False,
                indeterminate=True,
            ),
            dac.Divider(),
            dac.CheckboxGroup(
                id="checkbox-check-all-group",
                options=PLAIN_OPTIONS,
                value=["Apple", "Orange"],
            ),
        ],
        vertical=True,
    )


def disabled():
    return dac.Flex(
        [
            dac.Checkbox("未选中", disabled=True),
            dac.Checkbox("部分选中", disabled=True, indeterminate=True),
            dac.Checkbox("已选中", disabled=True, defaultChecked=True),
        ],
        vertical=True,
        gap="medium",
    )


def register_callbacks(app):
    @app.callback(
        Output("checkbox-python-class", "classNames"),
        Input("checkbox-python-class", "checked"),
    )
    def update_checkbox_class_names(checked):
        return checkbox_class_names(checked)

    @app.callback(
        Output("checkbox-controlled", "checked"),
        Output("checkbox-controlled", "disabled"),
        Output("checkbox-controlled", "children"),
        Output("checkbox-toggle-checked", "children"),
        Output("checkbox-toggle-disabled", "children"),
        prevent_initial_call=True,
        inputs={
            "_": Input("checkbox-controlled", "checked"),
            "__": Input("checkbox-toggle-checked", "n_clicks"),
            "___": Input("checkbox-toggle-disabled", "n_clicks"),
            "checked": State("checkbox-controlled", "checked"),
            "disabled": State("checkbox-controlled", "disabled"),
            "preferences": State("preferences", "data"),
        },
    )
    def update_controlled_checkbox(_, __, ___, checked, disabled, preferences):
        if ctx.triggered_id == "checkbox-toggle-checked":
            checked = not checked
        elif ctx.triggered_id == "checkbox-toggle-disabled":
            disabled = not disabled
        locale = normalize_locale(preferences)
        checked_label = localize_component("已选中" if checked else "未选中", locale)
        disabled_label = localize_component("已禁用" if disabled else "已启用", locale)
        return (
            checked,
            disabled,
            f"{checked_label} - {disabled_label}",
            localize_component("取消选中" if checked else "选中", locale),
            localize_component("启用" if disabled else "禁用", locale),
        )

    @app.callback(
        Output("checkbox-check-all", "checked"),
        Output("checkbox-check-all", "indeterminate"),
        Output("checkbox-check-all-group", "value"),
        prevent_initial_call=True,
        inputs={
            "_": Input("checkbox-check-all", "checked"),
            "__": Input("checkbox-check-all-group", "value"),
            "check_all": State("checkbox-check-all", "checked"),
            "values": State("checkbox-check-all-group", "value"),
        },
    )
    def synchronize_checkboxes(_, __, check_all, values):
        if ctx.triggered_id == "checkbox-check-all":
            values = PLAIN_OPTIONS if check_all else []
        else:
            values = values or []
        return len(values) == len(PLAIN_OPTIONS), 0 < len(values) < len(PLAIN_OPTIONS), values

    @app.callback(
        Output("checkbox-state-output", "code"),
        Input("checkbox-state", "checked"),
        Input("checkbox-state", "n_blur"),
    )
    def show_checkbox_state(checked, n_blur):
        return f"checked={checked!r}\nn_blur={n_blur}"
