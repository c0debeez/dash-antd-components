from __future__ import annotations

from dash import Input, Output, State, html

import dash_antd_components as dac

from ...i18n import localize_component, normalize_locale
from ..spec import DemoSpec

RATE_DESCRIPTIONS = ["糟糕", "失望", "一般", "满意", "惊喜"]


def basic():
    return dac.Rate()


def sizes():
    return dac.Flex(
        [
            dac.Rate(size="large"),
            dac.Rate(),
            dac.Rate(size="small"),
        ],
        vertical=True,
        gap="medium",
    )


def half():
    return dac.Rate(allowHalf=True, defaultValue=2.5)


def copywriting():
    return dac.Flex(
        [
            dac.Rate(
                id="rate-copywriting",
                value=3,
                tooltips=RATE_DESCRIPTIONS,
            ),
            html.Span(
                RATE_DESCRIPTIONS[2],
                id="rate-copywriting-text",
                className="text-[var(--ant-color-text-secondary)]",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def disabled():
    return dac.Rate(disabled=True, defaultValue=2)


def clear():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Rate(defaultValue=3),
                    html.Span("allowClear: true"),
                ],
                align="center",
                gap="medium",
            ),
            dac.Flex(
                [
                    dac.Rate(defaultValue=3, allowClear=False),
                    html.Span("allowClear: false"),
                ],
                align="center",
                gap="medium",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def character():
    return dac.Flex(
        [
            dac.Rate(character=dac.Icon(icon="heart-outlined"), allowHalf=True),
            dac.Rate(character="A", allowHalf=True, style={"fontSize": 36}),
            dac.Rate(character="好", allowHalf=True),
        ],
        vertical=True,
        gap="medium",
    )


def character_function():
    return dac.Flex(
        [
            dac.Rate(
                defaultValue=2,
                characterRender={"function": "rate.numberCharacter"},
            ),
            dac.Rate(
                defaultValue=3,
                characterRender={"function": "rate.moodCharacter"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Rate(
                id="rate-state",
                value=2.5,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                allowHalf=True,
                hoverValue=0,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value=2.5\nhoverValue=0\nn_changes=0\nn_focus=0\nn_blur=0",
                            id="rate-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


RATE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.rate = dacfuncs.rate || {};

dacfuncs.rate.numberCharacter = function (props) {
    return String((props && props.index || 0) + 1);
};

dacfuncs.rate.moodCharacter = function (props) {
    var moods = ["☹", "☹", "😐", "☺", "☺"];
    return moods[props && props.index || 0];
};
"""

COPYWRITING_CALLBACK = """
@app.callback(
    Output("rate-copywriting-text", "children"),
    Input("rate-copywriting", "value"),
    State("usage-preferences", "data"),
)
def show_rate_copywriting(value, preferences):
    if not value:
        return ""
    index = min(max(int(value) - 1, 0), len(RATE_DESCRIPTIONS) - 1)
    return localize_component(RATE_DESCRIPTIONS[index], normalize_locale(preferences))
"""

STATE_CALLBACK = """
@app.callback(
    Output("rate-state-output", "code"),
    Input("rate-state", "value"),
    Input("rate-state", "hoverValue"),
    Input("rate-state", "value"),
    Input("rate-state", "n_blur"),
    Input("rate-state", "n_blur"),
)
def show_rate_state(value, hover_value, value, n_blur, n_blur):
    return (
        f"value={value!r}\\n"
        f"hoverValue={hover_value!r}\\n"
        f"value={value}\\n"
        f"n_blur={n_blur}\\n"
        f"n_blur={n_blur}"
    )
"""

DEMOS = (
    DemoSpec("rate-basic", "rate", "基本", "最简单的评分用法", basic),
    DemoSpec("rate-size", "rate", "尺寸", "提供大、中、小三种尺寸", sizes),
    DemoSpec("rate-half", "rate", "半星", "支持选择半星", half),
    DemoSpec(
        "rate-copywriting",
        "rate",
        "文案展现",
        "给评分组件加上文案提示",
        copywriting,
        python_callback=COPYWRITING_CALLBACK,
    ),
    DemoSpec("rate-disabled", "rate", "只读", "只读状态下无法使用鼠标交互", disabled),
    DemoSpec("rate-clear", "rate", "清除", "再次点击相同评分时可以清除评分", clear),
    DemoSpec("rate-character", "rate", "其他字符", "将默认星形替换为图标、字母或文字", character),
    DemoSpec(
        "rate-character-function",
        "rate",
        "自定义字符",
        "通过命名浏览器函数按位置自定义每个字符",
        character_function,
        javascript=RATE_JS,
    ),
    DemoSpec(
        "rate-dash-state",
        "rate",
        "Dash 状态回调",
        "监听评分值、悬停值以及聚焦和失焦事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("rate-copywriting-text", "children"),
        Input("rate-copywriting", "value"),
        State("usage-preferences", "data"),
    )
    def show_rate_copywriting(value, preferences):
        if not value:
            return ""
        index = min(max(int(value) - 1, 0), len(RATE_DESCRIPTIONS) - 1)
        return localize_component(RATE_DESCRIPTIONS[index], normalize_locale(preferences))

    @app.callback(
        Output("rate-state-output", "code"),
        inputs={
            "value": Input("rate-state", "value"),
            "hover_value": Input("rate-state", "hoverValue"),
            "value_2": Input("rate-state", "value"),
            "n_blur": Input("rate-state", "n_blur"),
            "blur_2": Input("rate-state", "n_blur"),
        },
    )
    def show_rate_state(value, hover_value, value_2, n_blur, blur_2):
        return f"value={value!r}\nhoverValue={hover_value!r}\nn_changes={value}\nn_focus={n_blur}\nn_blur={n_blur}"
