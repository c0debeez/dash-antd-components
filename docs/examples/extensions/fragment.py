from __future__ import annotations

import json

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.Fragment([dac.Tag("无额外 DOM 容器", color="blue"), dac.Text("相邻子组件由 Fragment 直接返回。")])


def theme_token():
    return dac.Flex(
        [
            dac.Fragment(dac.Button("读取当前主题", type="primary"), id="fragment-token"),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(id="fragment-token-output", language="json", theme="system"),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


THEME_CALLBACK = """@app.callback(
    Output("fragment-token-output", "code"),
    Input("fragment-token", "token"),
)
def show_fragment_token(token):
    selected = {key: token.get(key) for key in ("colorPrimary", "colorBgContainer", "borderRadius")}
    return json.dumps(selected, ensure_ascii=False, indent=2)
"""


DEMOS = (
    DemoSpec("fragment-basic", "fragment", "基本", "组合多个子组件且不创建额外 DOM 节点。", basic),
    DemoSpec(
        "fragment-theme-token",
        "fragment",
        "读取主题 Token",
        "Fragment 将当前 Ant Design 主题 Token 暴露给 Dash 回调。",
        theme_token,
        python_callback=THEME_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(Output("fragment-token-output", "code"), Input("fragment-token", "token"))
    def show_fragment_token(token):
        selected = {key: (token or {}).get(key) for key in ("colorPrimary", "colorBgContainer", "borderRadius")}
        return json.dumps(selected, ensure_ascii=False, indent=2)
