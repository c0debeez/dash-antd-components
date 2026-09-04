from __future__ import annotations

import dash_antd_components as dac

from ...spec import DemoSpec


def cascade_layer():
    return dac.StyleProvider(
        dac.ConfigProvider(
            dac.Flex(
                [
                    dac.Button("层叠层中的主按钮", type="primary"),
                    dac.Alert(
                        title="Ant Design 样式已放入 CSS cascade layer",
                        type="info",
                        showIcon=True,
                    ),
                ],
                vertical=True,
                gap="medium",
                align="start",
            )
        ),
        layer=True,
    )


def transformers():
    return dac.StyleProvider(
        dac.Flex(
            [
                dac.Button("px2rem 转换", type="primary", size="large"),
                dac.Card(
                    "组件生成的像素样式会按 rootValue 转换为 rem。",
                    title="样式转换器",
                    style={"width": 360},
                ),
            ],
            vertical=True,
            gap="medium",
            align="start",
        ),
        transformers=["autoPrefix", "px2rem"],
        px2rem={"rootValue": 16, "precision": 5, "mediaQuery": True},
        hashPriority="high",
    )


DEMOS = (
    DemoSpec(
        "style-provider-layer",
        "style-provider",
        "CSS 层叠层",
        "使用 layer 降低 Ant Design 样式的层叠优先级。",
        cascade_layer,
    ),
    DemoSpec(
        "style-provider-transformers",
        "style-provider",
        "样式转换器",
        "组合自动前缀和 px2rem 转换器，并提高哈希选择器优先级。",
        transformers,
    ),
)
