from __future__ import annotations

import json
from typing import Any, Literal, cast

from dash import ALL, MATCH, Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec

TYPOGRAPHY_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.typography = dacfuncs.typography || {};

dacfuncs.typography.requestCopyText = function () {
    return new Promise(function (resolve) {
        window.setTimeout(function () { resolve("Request text"); }, 500);
    });
};"""

EDITABLE_CALLBACK = """@app.callback(
    Output({"type": "typography-editable-item", "index": MATCH}, "children"),
    Output({"type": "typography-editable-item", "index": MATCH}, "ellipsis"),
    Input({"type": "typography-editable-item", "index": MATCH}, "editableText"),
    State({"type": "typography-editable-item", "index": MATCH}, "id"),
    prevent_initial_call=True,
)
def sync_editable_text(value, component_id):
    if component_id["index"] == "suffix":
        value = value or ""
        return value[:-12], {"suffix": value[-12:]}
    return value, no_update


@app.callback(
    Output({"type": "typography-editable-item", "index": "trigger"}, "editable"),
    Input("typography-editable-trigger-control", "value"),
)
def set_edit_trigger(value):
    trigger_types = {
        "icon": ["icon"],
        "text": ["text"],
        "both": ["icon", "text"],
    }
    return {
        "tooltip": "click to edit text",
        "triggerType": trigger_types.get(value, ["icon"]),
    }


@app.callback(
    Output("typography-editable-output", "children"),
    Input({"type": "typography-editable-item", "index": ALL}, "editing"),
    State({"type": "typography-editable-item", "index": ALL}, "id"),
    prevent_initial_call=True,
)
def show_edit_state(editing_values, component_ids):
    component_index = component_ids.index(ctx.triggered_id)
    editing = bool(editing_values[component_index])
    return json.dumps(
        {"action": "start" if editing else "end", "editing": editing},
        ensure_ascii=False,
    )


@app.callback(
    Output("typography-editable-text-output", "children"),
    Input({"type": "typography-editable-item", "index": ALL}, "editableText"),
    State({"type": "typography-editable-item", "index": ALL}, "id"),
    prevent_initial_call=True,
)
def show_editable_text(editable_values, component_ids):
    component_index = component_ids.index(ctx.triggered_id)
    return json.dumps(
        {"editableText": editable_values[component_index]},
        ensure_ascii=False,
    )"""

COPYABLE_CALLBACK = """@app.callback(
    Output("typography-copyable-output", "children"),
    Input("typography-copyable-basic", "n_copy"),
    prevent_initial_call=True,
)
def show_copy_event(n_copy):
    return f"n_copy: {n_copy}"""

ELLIPSIS_CALLBACK = '''app.clientside_callback(
    """function (enabled) {
        const textEllipsis = { tooltip: { title: "I am ellipsis now!", placement: "top" } };
        return enabled
            ? [
                true,
                { rows: 2, expandable: true, symbol: "more" },
                textEllipsis,
                { width: 200 },
                textEllipsis,
                { width: 200 }
            ]
            : [false, false, false, null, false, null];
    }""",
    Output("typography-ellipsis-basic", "ellipsis"),
    Output("typography-ellipsis-expandable", "ellipsis"),
    Output("typography-ellipsis-text", "ellipsis"),
    Output("typography-ellipsis-text", "style"),
    Output("typography-ellipsis-code", "ellipsis"),
    Output("typography-ellipsis-code", "style"),
    Input("typography-ellipsis-switch", "checked"),
)

@app.callback(
    Output("typography-ellipsis-output", "children"),
    Input("typography-ellipsis-basic", "ellipsisVisible"),
    Input("typography-ellipsis-expandable", "ellipsisExpanded"),
    prevent_initial_call=True,
)
def show_ellipsis_state(visible, expanded):
    return json.dumps(
        {
            "ellipsisVisible": bool(visible),
            "ellipsisExpanded": bool(expanded),
        },
        ensure_ascii=False,
    )'''

CONTROLLED_ELLIPSIS_CALLBACK = """@app.callback(
    Output("typography-controlled-paragraph", "ellipsis"),
    Output("typography-controlled-paragraph", "ellipsisExpanded"),
    Output("typography-controlled-switch", "checked"),
    Input("typography-controlled-switch", "checked"),
    Input("typography-controlled-rows", "value"),
    Input("typography-controlled-paragraph", "ellipsisExpanded"),
)
def control_ellipsis(checked, rows, expanded):
    if ctx.triggered_id == "typography-controlled-paragraph":
        checked = bool(expanded)
    expanded = bool(checked)
    return {
        "rows": rows,
        "expandable": "collapsible",
        "expanded": expanded,
    }, expanded, expanded"""

SUFFIX_CALLBACK = '''app.clientside_callback(
    """function (rows) {
        return { rows: rows, expandable: true, suffix: "--William Shakespeare" };
    }""",
    Output("typography-suffix-paragraph", "ellipsis"),
    Input("typography-suffix-rows", "value"),
)'''


LONG_TEXT = (
    "Ant Design, a design language for background applications, is refined by Ant UED Team. "
    "Ant Design, a design language for background applications, is refined by Ant UED Team. "
    "Ant Design, a design language for background applications, is refined by Ant UED Team."
)


def basic():
    return dac.Typography(
        [
            dac.Title("Introduction"),
            dac.Paragraph(
                [
                    "In the process of internal desktop applications development, many different design specs and "
                    "implementations would be involved, which might cause designers and developers difficulties and "
                    "duplication and reduce the efficiency of development.",
                ]
            ),
            dac.Paragraph(
                [
                    "After massive project practice and summaries, Ant Design, a design language for background "
                    "applications, is refined by Ant UED Team, which aims to ",
                    dac.Text("uniform the user interface specs", strong=True),
                    " for internal background projects, lower the unnecessary cost of design differences and "
                    "implementation and liberate the resources of design and front-end development.",
                ]
            ),
            dac.Title("Guidelines and Resources", level=2),
            dac.Paragraph(
                [
                    "We supply a series of design principles, practical patterns and high quality design resources "
                    "(Sketch and Axure), to help people create their product prototypes beautifully and efficiently.",
                ]
            ),
        ]
    )


def title_levels():
    levels: tuple[Literal[1, 2, 3, 4, 5], ...] = (1, 2, 3, 4, 5)
    return dac.Space(
        [dac.Title(f"h{level}. Ant Design", level=level) for level in levels],
        vertical=True,
        size=0,
    )


def text_styles():
    return dac.Space(
        [
            dac.Text("Ant Design (default)"),
            dac.Text("Ant Design (secondary)", type="secondary"),
            dac.Text("Ant Design (success)", type="success"),
            dac.Text("Ant Design (warning)", type="warning"),
            dac.Text("Ant Design (danger)", type="danger"),
            dac.Text("Ant Design (disabled)", disabled=True),
            dac.Text("Ant Design (mark)", mark=True),
            dac.Text("Ant Design (code)", code=True),
            dac.Text("Ant Design (keyboard)", keyboard=True),
            dac.Text("Ant Design (underline)", underline=True),
            dac.Text("Ant Design (delete)", delete=True),
            dac.Text("Ant Design (strong)", strong=True),
            dac.Text("Ant Design (italic)", italic=True),
            dac.Link("Ant Design (Link)", href="https://ant.design", target="_blank"),
        ],
        vertical=True,
        size=8,
    )


def editable():
    suffix_text = "This is a loooooooooooooooooooooooooooooooong editable text with suffix."
    suffix_start, suffix_end = suffix_text[:-12], suffix_text[-12:]

    return dac.Space(
        [
            dac.Paragraph(
                "This is an editable text.",
                id={"type": "typography-editable-item", "index": "basic"},
                editable=True,
                editableText="This is an editable text.",
            ),
            dac.Paragraph(
                suffix_start,
                id={"type": "typography-editable-item", "index": "suffix"},
                editable={"text": suffix_text},
                editableText=suffix_text,
                ellipsis={"suffix": suffix_end},
            ),
            dac.Paragraph(
                "Custom Edit icon and replace tooltip text.",
                id={"type": "typography-editable-item", "index": "custom-icon"},
                editable={
                    "icon": dac.Icon(icon="highlight-outlined"),
                    "tooltip": "click to edit text",
                },
                editableText="Custom Edit icon and replace tooltip text.",
            ),
            html.Div(
                [
                    "Trigger edit with: ",
                    dac.RadioGroup(
                        id="typography-editable-trigger-control",
                        options=[
                            {"label": "icon", "value": "icon"},
                            {"label": "text", "value": "text"},
                            {"label": "both", "value": "both"},
                        ],
                        value="icon",
                    ),
                ],
                style={"display": "flex", "alignItems": "center", "gap": 8},
            ),
            dac.Paragraph(
                "Text or icon as trigger - click to start editing.",
                id={"type": "typography-editable-item", "index": "trigger"},
                editable={
                    "tooltip": "click to edit text",
                    "triggerType": ["icon"],
                },
                editableText="Text or icon as trigger - click to start editing.",
            ),
            dac.Paragraph(
                "Editable text with a custom enter icon in edit field.",
                id={"type": "typography-editable-item", "index": "custom-enter-icon"},
                editable={
                    "icon": dac.Icon(icon="highlight-outlined"),
                    "tooltip": "click to edit text",
                    "enterIcon": dac.Icon(icon="check-outlined"),
                },
                editableText="Editable text with a custom enter icon in edit field.",
            ),
            dac.Paragraph(
                "Editable text with no enter icon in edit field.",
                id={"type": "typography-editable-item", "index": "no-enter-icon"},
                editable={
                    "icon": dac.Icon(icon="highlight-outlined"),
                    "tooltip": "click to edit text",
                    "enterIcon": None,
                },
                editableText="Editable text with no enter icon in edit field.",
            ),
            dac.Paragraph(
                "Hide Edit tooltip.",
                id={"type": "typography-editable-item", "index": "hidden-tooltip"},
                editable={"tooltip": False},
                editableText="Hide Edit tooltip.",
            ),
            dac.Paragraph(
                "This is an editable text with limited length.",
                id={"type": "typography-editable-item", "index": "limited"},
                editable={
                    "maxLength": 50,
                    "autoSize": {"maxRows": 5, "minRows": 3},
                },
                editableText="This is an editable text with limited length.",
            ),
            dac.Title(
                "h1. Ant Design",
                id={"type": "typography-editable-item", "index": "title-1"},
                editable=True,
                editableText="h1. Ant Design",
                level=1,
                style={"margin": 0},
            ),
            dac.Title(
                "h2. Ant Design",
                id={"type": "typography-editable-item", "index": "title-2"},
                editable=True,
                editableText="h2. Ant Design",
                level=2,
                style={"margin": 0},
            ),
            dac.Title(
                "h3. Ant Design",
                id={"type": "typography-editable-item", "index": "title-3"},
                editable=True,
                editableText="h3. Ant Design",
                level=3,
                style={"margin": 0},
            ),
            dac.Title(
                "h4. Ant Design",
                id={"type": "typography-editable-item", "index": "title-4"},
                editable=True,
                editableText="h4. Ant Design",
                level=4,
                style={"margin": 0},
            ),
            dac.Title(
                "h5. Ant Design",
                id={"type": "typography-editable-item", "index": "title-5"},
                editable=True,
                editableText="h5. Ant Design",
                level=5,
                style={"margin": 0},
            ),
            html.Pre(
                "Editable state appears here.",
                id="typography-editable-output",
                style={"margin": "auto 0 0", "textAlign": "left", "whiteSpace": "pre-wrap"},
            ),
            html.Pre(
                "Committed editableText appears here.",
                id="typography-editable-text-output",
                style={"margin": 0, "textAlign": "left", "whiteSpace": "pre-wrap"},
            ),
        ],
        vertical=True,
        className="w-full",
    )


def copyable():
    return dac.Space(
        [
            dac.Paragraph("This is a copyable text.", id="typography-copyable-basic", copyable=True),
            dac.Text("Copy events appear here.", id="typography-copyable-output", type="secondary"),
            dac.Paragraph("Replace copy text.", copyable={"text": "Hello, Ant Design!"}),
            dac.Paragraph(
                "Custom copy icon and tooltips.",
                copyable={
                    "icon": [dac.Icon(icon="smile-outlined"), dac.Icon(icon="smile-filled")],
                    "tooltips": ["click here", "you clicked!!"],
                },
            ),
            dac.Paragraph("Hide copy tooltips.", copyable={"tooltips": False}),
            dac.Paragraph(
                "Request copy text.",
                copyable=cast(
                    dac.Paragraph.Copyable,
                    {"text": {"function": "typography.requestCopyText"}},
                ),
            ),
        ],
        vertical=True,
        className="w-full",
    )


def actions():
    return dac.Space(
        [
            dac.Text(
                "Text actions at the start",
                copyable=True,
                actions={"placement": "start"},
            ),
            dac.Title(
                "Title actions at the start",
                level=4,
                editable=True,
                copyable=True,
                actions={"placement": "start"},
            ),
            dac.Paragraph(
                "Paragraph actions at the end",
                editable=True,
                copyable=True,
                actions={"placement": "end"},
            ),
        ],
        vertical=True,
        className="w-full",
    )


def ellipsis():
    paragraph_text = (
        "Ant Design, a design language for background applications, is refined by Ant UED Team. "
        "Ant Design, a design language for background applications, is refined by Ant UED Team. "
        "Ant Design, a design language for background applications, is refined by Ant UED Team. "
        "Ant Design, a design language for background applications, is refined by Ant UED Team. "
        "Ant Design, a design language for background applications, is refined by Ant UED Team. "
        "Ant Design, a design language for background applications, is refined by Ant UED Team."
    )
    text = "Ant Design, a design language for background applications, is refined by Ant UED Team."
    return dac.Space(
        [
            dac.Switch(id="typography-ellipsis-switch", checked=True),
            dac.Paragraph(
                paragraph_text,
                id="typography-ellipsis-basic",
                ellipsis=True,
                ellipsisVisible=False,
            ),
            dac.Paragraph(
                paragraph_text,
                id="typography-ellipsis-expandable",
                ellipsis={
                    "rows": 2,
                    "expandable": True,
                    "symbol": dac.Text("more", type="secondary"),
                },
                ellipsisExpanded=False,
            ),
            dac.Text(
                text,
                id="typography-ellipsis-text",
                ellipsis={"tooltip": {"title": "I am ellipsis now!", "placement": "top"}},
                style={"width": 200},
            ),
            dac.Text(
                text,
                id="typography-ellipsis-code",
                code=True,
                ellipsis={"tooltip": {"title": "I am ellipsis now!", "placement": "top"}},
                style={"width": 200},
            ),
            html.Pre(
                "Ellipsis state appears here.",
                id="typography-ellipsis-output",
                style={"margin": 0, "textAlign": "left", "whiteSpace": "pre-wrap"},
            ),
        ],
        vertical=True,
        className="w-full",
    )


def ellipsis_controlled():
    text = "Ant Design, a design language for background applications, is refined by Ant UED Team." * 20
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Switch(
                        id="typography-controlled-switch",
                        checked=False,
                        style={"flex": "none"},
                    ),
                    dac.Slider(
                        id="typography-controlled-rows",
                        min=1,
                        max=20,
                        value=2,
                        style={"flex": "auto"},
                    ),
                ],
                gap=16,
                align="center",
            ),
            dac.Paragraph(
                text,
                id="typography-controlled-paragraph",
                ellipsis={
                    "rows": 2,
                    "expandable": "collapsible",
                    "expanded": False,
                },
                copyable=True,
            ),
        ],
        vertical=True,
        gap=16,
    )


def ellipsis_middle():
    return dac.Flex(
        [
            dac.Text(
                "In the middle of the text, the beginning and the end are retained.",
                ellipsis={"suffix": "--Ant Design"},
                style={"maxWidth": 280},
            ),
            dac.Text(
                "A very long file name for an important project document.pdf",
                ellipsis={"suffix": ".pdf"},
                style={"maxWidth": 280},
            ),
        ],
        vertical=True,
        gap="small",
    )


def suffix():
    return dac.Space(
        [
            dac.Slider(id="typography-suffix-rows", min=1, max=10, value=2),
            dac.Paragraph(
                LONG_TEXT,
                id="typography-suffix-paragraph",
                ellipsis={"rows": 2, "expandable": True, "suffix": "--William Shakespeare"},
            ),
        ],
        vertical=True,
        className="w-full",
    )


def table_content():
    return dac.Typography(
        [
            dac.Title("Typography with Table", level=4),
            html.Table(
                [
                    html.Thead(html.Tr([html.Th("Plan"), html.Th("Price"), html.Th("Features")])),
                    html.Tbody(
                        [
                            html.Tr([html.Td("Basic"), html.Td("Free"), html.Td("1GB Storage, Basic Support")]),
                            html.Tr([html.Td("Pro"), html.Td("$9.99/month"), html.Td("100GB Storage, Priority Support")]),
                            html.Tr(
                                [
                                    html.Td("Enterprise"),
                                    html.Td("Contact us"),
                                    html.Td("Unlimited Storage, 24/7 Support"),
                                ]
                            ),
                        ]
                    ),
                ]
            ),
        ]
    )


DEMOS = (
    DemoSpec("typography-basic", "typography", "基础", "文本、标题、段落和链接的组合用法。", basic, wide=True),
    DemoSpec("typography-title", "typography", "标题组件", "展示 h1 到 h5 五个级别的标题。", title_levels),
    DemoSpec("typography-text", "typography", "文本与链接", "展示文本的状态、装饰和链接样式。", text_styles),
    DemoSpec(
        "typography-editable",
        "typography",
        "可编辑",
        "对齐 Ant Design 的可编辑示例，通过 editableText 监听提交文本，并通过 editing 监听开始和结束状态。",
        editable,
        python_callback=EDITABLE_CALLBACK,
    ),
    DemoSpec(
        "typography-copyable",
        "typography",
        "可复制",
        "通过 copyable 配置复制文本、图标、提示和异步文本。",
        copyable,
        python_callback=COPYABLE_CALLBACK,
        javascript=TYPOGRAPHY_JS,
    ),
    DemoSpec(
        "typography-actions",
        "typography",
        "操作栏位置",
        "Text、Title 和 Paragraph 共享 actions 配置，可将复制、编辑和展开操作放在文本开头或末尾。",
        actions,
    ),
    DemoSpec(
        "typography-ellipsis",
        "typography",
        "省略文本",
        "多行段落和固定宽度文本支持省略及提示。",
        ellipsis,
        python_callback=ELLIPSIS_CALLBACK,
    ),
    DemoSpec(
        "typography-ellipsis-controlled",
        "typography",
        "受控省略",
        "通过开关和滑块控制展开状态及省略行数。",
        ellipsis_controlled,
        python_callback=CONTROLLED_ELLIPSIS_CALLBACK,
    ),
    DemoSpec(
        "typography-ellipsis-middle",
        "typography",
        "中间省略",
        "使用 suffix 保留文本末尾的重要信息。",
        ellipsis_middle,
    ),
    DemoSpec(
        "typography-suffix",
        "typography",
        "后缀",
        "多行省略时始终保留指定后缀。",
        suffix,
        python_callback=SUFFIX_CALLBACK,
    ),
    DemoSpec("typography-table", "typography", "表格内使用", "在表格场景中组合排版组件。", table_content, wide=True),
)


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output({"type": "typography-editable-item", "index": MATCH}, "children"),
        Output({"type": "typography-editable-item", "index": MATCH}, "ellipsis"),
        Input({"type": "typography-editable-item", "index": MATCH}, "editableText"),
        State({"type": "typography-editable-item", "index": MATCH}, "id"),
        prevent_initial_call=True,
    )
    def sync_editable_text(value, component_id):
        if component_id["index"] == "suffix":
            value = value or ""
            return value[:-12], {"suffix": value[-12:]}
        return value, no_update

    @app.callback(
        Output({"type": "typography-editable-item", "index": "trigger"}, "editable"),
        Input("typography-editable-trigger-control", "value"),
    )
    def set_edit_trigger(value):
        trigger_types = {
            "icon": ["icon"],
            "text": ["text"],
            "both": ["icon", "text"],
        }
        return {
            "tooltip": "click to edit text",
            "triggerType": trigger_types.get(value, ["icon"]),
        }

    @app.callback(
        Output("typography-editable-output", "children"),
        Input({"type": "typography-editable-item", "index": ALL}, "editing"),
        State({"type": "typography-editable-item", "index": ALL}, "id"),
        prevent_initial_call=True,
    )
    def show_edit_state(editing_values, component_ids):
        ids = cast(list[dict[str, Any]], component_ids)
        component_id = cast(dict[str, Any], ctx.triggered_id)
        component_index = ids.index(component_id)
        editing = bool(editing_values[component_index])
        return json.dumps(
            {"action": "start" if editing else "end", "editing": editing},
            ensure_ascii=False,
        )

    @app.callback(
        Output("typography-editable-text-output", "children"),
        Input({"type": "typography-editable-item", "index": ALL}, "editableText"),
        State({"type": "typography-editable-item", "index": ALL}, "id"),
        prevent_initial_call=True,
    )
    def show_editable_text(editable_values, component_ids):
        ids = cast(list[dict[str, Any]], component_ids)
        component_id = cast(dict[str, Any], ctx.triggered_id)
        component_index = ids.index(component_id)
        return json.dumps(
            {"editableText": editable_values[component_index]},
            ensure_ascii=False,
        )

    @app.callback(
        Output("typography-copyable-output", "children"),
        Input("typography-copyable-basic", "n_copy"),
        prevent_initial_call=True,
    )
    def show_copy_event(n_copy):
        return f"n_copy: {n_copy}"

    app.clientside_callback(
        """function (enabled) {
            const textEllipsis = {tooltip: {title: "I am ellipsis now!", placement: "top"}};
            return enabled
                ? [
                    true,
                    {rows: 2, expandable: true, symbol: "more"},
                    textEllipsis,
                    {width: 200},
                    textEllipsis,
                    {width: 200}
                ]
                : [false, false, false, null, false, null];
        }""",
        Output("typography-ellipsis-basic", "ellipsis"),
        Output("typography-ellipsis-expandable", "ellipsis"),
        Output("typography-ellipsis-text", "ellipsis"),
        Output("typography-ellipsis-text", "style"),
        Output("typography-ellipsis-code", "ellipsis"),
        Output("typography-ellipsis-code", "style"),
        Input("typography-ellipsis-switch", "checked"),
    )

    @app.callback(
        Output("typography-ellipsis-output", "children"),
        Input("typography-ellipsis-basic", "ellipsisVisible"),
        Input("typography-ellipsis-expandable", "ellipsisExpanded"),
        prevent_initial_call=True,
    )
    def show_ellipsis_state(visible, expanded):
        return json.dumps(
            {
                "ellipsisVisible": bool(visible),
                "ellipsisExpanded": bool(expanded),
            },
            ensure_ascii=False,
        )

    @app.callback(
        Output("typography-controlled-paragraph", "ellipsis"),
        Output("typography-controlled-paragraph", "ellipsisExpanded"),
        Output("typography-controlled-switch", "checked"),
        inputs={
            "checked": Input("typography-controlled-switch", "checked"),
            "rows": Input("typography-controlled-rows", "value"),
            "expanded": Input("typography-controlled-paragraph", "ellipsisExpanded"),
        },
    )
    def control_ellipsis(checked, rows, expanded):
        if ctx.triggered_id == "typography-controlled-paragraph":
            checked = bool(expanded)
        expanded = bool(checked)
        return (
            {
                "rows": rows,
                "expandable": "collapsible",
                "expanded": expanded,
            },
            expanded,
            expanded,
        )

    app.clientside_callback(
        """function (rows) {
            return {rows: rows, expandable: true, suffix: "--William Shakespeare"};
        }""",
        Output("typography-suffix-paragraph", "ellipsis"),
        Input("typography-suffix-rows", "value"),
    )
