from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

PRESET_COLORS = [
    "magenta",
    "red",
    "volcano",
    "orange",
    "gold",
    "lime",
    "green",
    "cyan",
    "blue",
    "geekblue",
    "purple",
]

STATUS_COLORS = ["success", "processing", "error", "warning", "default"]


def basic():
    return dac.Space(
        [
            dac.Tag("标签 1"),
            dac.Tag(dac.Link("链接", href="https://ant.design", target="_blank")),
            dac.Tag("可关闭标签", closable=True),
            dac.Tag("禁止关闭图标", closable=True, closeIcon=False),
        ],
        wrap=True,
    )


def colorful():
    return dac.Flex(
        [
            dac.Space([dac.Tag(color, color=color) for color in PRESET_COLORS], wrap=True),
            dac.Space(
                [
                    dac.Tag("自定义颜色", color="#f50"),
                    dac.Tag("自定义颜色", color="#2db7f5"),
                    dac.Tag("自定义颜色", color="#87d068"),
                    dac.Tag("自定义颜色", color="#108ee9"),
                ],
                wrap=True,
            ),
        ],
        vertical=True,
        gap="small",
    )


def status():
    return dac.Space(
        [dac.Tag(color.capitalize(), color=color) for color in STATUS_COLORS],
        wrap=True,
    )


def icon():
    return dac.Space(
        [
            dac.Tag("Twitter", icon=dac.Icon(icon="TwitterOutlined"), color="#55acee"),
            dac.Tag("Youtube", icon=dac.Icon(icon="YoutubeOutlined"), color="#cd201f"),
            dac.Tag("Facebook", icon=dac.Icon(icon="FacebookOutlined"), color="#3b5999"),
            dac.Tag("LinkedIn", icon=dac.Icon(icon="LinkedinOutlined"), color="#55acee"),
        ],
        wrap=True,
    )


def variants():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Tag("Filled", color="blue", variant="filled"),
                    dac.Tag("Solid", color="blue", variant="solid"),
                    dac.Tag("Outlined", color="blue", variant="outlined"),
                ],
                wrap=True,
            ),
            dac.Space(
                [
                    dac.Tag("Filled", color="#f50", variant="filled"),
                    dac.Tag("Solid", color="#f50", variant="solid"),
                    dac.Tag("Outlined", color="#f50", variant="outlined"),
                ],
                wrap=True,
            ),
        ],
        vertical=True,
        gap="small",
    )


def close_control():
    return dac.Flex(
        [
            dac.Tag(
                "点击关闭图标",
                id="tag-close-control",
                closable=True,
                closeIcon=dac.Icon(icon="CloseCircleOutlined"),
            ),
            dac.Prism(
                "n_closes=0",
                id="tag-close-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def checkable():
    return dac.Flex(
        [
            dac.CheckableTag(
                "Movies",
                id="tag-checkable",
                checked=True,
                icon=dac.Icon(icon="VideoCameraOutlined"),
            ),
            dac.Prism(
                "checked=True\nn_changes=0",
                id="tag-checkable-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def checkable_group():
    return dac.Flex(
        [
            dac.CheckableTagGroup(
                id="tag-group-single",
                options=[
                    {"label": "Movies", "value": "movies"},
                    {"label": "Books", "value": "books"},
                    {"label": "Music", "value": "music"},
                    {"label": "Sports", "value": "sports", "disabled": True},
                ],
                value="movies",
            ),
            dac.Prism(
                "value='movies'\nn_changes=0",
                id="tag-group-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def links_disabled():
    return dac.Space(
        [
            dac.Tag("Ant Design", href="https://ant.design", target="_blank", color="blue"),
            dac.Tag("禁用链接", href="https://ant.design", disabled=True),
            dac.CheckableTag("禁用选择", checked=False, disabled=True),
        ],
        wrap=True,
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Tag(
                "对象样式",
                color="blue",
                classNames={"root": "font-medium"},
                styles={
                    "root": {
                        "borderColor": "var(--ant-color-primary-border)",
                        "color": "var(--ant-color-primary-text)",
                    }
                },
            ),
            dac.Tag(
                "函数样式",
                color="purple",
                classNames={"function": "tag.semanticClassNames"},
                styles={"function": "tag.semanticStyles"},
            ),
            dac.CheckableTagGroup(
                options=["Python", "React", "Dash"],
                value="Dash",
                classNames={"function": "tag.groupClassNames"},
                styles={"function": "tag.groupStyles"},
            ),
        ],
        vertical=True,
        gap="small",
        align="start",
    )


def dash_state():
    return dac.Flex(
        [
            dac.CheckableTagGroup(
                id="tag-state",
                options=["Dashboard", "Report", "Monitor"],
                value="Dashboard",
            ),
            dac.Prism(
                "value='Dashboard'\nn_changes=0",
                id="tag-state-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


TAG_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tag = dacfuncs.tag || {};

dacfuncs.tag.semanticClassNames = function () {
    return { root: "font-semibold" };
};

dacfuncs.tag.semanticStyles = function () {
    return {
        root: {
            borderColor: "var(--ant-color-purple-border)",
            color: "var(--ant-color-purple-text)",
            background: "var(--ant-color-purple-bg)"
        }
    };
};

dacfuncs.tag.groupClassNames = function () {
    return { root: "gap-2" };
};

dacfuncs.tag.groupStyles = function () {
    return {
        root: {
            padding: 8,
            border: "1px dashed var(--ant-color-border)",
            borderRadius: "var(--ant-border-radius)"
        }
    };
};
"""

CLOSE_CALLBACK = """
@app.callback(
    Output("tag-close-output", "code"),
    Input("tag-close-control", "n_closes"),
)
def show_tag_close(n_closes):
    return f"n_closes={n_closes}"
"""

CHECKABLE_CALLBACK = """
@app.callback(
    Output("tag-checkable-output", "code"),
    Input("tag-checkable", "checked"),
    Input("tag-checkable", "n_changes"),
)
def show_checkable_tag(checked, n_changes):
    return f"checked={checked!r}\\nn_changes={n_changes}"
"""

GROUP_CALLBACK = """
@app.callback(
    Output("tag-group-output", "code"),
    Input("tag-group-single", "value"),
    Input("tag-group-single", "n_changes"),
)
def show_tag_group(value, n_changes):
    return f"value={value!r}\\nn_changes={n_changes}"
"""

STATE_CALLBACK = """
@app.callback(
    Output("tag-state-output", "code"),
    Input("tag-state", "value"),
    Input("tag-state", "n_changes"),
)
def show_tag_state(value, n_changes):
    return f"value={value!r}\\nn_changes={n_changes}"
"""

DEMOS = (
    DemoSpec("tag-basic", "tag", "基本", "基础标签、链接标签和可关闭标签。", basic),
    DemoSpec("tag-colorful", "tag", "多彩标签", "使用预设颜色或自定义颜色标记分类。", colorful),
    DemoSpec("tag-status", "tag", "预设状态的标签", "使用语义状态颜色表达处理结果。", status),
    DemoSpec("tag-icon", "tag", "图标标签", "在标签文字前添加图标。", icon),
    DemoSpec("tag-variants", "tag", "标签变体", "展示 filled、solid 和 outlined 三种变体。", variants),
    DemoSpec(
        "tag-close",
        "tag",
        "可关闭标签",
        "n_closes 记录关闭图标的点击次数。",
        close_control,
        python_callback=CLOSE_CALLBACK,
    ),
    DemoSpec(
        "tag-checkable",
        "tag",
        "可选择标签",
        "CheckableTag 使用受控 checked 状态。",
        checkable,
        python_callback=CHECKABLE_CALLBACK,
    ),
    DemoSpec(
        "tag-checkable-group",
        "tag",
        "可选择标签组",
        "CheckableTagGroup 统一管理选项与选中值。",
        checkable_group,
        python_callback=GROUP_CALLBACK,
    ),
    DemoSpec("tag-links-disabled", "tag", "链接与禁用状态", "标签可渲染为链接，也可禁止交互。", links_disabled),
    DemoSpec(
        "tag-style-class",
        "tag",
        "自定义语义结构的样式和类",
        "对象和命名函数都可配置 Tag 与 CheckableTagGroup 的语义样式。",
        semantic_style,
        javascript=TAG_JS,
    ),
    DemoSpec(
        "tag-dash-state",
        "tag",
        "Dash 状态回调",
        "监听标签组选中值和变化次数。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("tag-close-output", "code"),
        Input("tag-close-control", "n_closes"),
    )
    def show_tag_close(n_closes):
        return f"n_closes={n_closes}"

    @app.callback(
        Output("tag-checkable-output", "code"),
        Input("tag-checkable", "checked"),
        Input("tag-checkable", "n_changes"),
    )
    def show_checkable_tag(checked, n_changes):
        return f"checked={checked!r}\nn_changes={n_changes}"

    @app.callback(
        Output("tag-group-output", "code"),
        Input("tag-group-single", "value"),
        Input("tag-group-single", "n_changes"),
    )
    def show_tag_group(value, n_changes):
        return f"value={value!r}\nn_changes={n_changes}"

    @app.callback(
        Output("tag-state-output", "code"),
        Input("tag-state", "value"),
        Input("tag-state", "n_changes"),
    )
    def show_tag_state(value, n_changes):
        return f"value={value!r}\nn_changes={n_changes}"
