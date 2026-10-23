"""Callback-driven Form demos without React-only hooks or render functions."""

from __future__ import annotations

from typing import TypedDict

from dash import dcc, html

import dash_antd_components as dac


class SearchFieldProps(TypedDict, total=False):
    initialValue: str
    id: dict[str, str | int]


def field_watch():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(id="form-watch-username", placeholder="输入用户名"),
                label="用户名",
                name="username",
            ),
            dac.FormItem(dac.Text("尚未输入用户名", id="form-watch-output"), label="当前值"),
        ],
        labelCol={"span": 6},
        wrapperCol={"span": 16},
        style={"maxWidth": 600},
    )


def form_methods():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(id="form-methods-note"),
                label="备注",
                name="note",
                rules=[{"required": True}],
            ),
            dac.FormItem(
                dac.Select(
                    id="form-methods-gender",
                    allowClear=True,
                    options=[
                        {"label": "男", "value": "male"},
                        {"label": "女", "value": "female"},
                        {"label": "其他", "value": "other"},
                    ],
                ),
                label="性别",
                name="gender",
                rules=[{"required": True}],
            ),
            html.Div(id="form-methods-custom"),
            dac.FormItem(
                dac.Space(
                    [
                        dac.Button("提交", type="primary", htmlType="submit"),
                        dac.Button("重置", id="form-methods-reset"),
                        dac.Button("填充表单", id="form-methods-fill", type="link"),
                    ]
                )
            ),
        ],
        id="form-methods-form",
        name="control-hooks",
        labelCol={"span": 8},
        wrapperCol={"span": 16},
        style={"maxWidth": 600},
    )


def dynamic_rule():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="请输入姓名"),
                name="username",
                label="姓名",
                rules=[{"required": True, "message": "请输入姓名"}],
                labelCol={"span": 4},
                wrapperCol={"span": 8},
            ),
            dac.FormItem(
                dac.Input(id="form-dynamic-rule-nickname", placeholder="请输入昵称"),
                id="form-dynamic-rule-item",
                name="nickname",
                label="昵称",
                rules=[{"required": False, "message": "请输入昵称"}],
                labelCol={"span": 4},
                wrapperCol={"span": 8},
            ),
            dac.FormItem(
                dac.Checkbox("昵称为必填项", id="form-dynamic-rule-toggle", checked=False),
                labelCol={"span": 4},
                wrapperCol={"span": 8, "offset": 4},
            ),
            dac.FormItem(
                dac.Button("检查", type="primary", htmlType="submit"),
                labelCol={"span": 4},
                wrapperCol={"span": 8, "offset": 4},
            ),
        ],
        id="form-dynamic-rule-form",
        name="dynamic_rule",
        style={"maxWidth": 600},
    )


def advanced_search():
    fields = []
    for index in range(10):
        select = index % 3 == 1
        field_props: SearchFieldProps = {}
        if select:
            field_props["initialValue"] = "1"
        if index >= 6:
            field_props["id"] = {"type": "form-search-extra-item", "index": index}
        field = dac.FormItem(
            dac.Select(options=[{"value": "1", "label": "long" * 80}, {"value": "2", "label": "222"}])
            if select
            else dac.Input(placeholder="请输入内容"),
            name=f"field-{index}",
            label=f"字段 {index}",
            rules=[{"required": True, "message": "请选择内容！" if select else "请输入内容！"}] if index < 6 else [],
            **field_props,
        )
        fields.append(
            dac.Col(
                field,
                xs=24,
                sm=12,
                lg=8,
                **({"id": {"type": "form-search-extra-col", "index": index}, "style": {"display": "none"}} if index >= 6 else {}),
            )
        )
    return html.Div(
        [
            dcc.Store(id="form-search-messages", data={"input": "请输入内容！", "select": "请选择内容！"}),
            dac.Form(
                [
                    dac.Row(fields, gutter=24),
                    html.Div(
                        dac.Space(
                            [
                                dac.Button("搜索", type="primary", htmlType="submit"),
                                dac.Button("清空", htmlType="reset"),
                                dac.Link(
                                    [dac.Icon(icon="down-outlined", id="form-search-expand-icon"), "展开/收起"],
                                    id="form-search-expand",
                                    style={"fontSize": 12},
                                ),
                            ],
                            size="small",
                        ),
                        style={"textAlign": "end"},
                    ),
                ],
                name="advanced_search",
                style={
                    "maxWidth": "none",
                    "background": "var(--ant-color-fill-alter)",
                    "borderRadius": "var(--ant-border-radius-lg)",
                    "padding": 24,
                },
            ),
            html.Div(
                "搜索结果列表",
                style={
                    "lineHeight": "200px",
                    "textAlign": "center",
                    "background": "var(--ant-color-fill-alter)",
                    "borderRadius": "var(--ant-border-radius-lg)",
                    "marginTop": 16,
                },
            ),
        ],
    )


def form_in_modal():
    return html.Div(
        [
            dac.Button("新建", id="form-modal-open", type="primary"),
            dac.Modal(
                dac.Form(
                    [
                        dac.FormItem(dac.Input(), label="名称", name="name", rules=[{"required": True}]),
                        dac.FormItem(dac.TextAreaInput(), label="描述", name="description"),
                        dac.FormItem(dac.Button("创建", type="primary", htmlType="submit")),
                    ],
                    id="form-modal-form",
                    layout="vertical",
                    preserve=False,
                ),
                id="form-modal-dialog",
                title="新建项目",
                open=False,
                footer=None,
                destroyOnHidden=True,
            ),
        ]
    )
