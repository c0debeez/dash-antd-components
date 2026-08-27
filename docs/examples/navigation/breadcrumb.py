from __future__ import annotations

from typing import Any

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

BREADCRUMB_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.breadcrumb = dacfuncs.breadcrumb || {};

dacfuncs.breadcrumb.semanticStyles = function (info) {
    var items = info && info.props && info.props.items || [];
    if (items.length > 2) {
        return {
            root: { border: "1px solid #F5EFFF", padding: 8, borderRadius: 4 },
            item: { color: "#8F87F1" }
        };
    }
    return {};
};"""


def basic():
    return dac.Breadcrumb(
        items=[
            {"title": "首页"},
            {"title": html.A("应用中心", href="#breadcrumb-basic")},
            {"title": html.A("应用列表", href="#breadcrumb-basic")},
            {"title": "当前应用"},
        ]
    )


def with_icon():
    return dac.Breadcrumb(
        items=[
            {"href": "/", "title": dac.Icon(icon="home-outlined")},
            {
                "href": "#breadcrumb-icon",
                "title": html.Span(
                    [dac.Icon(icon="appstore-outlined"), html.Span("应用中心")],
                    className="inline-flex items-center gap-1",
                ),
            },
            {"title": "当前应用"},
        ]
    )


def with_params():
    return dac.Breadcrumb(
        items=[
            {
                "title": "用户",
                "href": "/users",
            },
            {
                "title": ":id",
                "href": "/users/:id",
            },
        ],
        params={"id": 1},
    )


def separator():
    return dac.Breadcrumb(
        separator=">",
        items=[
            {"title": "首页"},
            {"href": "#breadcrumb-separator", "title": "应用中心"},
            {"href": "#breadcrumb-separator", "title": "应用列表"},
            {"title": "当前应用"},
        ],
    )


def dropdown():
    menu_items = [
        {
            "key": "1",
            "label": html.A("通用", href="https://ant.design/components/general-cn", target="_blank"),
        },
        {
            "key": "2",
            "label": html.A("布局", href="https://ant.design/components/layout-cn", target="_blank"),
        },
        {
            "key": "3",
            "label": html.A("导航", href="https://ant.design/components/navigation-cn", target="_blank"),
        },
    ]
    return dac.Breadcrumb(
        items=[
            {"title": "Ant Design"},
            {"title": html.A("组件", href="#breadcrumb-dropdown")},
            {"title": "通用", "menu": {"items": menu_items}},
            {"title": "按钮"},
        ]
    )


def separator_component():
    return dac.Breadcrumb(
        separator="",
        items=[
            {"title": "位置"},
            {"type": "separator", "separator": ":"},
            {"href": "#breadcrumb-separator-item", "title": "应用中心"},
            {"type": "separator"},
            {"href": "#breadcrumb-separator-item", "title": "应用列表"},
            {"type": "separator"},
            {"title": "当前应用"},
        ],
    )


def semantic_style():
    object_aria: dict[str, Any] = {"aria-label": "Breadcrumb with Object"}
    function_aria: dict[str, Any] = {"aria-label": "Breadcrumb with Function"}
    items = [
        {"title": "Ant Design"},
        {"title": html.A("Component", href="")},
        {"title": "Breadcrumb"},
    ]
    class_names = {
        "root": "rounded-[4px] p-2",
        "item": "text-[#1890ff]",
        "separator": "[color:rgba(0,0,0,0.45)] dark:[color:rgba(255,255,255,0.45)]",
    }
    styles = {
        "root": {"border": "1px solid #f0f0f0", "padding": 8, "borderRadius": 4},
        "item": {"color": "#1890ff"},
        "separator": {"color": "rgba(0, 0, 0, 0.45)"},
    }
    return dac.Flex(
        [
            dac.Breadcrumb(
                items=items[:2],
                classNames=class_names,
                styles=styles,
                **object_aria,
            ),
            dac.Breadcrumb(
                items=items,
                classNames=class_names,
                styles={"function": "breadcrumb.semanticStyles"},
                **function_aria,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def click_state():
    return dac.Flex(
        [
            dac.Breadcrumb(
                id="breadcrumb-click-demo",
                items=[
                    {"key": "home", "title": "首页"},
                    {"key": "components", "title": "组件"},
                    {"key": "breadcrumb", "title": "面包屑"},
                ],
            ),
            dac.Text("尚未点击", id="breadcrumb-click-output", type="secondary"),
        ],
        vertical=True,
        gap=12,
    )


CLICK_CALLBACK = """
@app.callback(
    Output("breadcrumb-click-output", "children"),
    Input("breadcrumb-click-demo", "activeKey"),
    Input("breadcrumb-click-demo", "n_clicks"),
)
def show_clicked_breadcrumb(active_key, count):
    if not active_key:
        return "尚未点击"
    return f"activeKey={active_key}, n_clicks={count}"
"""


DEMOS = (
    DemoSpec("breadcrumb-basic", "breadcrumb", "基本", "最简单的面包屑用法", basic),
    DemoSpec("breadcrumb-icon", "breadcrumb", "带有图标", "图标可出现在面包屑项目中", with_icon),
    DemoSpec("breadcrumb-params", "breadcrumb", "带有参数", "通过 params 替换路径参数", with_params),
    DemoSpec("breadcrumb-separator", "breadcrumb", "分隔符", "使用 separator 自定义分隔符", separator),
    DemoSpec("breadcrumb-dropdown", "breadcrumb", "带下拉菜单", "面包屑项目可以配置下拉菜单", dropdown),
    DemoSpec(
        "breadcrumb-separator-item",
        "breadcrumb",
        "独立的分隔符",
        "在 items 中使用 type='separator' 配置单独的分隔符",
        separator_component,
    ),
    DemoSpec(
        "breadcrumb-style-class",
        "breadcrumb",
        "自定义语义结构的样式和类",
        "classNames 支持对象，styles 支持对象或命名函数引用",
        semantic_style,
        javascript=BREADCRUMB_JS,
    ),
    DemoSpec(
        "breadcrumb-click-state",
        "breadcrumb",
        "Dash 点击状态",
        "通过 activeKey 和 n_clicks 在 Dash 回调中读取点击状态",
        click_state,
        python_callback=CLICK_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("breadcrumb-click-output", "children"),
        Input("breadcrumb-click-demo", "activeKey"), Input("breadcrumb-click-demo", "n_clicks"),
    )
    def show_clicked_breadcrumb(active_key, count):
        if not active_key:
            return "尚未点击"
        return f"activeKey={active_key}, n_clicks={count}"
