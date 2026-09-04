from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

DIVIDER_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.divider = dacfuncs.divider || {};

dacfuncs.divider.classNames = function (info) {
    if (info && info.props && info.props.titlePlacement === "start") {
        return {
            root: "divider-function-root",
            rail: "!border-blue-500",
            content: "text-blue-600"
        };
    }
    return {
        root: "divider-function-root",
        rail: "!border-slate-400",
        content: "text-slate-600"
    };
};

dacfuncs.divider.styles = function (info) {
    if (info && info.props && info.props.size === "small") {
        return {
            root: { opacity: 0.6, cursor: "default" },
            rail: { borderColor: "#1677ff" },
            content: { color: "#1677ff" }
        };
    }
    return {
        root: { backgroundColor: "#fafafa" },
        rail: { borderColor: "#d9d9d9" },
        content: { color: "#595959" }
    };
};"""


def horizontal():
    text = (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed nonne merninisti licere mihi ista "
        "probare, quae sunt a te dicta? Refert tamen, quo modo."
    )
    return html.Div([html.P(text), dac.Divider(), html.P(text), dac.Divider(dashed=True), html.P(text)])


def with_text():
    text = (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed nonne merninisti licere mihi ista "
        "probare, quae sunt a te dicta? Refert tamen, quo modo."
    )
    return html.Div(
        [
            html.P(text),
            dac.Divider("Text"),
            html.P(text),
            dac.Divider("Left Text", titlePlacement="start"),
            html.P(text),
            dac.Divider("Right Text", titlePlacement="end"),
            html.P(text),
            dac.Divider("Left Text margin with 0", titlePlacement="start", styles={"content": {"margin": 0}}),
            html.P(text),
            dac.Divider(
                "Right Text margin with 50px",
                titlePlacement="end",
                styles={"content": {"margin": "0 50px"}},
            ),
            html.P(text),
        ]
    )


def size():
    text = (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed nonne merninisti licere mihi ista "
        "probare, quae sunt a te dicta? Refert tamen, quo modo."
    )
    return html.Div(
        [
            html.P(text),
            dac.Divider(size="small"),
            html.P(text),
            dac.Divider(size="medium"),
            html.P(text),
            dac.Divider(size="large"),
            html.P(text),
        ]
    )


def plain():
    text = (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed nonne merninisti licere mihi ista "
        "probare, quae sunt a te dicta? Refert tamen, quo modo."
    )
    return html.Div(
        [
            html.P(text),
            dac.Divider("Text", plain=True),
            html.P(text),
            dac.Divider("Left Text", titlePlacement="start", plain=True),
            html.P(text),
            dac.Divider("Right Text", titlePlacement="end", plain=True),
            html.P(text),
        ]
    )


def vertical():
    return html.Div(
        [
            "Text",
            dac.Divider(orientation="vertical"),
            dac.Link("Link", href="#"),
            dac.Divider(vertical=True),
            dac.Link("Link", href="#"),
        ]
    )


def customize_style():
    return html.Div(
        [
            dac.Divider(style={"borderWidth": 2, "borderColor": "#7cb305"}),
            dac.Divider(style={"borderColor": "#7cb305"}, dashed=True),
            dac.Divider("Text", style={"borderColor": "#7cb305"}, dashed=True),
            html.Div(
                [
                    dac.Divider(vertical=True, style={"height": 60, "borderColor": "#7cb305"}),
                    dac.Divider(
                        vertical=True,
                        style={"height": 60, "borderColor": "#7cb305"},
                        dashed=True,
                    ),
                ],
                className="flex items-center",
            ),
            html.Div(
                dac.Divider(
                    "Text",
                    titlePlacement="start",
                    style={"background": "rgba(0,255,0,0.05)"},
                ),
                style={
                    "display": "flex",
                    "flexDirection": "column",
                    "height": 50,
                    "boxShadow": "0 0 1px red",
                },
            ),
        ]
    )


def component_token():
    text = (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed nonne merninisti licere mihi ista "
        "probare, quae sunt a te dicta? Refert tamen, quo modo."
    )
    return dac.ConfigProvider(
        html.Div(
            [
                html.P(text),
                dac.Divider("Text"),
                html.P(text),
                dac.Divider("Left Text", titlePlacement="start"),
                html.P(text),
                dac.Divider("Right Text", titlePlacement="end"),
                html.P(text),
                dac.Divider(
                    "Left Text margin with 0",
                    titlePlacement="start",
                    styles={"content": {"margin": 0}},
                ),
                html.P(text),
                dac.Divider(
                    "Right Text margin with 50px",
                    titlePlacement="end",
                    styles={"content": {"margin": "0 50px"}},
                ),
                html.P(text),
            ]
        ),
        theme={
            "token": {"margin": 24, "marginLG": 48, "lineWidth": 5, "colorSplit": "#1677ff"},
            "components": {"Divider": {"verticalMarginInline": 16, "textPaddingInline": 16, "orientationMargin": 0.2}},
        },
    )


def variant():
    text = (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed nonne merninisti licere mihi ista "
        "probare, quae sunt a te dicta? Refert tamen, quo modo."
    )
    return html.Div(
        [
            html.P(text),
            dac.Divider("Solid", style={"borderColor": "#7cb305"}),
            html.P(text),
            dac.Divider("Dotted", variant="dotted", style={"borderColor": "#7cb305"}),
            html.P(text),
            dac.Divider("Dashed", variant="dashed", style={"borderColor": "#7cb305"}),
            html.P(text),
        ]
    )


def semantic_style():
    return html.Div(
        [
            dac.Divider(
                "classNames Object",
                classNames={"root": "bg-blue-50", "rail": "!border-blue-500", "content": "italic text-blue-600"},
            ),
            dac.Divider(
                "classNames Function",
                titlePlacement="start",
                classNames={"function": "divider.classNames"},
            ),
            dac.Divider(
                "styles Object",
                styles={
                    "root": {"backgroundColor": "#fafafa"},
                    "rail": {"borderColor": "#7cb305", "borderWidth": 2},
                    "content": {"color": "#389e0d", "fontStyle": "italic"},
                },
            ),
            dac.Divider("styles Function", size="small", styles={"function": "divider.styles"}),
        ]
    )


DEMOS = (
    DemoSpec("divider-horizontal", "divider", "水平分割线", "默认为水平分割线，可设置虚线样式", horizontal),
    DemoSpec("divider-with-text", "divider", "带文字的分割线", "使用标题位置和语义样式调整文字", with_text),
    DemoSpec("divider-size", "divider", "设置分割线的间距大小", "水平分割线支持三种间距大小", size),
    DemoSpec("divider-plain", "divider", "分割文字使用正文样式", "使用 plain 显示普通正文样式", plain),
    DemoSpec("divider-vertical", "divider", "垂直分割线", "使用 orientation 或 vertical 显示垂直分割线", vertical),
    DemoSpec("divider-customize-style", "divider", "样式自定义", "通过 style 自定义线宽、颜色和高度", customize_style),
    DemoSpec("divider-component-token", "divider", "组件 Token", "通过 ConfigProvider 定制组件 Token", component_token),
    DemoSpec("divider-variant", "divider", "变体", "展示实线、点线和虚线变体", variant),
    DemoSpec(
        "divider-semantic-style",
        "divider",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象与命名函数引用",
        semantic_style,
        javascript=DIVIDER_JS,
    ),
)
