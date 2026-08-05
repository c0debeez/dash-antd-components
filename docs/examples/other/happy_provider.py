from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.HappyProvider(
        dac.Flex(
            [
                dac.Button("点击查看特效", type="primary"),
                dac.Button("危险操作", danger=True),
                dac.Switch(checked=True, style={"width": "fit-content"}),
            ],
            gap="medium",
            wrap=True,
            align="center",
        )
    )


def controlled():
    return dac.Flex(
        [
            dac.Switch(
                id="happy-provider-enabled",
                checked=True,
                checkedChildren="已启用",
                unCheckedChildren="已禁用",
                style={"width": "fit-content"},
            ),
            dac.HappyProvider(
                dac.Button("点击测试交互特效", type="primary"),
                id="happy-provider-controlled",
                disabled=False,
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


CONTROLLED_CALLBACK = """@app.callback(
    Output("happy-provider-controlled", "disabled"),
    Input("happy-provider-enabled", "checked"),
)
def toggle_happy_provider(enabled):
    return not enabled
"""


DEMOS = (
    DemoSpec(
        "happy-provider-basic",
        "happy-provider",
        "基本",
        "为按钮和其他 Ant Design 控件增加交互特效。",
        basic,
    ),
    DemoSpec(
        "happy-provider-controlled",
        "happy-provider",
        "动态启用",
        "通过 Dash 回调启用或禁用交互特效。",
        controlled,
        python_callback=CONTROLLED_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    app.callback(
        Output("happy-provider-controlled", "disabled"),
        Input("happy-provider-enabled", "checked"),
    )(lambda enabled: not enabled)
