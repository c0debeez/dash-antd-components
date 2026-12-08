from __future__ import annotations

from dash import ctx, dcc, no_update

import dash_antd_components as dac

from ....utils.clientside_source import bundled_clientside_script
from ...spec import DemoSpec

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
            dac.Tag("Twitter", icon=dac.Icon(icon="twitter-outlined"), color="#55acee"),
            dac.Tag("Youtube", icon=dac.Icon(icon="youtube-outlined"), color="#cd201f"),
            dac.Tag("Facebook", icon=dac.Icon(icon="facebook-outlined"), color="#3b5999"),
            dac.Tag("LinkedIn", icon=dac.Icon(icon="linkedin-outlined"), color="#55acee"),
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
                closeIcon=dac.Icon(icon="close-circle-outlined"),
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "n_close=0",
                            id="tag-close-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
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


TAG_EDITOR_INITIAL = [{"id": index, "label": label} for index, label in enumerate(("Design", "UI", "Dash"))]


def editor_tags(tags):
    return [dac.Tag(tag["label"], id={"type": "tag-editor-item", "key": tag["id"]}, closable=True) for tag in tags]


def editor_options(tags):
    return [{"label": tag["label"], "value": tag["id"]} for tag in tags]


def dynamic():
    return dac.Flex(
        [
            dcc.Store(id="tag-editor-state", data=TAG_EDITOR_INITIAL),
            dac.Space(editor_tags(TAG_EDITOR_INITIAL), id="tag-editor-tags", wrap=True),
            dac.Space(
                [
                    dac.Select(
                        id="tag-editor-select",
                        options=editor_options(TAG_EDITOR_INITIAL),
                        placeholder="选择要编辑的标签",
                        allowClear=True,
                        style={"width": 190},
                    ),
                    dac.Input(id="tag-editor-input", placeholder="标签名称", maxLength=32),
                    dac.Button("保存标签", id="tag-editor-save", type="primary"),
                ],
                wrap=True,
            ),
        ],
        vertical=True,
        gap="small",
    )


def edit_tags(selected, click_count, submit_count, close_counts, value, tags):
    trigger = ctx.triggered_id
    if trigger == "tag-editor-select":
        label = next((tag["label"] for tag in tags if tag["id"] == selected), "")
        return no_update, no_update, no_update, no_update, label

    if isinstance(trigger, dict):
        if not ctx.triggered or not ctx.triggered[0]["value"]:
            return (no_update,) * 5
        updated = [tag for tag in tags if tag["id"] != trigger["key"]]
        clear = selected == trigger["key"]
    else:
        label = (value or "").strip()
        if not label or any(tag["label"] == label and tag["id"] != selected for tag in tags):
            return (no_update,) * 5
        updated = [{**tag, "label": label} if tag["id"] == selected else tag for tag in tags]
        if not any(tag["id"] == selected for tag in tags):
            next_id = max((tag["id"] for tag in tags), default=0) + 1
            updated.append({"id": next_id, "label": label})
        clear = True
    return updated, editor_tags(updated), editor_options(updated), None if clear else no_update, "" if clear else no_update


DYNAMIC_CALLBACK = """
app.callback(
    Output("tag-editor-state", "data"),
    Output("tag-editor-tags", "children"),
    Output("tag-editor-select", "options"),
    Output("tag-editor-select", "value"),
    Output("tag-editor-input", "value"),
    Input("tag-editor-select", "value"),
    Input("tag-editor-save", "n_clicks"),
    Input("tag-editor-input", "n_submit"),
    Input({"type": "tag-editor-item", "key": ALL}, "n_close"),
    State("tag-editor-input", "value"),
    State("tag-editor-state", "data"),
    prevent_initial_call=True,
)(edit_tags)
"""


def animated():
    return dac.Flex(
        [
            dac.Space(id="tag-animation-tags", children=[], wrap=True),
            dac.Space(
                [
                    dac.Button("新增标签", id="tag-animation-add", type="primary"),
                    dac.Button("移除末项", id="tag-animation-remove", disabled=True),
                ],
                wrap=True,
            ),
        ],
        vertical=True,
        gap="small",
    )


TAG_ANIMATION_JS = """
async function (clicks, _, tags) {
    const add = dash_clientside.callback_context.triggered_id === "tag-animation-add";
    const container = document.getElementById("tag-animation-tags");
    const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const duration = 180;

    if (!add) {
        if (!tags.length) return [dash_clientside.no_update, true];
        const last = document.getElementById(tags.at(-1).props.id);
        if (last && !reduceMotion) {
            await last.animate([{opacity: 1}, {opacity: 0, transform: "scale(.75)"}], duration).finished.catch(() => {});
        }
        if (!container?.isConnected) return [dash_clientside.no_update, dash_clientside.no_update];
        return [tags.slice(0, -1), tags.length === 1];
    }

    const id = "tag-animation-item-" + clicks;
    if (container && !reduceMotion) {
        const observer = new MutationObserver(() => {
            const tag = document.getElementById(id);
            if (!tag) return;
            observer.disconnect();
            tag.animate([{opacity: 0, transform: "scale(.75)"}, {opacity: 1, transform: "scale(1)"}], duration);
        });
        observer.observe(container, {childList: true, subtree: true});
        setTimeout(() => observer.disconnect(), 1000);
    }
    const tag = {namespace: "dash_antd_components", type: "Tag", props: {id, color: "blue", children: "Tag " + clicks}};
    return [[...tags, tag], false];
}
""".strip()

TAG_ANIMATION_CALLBACK = f"""
from dash import Input, Output, State

app.clientside_callback(
    {TAG_ANIMATION_JS!r},
    Output("tag-animation-tags", "children"),
    Output("tag-animation-remove", "disabled"),
    Input("tag-animation-add", "n_clicks"),
    Input("tag-animation-remove", "n_clicks"),
    State("tag-animation-tags", "children"),
    prevent_initial_call=True,
    running=[(Output("tag-animation-add", "disabled"), True, False)],
)
"""


def draggable():
    return dac.DragDropProvider(
        dac.Flex(
            [
                dac.Sortable(
                    dac.Tag(label, color="blue"),
                    sortableId=label,
                    index=index,
                    style={"display": "inline-flex", "cursor": "grab"},
                    publishState=False,
                )
                for index, label in enumerate(("Design", "UI", "Dash"))
            ],
            id="tag-drag-order",
            wrap=True,
            gap="small",
        ),
        id="tag-drag-provider",
        publishState=False,
    )


TAG_DND_CALLBACK_JS = """
function (event, children) {
    const sorted = dash_clientside.docs.reorderDragItems(event, children, child => child.props.sortableId);
    if (sorted === dash_clientside.no_update) return sorted;
    return sorted.map((child, index) => ({...child, props: {...child.props, index}}));
}
""".strip()

TAG_DND_CALLBACK = f"""
from dash import Input, Output, State

app.clientside_callback(
    {TAG_DND_CALLBACK_JS!r},
    Output("tag-drag-order", "children"),
    Input("tag-drag-provider", "dragEvent"),
    State("tag-drag-order", "children"),
    prevent_initial_call=True,
)
"""


def checkable():
    return dac.Flex(
        [
            dac.CheckableTag(
                "Movies",
                id="tag-checkable",
                checked=True,
                icon=dac.Icon(icon="video-camera-outlined"),
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "checked=True",
                            id="tag-checkable-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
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
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "value='movies'",
                            id="tag-group-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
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
                "Python 样式",
                color="purple",
                classNames={"root": "font-semibold"},
                styles={
                    "root": {
                        "borderColor": "var(--ant-color-purple-border)",
                        "color": "var(--ant-color-purple-text)",
                        "background": "var(--ant-color-purple-bg)",
                    }
                },
            ),
            dac.CheckableTagGroup(
                options=["Python", "React", "Dash"],
                value="Dash",
                classNames={"root": "gap-2"},
                styles={
                    "root": {
                        "padding": 8,
                        "border": "1px dashed var(--ant-color-border)",
                        "borderRadius": "var(--ant-border-radius)",
                    }
                },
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
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "value='Dashboard'",
                            id="tag-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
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


CLOSE_CALLBACK = """
@app.callback(
    Output("tag-close-output", "code"),
    Input("tag-close-control", "n_close"),
)
def show_tag_close(n_close):
    return f"n_close={n_close or 0}"
"""

CHECKABLE_CALLBACK = """
@app.callback(
    Output("tag-checkable-output", "code"),
    Input("tag-checkable", "checked"),
)
def show_checkable_tag(checked):
    return f"checked={checked!r}"
"""

GROUP_CALLBACK = """
@app.callback(
    Output("tag-group-output", "code"),
    Input("tag-group-single", "value"),
)
def show_tag_group(value):
    return f"value={value!r}"
"""

STATE_CALLBACK = """
@app.callback(
    Output("tag-state-output", "code"),
    Input("tag-state", "value"),
)
def show_tag_state(value):
    return f"value={value!r}"
"""

DEMOS = (
    DemoSpec("tag-basic", "tag", "基本", "基础标签、链接标签和可关闭标签。", basic),
    DemoSpec("tag-colorful", "tag", "多彩标签", "使用预设颜色或自定义颜色标记分类。", colorful),
    DemoSpec(
        "tag-dynamic",
        "tag",
        "动态添加、编辑和删除",
        "输入并保存新标签，选择已有标签可编辑，也可以单独关闭标签。",
        dynamic,
        python_callback=DYNAMIC_CALLBACK,
        python_callback_dependencies=("edit_tags",),
        python_preamble="from dash import ALL, Input, Output, State",
    ),
    DemoSpec("tag-status", "tag", "预设状态的标签", "使用语义状态颜色表达处理结果。", status),
    DemoSpec("tag-icon", "tag", "图标标签", "在标签文字前添加图标。", icon),
    DemoSpec("tag-variants", "tag", "标签变体", "展示 filled、solid 和 outlined 三种变体。", variants),
    DemoSpec(
        "tag-close",
        "tag",
        "可关闭标签",
        "n_close 记录标签关闭次数。",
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
        "tag-animation",
        "tag",
        "添加动画",
        "添加和移除标签时显示进入与退出动画。",
        animated,
        python_callback=TAG_ANIMATION_CALLBACK,
        javascript=TAG_ANIMATION_JS,
    ),
    DemoSpec(
        "tag-draggable",
        "tag",
        "可拖拽标签",
        "拖动标签调整顺序，在释放后提交最终顺序。",
        draggable,
        python_callback=TAG_DND_CALLBACK,
        javascript=bundled_clientside_script("dnd-sort-order.js"),
    ),
    DemoSpec(
        "tag-style-class",
        "tag",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "tag-dash-state",
        "tag",
        "Dash 状态回调",
        "监听标签组当前选中值。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
