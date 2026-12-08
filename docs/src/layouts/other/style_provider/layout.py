from __future__ import annotations

import dash_antd_components as dac

from ....config import ASSETS_PATH
from ...spec import DemoSpec

LAYER_STYLE_JS = (ASSETS_PATH / "js" / "other-style-provider-parity.js").read_text(encoding="utf-8")


def layer_example(prefix, label, *, layer):
    return dac.StyleProvider(
        dac.ConfigProvider(
            dac.Flex(
                [
                    dac.Text(label, strong=True),
                    dac.Button(
                        "主按钮",
                        type="primary",
                        id=f"{prefix}-button",
                        className="dac-other-layer-override",
                    ),
                ],
                vertical=True,
                gap="small",
                align="start",
            ),
            prefixCls=prefix,
            theme={"token": {"colorPrimary": "#1677ff"}},
        ),
        hashPriority="high",
        layer=layer,
    )


def cascade_layer():
    return dac.Flex(
        [
            dac.Flex(
                [
                    layer_example("dac-other-layer-off", "不使用 layer", layer=False),
                    layer_example("dac-other-layer-on", "使用 layer", layer=True),
                ],
                wrap=True,
                gap="large",
            ),
            dac.Alert(title="同一条自定义背景规则仅覆盖启用了 layer 的按钮。", type="info", showIcon=True),
        ],
        vertical=True,
        gap="medium",
    )


def transformer_example(prefix, label, *, convert):
    return dac.StyleProvider(
        dac.ConfigProvider(
            dac.Flex(
                [
                    dac.Text(label, strong=True),
                    dac.Button("主按钮", type="primary", size="large", id=f"{prefix}-button"),
                    dac.ColorPicker(id=f"{prefix}-color", value="#1677ff", allowClear=True, showText=True),
                ],
                vertical=True,
                gap="small",
                align="start",
            ),
            prefixCls=prefix,
        ),
        transformers=["autoPrefix", "px2rem"] if convert else [],
        px2rem={"rootValue": 16, "precision": 5, "mediaQuery": True} if convert else None,
        hashPriority="high" if convert else "low",
    )


def transformers():
    return dac.Card(
        [
            dac.Flex(
                [
                    transformer_example("dac-other-transform-off", "默认样式：40px", convert=False),
                    transformer_example("dac-other-transform-on", "转换后：2.5rem", convert=True),
                ],
                gap="large",
                wrap=True,
            ),
            dac.Paragraph("颜色选择器清除图标的斜线长度从 40px 转为 2.5rem；组件的内联样式不参与转换。"),
        ],
        title="样式转换器",
    )


DEMOS = (
    DemoSpec(
        "style-provider-layer",
        "style-provider",
        "CSS 层叠层",
        "对照同一条自定义规则在关闭和启用 layer 时的结果。",
        cascade_layer,
        javascript=LAYER_STYLE_JS,
    ),
    DemoSpec(
        "style-provider-transformers",
        "style-provider",
        "样式转换器",
        "对照默认样式和启用自动前缀、px2rem 与高优先级哈希选择器后的样式。",
        transformers,
    ),
)
