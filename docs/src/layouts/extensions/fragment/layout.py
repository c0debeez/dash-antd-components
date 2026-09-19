from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

TOKEN_PREVIEW_INITIAL_STYLE = {
    "color": "rgba(0, 0, 0, 0.88)",
    "backgroundColor": "#ffffff",
    "border": "1px solid #d9d9d9",
    "borderRadius": 8,
    "boxShadow": "0 1px 2px 0 rgba(0, 0, 0, 0.03)",
    "padding": 24,
    "marginTop": 16,
}


def basic():
    return dac.Flex(
        [
            dac.Button("显示普通提示", id="fragment-message-open", type="primary"),
            dac.Fragment(id="fragment-message-output"),
        ],
        align="flex-start",
    )


BASIC_CALLBACK = """import uuid

@app.callback(
    Output("fragment-message-output", "children"),
    Input("fragment-message-open", "n_clicks"),
    prevent_initial_call=True,
)
def show_fragment_message(n_clicks):
    return dac.Message("Hello, Ant Design!", type="info", key=str(uuid.uuid4()))
"""


def theme_token():
    return dac.ConfigProvider(
        dac.Fragment(
            [
                dac.Flex(
                    [
                        dac.Switch(
                            id="fragment-theme-switch",
                            checked=False,
                            checkedChildren="暗色",
                            unCheckedChildren="亮色",
                        ),
                    ],
                    align="center",
                    gap="small",
                ),
                html.Div(
                    "Ant Design Design Token",
                    id="fragment-theme-preview",
                    style=TOKEN_PREVIEW_INITIAL_STYLE,
                ),
            ],
            id="fragment-theme-token",
            tokenKeys=[
                "colorText",
                "colorBgContainer",
                "colorBorder",
                "borderRadiusLG",
                "boxShadowTertiary",
                "paddingLG",
                "marginMD",
            ],
        ),
        id="fragment-theme-provider",
        theme={"algorithm": "default"},
    )


THEME_CALLBACK = '''app.clientside_callback(
    """(checked) => ({ algorithm: checked ? "dark" : "default" })""",
    Output("fragment-theme-provider", "theme"),
    Input("fragment-theme-switch", "checked"),
)

app.clientside_callback(
    """(token) => {
        if (!token) {
            return {
                color: "rgba(0, 0, 0, 0.88)",
                backgroundColor: "#ffffff",
                border: "1px solid #d9d9d9",
                borderRadius: 8,
                boxShadow: "0 1px 2px 0 rgba(0, 0, 0, 0.03)",
                padding: 24,
                marginTop: 16
            };
        }
        return {
            color: token.colorText,
            backgroundColor: token.colorBgContainer,
            border: `1px solid ${token.colorBorder}`,
            borderRadius: token.borderRadiusLG,
            boxShadow: token.boxShadowTertiary,
            padding: token.paddingLG,
            marginTop: token.marginMD
        };
    }""",
    Output("fragment-theme-preview", "style"),
    Input("fragment-theme-token", "token"),
)
'''


DEMOS = (
    DemoSpec(
        "fragment-basic",
        "fragment",
        "基础使用",
        (
            "空节点在承载包裹内部元素时，不会像 html.Div 等容器组件一样在页面中渲染额外 DOM 节点；"
            "适合承载 dcc.Store、dcc.Location、dac.Message 等特殊组件，辅助组织代码逻辑。"
        ),
        basic,
        python_callback=BASIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "fragment-theme-token",
        "fragment",
        "获取上层参数配置组件的样式 Token",
        "通过 tokenKeys 筛选并监听上层 ConfigProvider 提供的样式 Token，从而控制其他任意组件的样式；推荐在浏览器端回调中使用。",
        theme_token,
        python_callback=THEME_CALLBACK,
        source="dash",
    ),
)
