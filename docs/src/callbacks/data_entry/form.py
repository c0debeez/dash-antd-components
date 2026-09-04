"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json

from dash import ALL, Input, Output, State, ctx, html

import dash_antd_components as dac


def layout():
    return dac.Form(
        [
            dac.FormItem(
                dac.RadioGroup(
                    [
                        dac.RadioButton("水平", value="horizontal"),
                        dac.RadioButton("垂直", value="vertical"),
                        dac.RadioButton("行内", value="inline"),
                    ],
                    id="form-layout-control",
                    value="horizontal",
                ),
                label="表单布局",
                name="layout",
            ),
            dac.FormItem(dac.Input(placeholder="请输入内容"), label="字段 A"),
            dac.FormItem(dac.Input(placeholder="请输入内容"), label="字段 B"),
            dac.FormItem(dac.Button("提交", type="primary")),
        ],
        id="form-layout-demo",
        layout="horizontal",
        initialValues={"layout": "horizontal"},
        style={"maxWidth": 600},
    )


def disabled():
    return dac.Flex(
        [
            dac.Checkbox("禁用表单", id="form-disabled-control", checked=True),
            dac.Form(
                [
                    dac.FormItem(dac.Input(), label="输入框"),
                    dac.FormItem(
                        dac.Select(options=[{"label": "示例", "value": "demo"}]),
                        label="选择器",
                    ),
                    dac.FormItem(dac.DatePicker(), label="日期选择"),
                    dac.FormItem(dac.Switch(), label="开关", valuePropName="checked"),
                    dac.FormItem(dac.Slider(), label="滑动输入"),
                    dac.FormItem(dac.Rate(), label="评分"),
                    dac.FormItem(dac.Button("按钮"), label="按钮"),
                ],
                id="form-disabled-demo",
                disabled=True,
                labelCol={"span": 5},
                wrapperCol={"span": 15},
                style={"maxWidth": 600},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("form-basic-output", "code"),
        inputs={
            "n_submit": Input("form-basic", "n_submit"),
            "n_finish_failed": Input("form-basic", "n_finish_failed"),
            "values": State("form-basic", "values"),
            "error_fields": State("form-basic", "errorFields"),
        },
    )
    def show_form_result(n_submit, n_finish_failed, values, error_fields):
        return json.dumps(
            {
                "n_submit": n_submit,
                "n_finish_failed": n_finish_failed,
                "values": values,
                "errorFields": error_fields,
            },
            ensure_ascii=False,
            indent=2,
        )

    @app.callback(
        Output("form-layout-demo", "layout"),
        Output("form-layout-demo", "style"),
        Input("form-layout-control", "value"),
    )
    def change_form_layout(layout):
        return layout, {"maxWidth": "none" if layout == "inline" else 600}

    @app.callback(Output("form-disabled-demo", "disabled"), Input("form-disabled-control", "checked"))
    def set_form_disabled(disabled):
        return bool(disabled)

    @app.callback(Output("form-variant-demo", "variant"), Input("form-variant-control", "value"))
    def set_form_variant(variant):
        return variant

    @app.callback(Output("form-required-demo", "requiredMark"), Input("form-required-control", "value"))
    def set_required_mark(value):
        return False if value == "hidden" else ("optional" if value == "optional" else True)

    @app.callback(Output("form-size-demo", "size"), Input("form-size-control", "value"))
    def set_form_size(size):
        return size

    @app.callback(
        Output("form-passenger-ids", "data"),
        Output("form-passenger-list", "children"),
        Output("form-passenger-errors", "children"),
        Output("form-passenger-submit", "disabled"),
        prevent_initial_call=True,
        inputs={
            "_": Input("form-passenger-add", "n_clicks"),
            "__": Input({"type": "form-passenger-remove", "index": ALL}, "n_clicks"),
            "passenger_ids": State("form-passenger-ids", "data"),
        },
    )
    def update_passengers(_, __, passenger_ids):
        passenger_ids = list(passenger_ids or [])
        triggered = ctx.triggered_id
        if triggered == "form-passenger-add":
            passenger_ids.append(max(passenger_ids, default=-1) + 1)
        elif isinstance(triggered, dict):
            passenger_ids = [item_id for item_id in passenger_ids if item_id != triggered["index"]]

        rows = [
            html.Div(
                [
                    dac.FormItem(
                        dac.Input(placeholder=f"乘客 {position + 1}"),
                        name=["passengers", f"passenger-{item_id}"],
                        rules=[{"required": True, "whitespace": True, "message": "请输入乘客姓名"}],
                        style={"flex": 1, "marginBottom": 0},
                    ),
                    dac.Button(
                        "删除",
                        id={"type": "form-passenger-remove", "index": item_id},
                        htmlType="button",
                    ),
                ],
                style={"display": "flex", "gap": 8, "marginBottom": 8, "alignItems": "flex-start"},
            )
            for position, item_id in enumerate(passenger_ids)
        ]
        has_enough_passengers = len(passenger_ids) >= 2
        error = "" if has_enough_passengers else "至少需要两位乘客"
        return passenger_ids, rows, error, not has_enough_passengers

    @app.callback(
        Output("form-provider-output", "code"),
        inputs={
            "changes": Input("form-provider-demo", "changedFields"),
            "finishes": Input("form-provider-demo", "finishedForm"),
            "changed_form": State("form-provider-demo", "changedForm"),
            "finished_values": State("form-provider-demo", "finishedValues"),
        },
    )
    def show_provider_event(changes, finishes, changed_form, finished_values):
        return json.dumps(
            {
                "changedFields": changes,
                "changedForm": changed_form,
                "finishedForm": finishes,
                "finishedValues": finished_values,
            },
            ensure_ascii=False,
            indent=2,
        )
