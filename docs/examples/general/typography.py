from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

TYPOGRAPHY_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.typography = dacfuncs.typography || {};

dacfuncs.typography.updateText = function (value, options) {
    if (options && options.id && window.dash_clientside) {
        window.dash_clientside.set_props(options.id, { children: value });
    }
};

dacfuncs.typography.requestCopyText = function () {
    return new Promise(function (resolve) {
        window.setTimeout(function () { resolve("Request text"); }, 500);
    });
};

dacfuncs.typography.syncExpanded = function (_event, info, options) {
    if (info && options && options.id && window.dash_clientside) {
        window.dash_clientside.set_props(options.id, { checked: info.expanded });
    }
};"""

EDITABLE_CALLBACK = '''@app.callback(
    Output("typography-editable-output", "children"),
    Input("typography-editable-basic", "children"),
    prevent_initial_call=True,
)
def show_edited_text(value):
    return f"Current text: {value}"'''

ELLIPSIS_CALLBACK = '''app.clientside_callback(
    """function (enabled) {
        const textEllipsis = { tooltip: "I am ellipsis now!" };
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
)'''

CONTROLLED_ELLIPSIS_CALLBACK = '''app.clientside_callback(
    """function (expanded, rows) {
        return {
            rows: rows,
            expandable: "collapsible",
            expanded: expanded,
            onExpand: {
                function: "typography.syncExpanded",
                options: { id: "typography-controlled-switch" }
            }
        };
    }""",
    Output("typography-controlled-paragraph", "ellipsis"),
    Input("typography-controlled-switch", "checked"),
    Input("typography-controlled-rows", "value"),
)'''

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
    return dac.Space(
        [dac.Title(f"h{level}. Ant Design", level=level) for level in range(1, 6)],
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
    return dac.Space(
        [
            dac.Paragraph(
                "This is an editable text.",
                id="typography-editable-basic",
                editable={
                    "onChange": {
                        "function": "typography.updateText",
                        "options": {"id": "typography-editable-basic"},
                    }
                },
            ),
            dac.Text(
                "Current text: This is an editable text.",
                id="typography-editable-output",
                type="secondary",
            ),
            dac.Paragraph(
                "Edit me by clicking the text.",
                id="typography-editable-trigger",
                editable={
                    "triggerType": ["text"],
                    "onChange": {
                        "function": "typography.updateText",
                        "options": {"id": "typography-editable-trigger"},
                    },
                },
            ),
            dac.Title(
                "Custom editable icon, tooltip and maximum length.",
                id="typography-editable-custom",
                level=4,
                editable={
                    "icon": dac.Icon(icon="HighlightOutlined"),
                    "tooltip": "click to edit text",
                    "maxLength": 50,
                    "autoSize": {"maxRows": 2},
                    "onChange": {
                        "function": "typography.updateText",
                        "options": {"id": "typography-editable-custom"},
                    },
                },
            ),
        ],
        vertical=True,
        className="w-full",
    )


def copyable():
    return dac.Space(
        [
            dac.Paragraph("This is a copyable text.", copyable=True),
            dac.Paragraph("Replace copy text.", copyable={"text": "Hello, Ant Design!"}),
            dac.Paragraph(
                "Custom copy icon and tooltips.",
                copyable={
                    "icon": [dac.Icon(icon="SmileOutlined"), dac.Icon(icon="SmileFilled")],
                    "tooltips": ["click here", "you clicked!!"],
                },
            ),
            dac.Paragraph("Hide copy tooltips.", copyable={"tooltips": False}),
            dac.Paragraph(
                "Request copy text.",
                copyable={"text": {"function": "typography.requestCopyText"}},
            ),
            dac.Text("Actions at the start.", copyable=True, actions={"placement": "start"}),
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
            ),
            dac.Paragraph(
                paragraph_text,
                id="typography-ellipsis-expandable",
                ellipsis={"rows": 2, "expandable": True, "symbol": "more"},
            ),
            dac.Text(
                text,
                id="typography-ellipsis-text",
                ellipsis={"tooltip": "I am ellipsis now!"},
                style={"width": 200},
            ),
            dac.Text(
                text,
                id="typography-ellipsis-code",
                code=True,
                ellipsis={"tooltip": "I am ellipsis now!"},
                style={"width": 200},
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
                    "onExpand": {
                        "function": "typography.syncExpanded",
                        "options": {"id": "typography-controlled-switch"},
                    },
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
                            html.Tr(
                                [html.Td("Pro"), html.Td("$9.99/month"), html.Td("100GB Storage, Priority Support")]
                            ),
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
        "通过 editable 配置编辑触发方式，并在浏览器端同步文本。",
        editable,
        javascript=TYPOGRAPHY_JS,
        python_callback=EDITABLE_CALLBACK,
    ),
    DemoSpec(
        "typography-copyable",
        "typography",
        "可复制",
        "通过 copyable 配置复制文本、图标、提示和异步文本。",
        copyable,
        javascript=TYPOGRAPHY_JS,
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
        javascript=TYPOGRAPHY_JS,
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


def register_callbacks(app):
    @app.callback(
        Output("typography-editable-output", "children"),
        Input("typography-editable-basic", "children"),
        prevent_initial_call=True,
    )
    def show_edited_text(value):
        return f"Current text: {value}"

    app.clientside_callback(
        """function (enabled) {
            const textEllipsis = {tooltip: "I am ellipsis now!"};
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
    app.clientside_callback(
        """function (expanded, rows) {
            return {
                rows: rows,
                expandable: "collapsible",
                expanded: expanded,
                onExpand: {
                    function: "typography.syncExpanded",
                    options: {id: "typography-controlled-switch"}
                }
            };
        }""",
        Output("typography-controlled-paragraph", "ellipsis"),
        Input("typography-controlled-switch", "checked"),
        Input("typography-controlled-rows", "value"),
    )
    app.clientside_callback(
        """function (rows) {
            return {rows: rows, expandable: true, suffix: "--William Shakespeare"};
        }""",
        Output("typography-suffix-paragraph", "ellipsis"),
        Input("typography-suffix-rows", "value"),
    )
