from __future__ import annotations

from typing import Any

from dash import html

import dash_antd_components as dac

from ....callbacks.data_entry.select import BIG_DATA_CALLBACK_JS, USER_SEARCH_CALLBACK
from ...spec import DemoSpec

PERSON_OPTIONS = [
    {"value": "jack", "label": "Jack"},
    {"value": "lucy", "label": "Lucy"},
    {"value": "tom", "label": "Tom"},
]

ALPHANUMERIC_OPTIONS = [
    {"label": f"{value}{index}", "value": f"{value}{index}"} for index, value in enumerate("abcdefghijklmnopqrstuvwxyz", start=10)
]

CITY_DATA = {
    "Zhejiang": ["Hangzhou", "Ningbo", "Wenzhou"],
    "Jiangsu": ["Nanjing", "Suzhou", "Zhenjiang"],
}


def basic():
    return dac.Flex(
        [
            dac.Select(
                defaultValue="lucy",
                style={"width": 120},
                options=[
                    *PERSON_OPTIONS,
                    {"value": "disabled", "label": "Disabled", "disabled": True},
                ],
            ),
            dac.Select(
                defaultValue="lucy",
                style={"width": 120},
                disabled=True,
                options=[{"value": "lucy", "label": "Lucy"}],
            ),
            dac.Select(
                defaultValue="lucy",
                style={"width": 120},
                loading=True,
                options=[{"value": "lucy", "label": "Lucy"}],
            ),
            dac.Select(
                defaultValue="lucy",
                style={"width": 120},
                allowClear=True,
                options=[{"value": "lucy", "label": "Lucy"}],
                placeholder="请选择",
            ),
        ],
        wrap=True,
        gap="small",
    )


def search():
    return dac.Select(
        id="select-search-control",
        showSearch={"optionFilterProp": "label"},
        placeholder="选择一个人",
        options=PERSON_OPTIONS,
        style={"width": 240, "maxWidth": "100%"},
    )


def custom_search():
    return dac.Select(
        showSearch={"optionFilterProp": "label"},
        placeholder="选择一个人",
        options=[
            {"value": "1", "label": "Jack"},
            {"value": "2", "label": "Lucy"},
            {"value": "3", "label": "Tom"},
        ],
        style={"width": 240, "maxWidth": "100%"},
    )


def multi_field_search():
    return dac.Select(
        placeholder="选择一个选项",
        showSearch={"optionFilterProp": ["label", "otherField"]},
        options=[
            {"value": "a11", "label": "a11", "otherField": "c11"},
            {"value": "b22", "label": "b22", "otherField": "b11"},
            {"value": "c33", "label": "c33", "otherField": "b33"},
            {"value": "d44", "label": "d44", "otherField": "d44"},
        ],
        style={"width": 240, "maxWidth": "100%"},
    )


def multiple():
    shared: dict[str, Any] = {
        "mode": "multiple",
        "allowClear": True,
        "style": {"width": "100%"},
        "placeholder": "请选择",
        "defaultValue": ["a10", "c12"],
        "options": ALPHANUMERIC_OPTIONS,
    }
    return dac.Flex(
        [
            dac.Select(**shared),
            dac.Select(**shared, disabled=True),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def sizes():
    return dac.Flex(
        [
            dac.Select(size=size, defaultValue="lucy", options=PERSON_OPTIONS, style={"width": 200})
            for size in ("large", "medium", "small")
        ],
        vertical=True,
        gap="medium",
    )


def option_render():
    options = [
        {"label": "Happy", "value": "happy", "emoji": "😄", "desc": "Feeling Good"},
        {"label": "Sad", "value": "sad", "emoji": "😢", "desc": "Feeling Blue"},
        {"label": "Angry", "value": "angry", "emoji": "😡", "desc": "Furious"},
        {"label": "Cool", "value": "cool", "emoji": "😎", "desc": "Chilling"},
        {"label": "Sleepy", "value": "sleepy", "emoji": "😴", "desc": "Need Sleep"},
    ]
    return dac.Select(
        mode="multiple",
        style={"width": "100%"},
        placeholder="请选择当前心情",
        defaultValue=["happy"],
        options=[
            {
                **option,
                "title": option["label"],
                "label": dac.Flex(
                    [dac.Text(option["emoji"]), dac.Text(f"{option['label']} ({option['desc']})")],
                    align="center",
                    gap="small",
                ),
            }
            for option in options
        ],
        optionLabelProp="title",
        showSearch={"optionFilterProp": "title"},
    )


def search_sort():
    return dac.Select(
        showSearch={"optionFilterProp": "label"},
        style={"width": 220},
        placeholder="搜索并选择",
        options=sorted(
            [
                {"value": "1", "label": "Not Identified"},
                {"value": "2", "label": "Closed"},
                {"value": "3", "label": "Communicated"},
                {"value": "4", "label": "Identified"},
                {"value": "5", "label": "Resolved"},
                {"value": "6", "label": "Cancelled"},
            ],
            key=lambda option: option["label"].casefold(),
        ),
    )


def tags():
    return dac.Select(
        mode="tags",
        style={"width": "100%"},
        placeholder="输入或选择标签",
        options=ALPHANUMERIC_OPTIONS,
    )


def option_group():
    return dac.Select(
        defaultValue="lucy",
        style={"width": 240},
        options=[
            {
                "label": html.Span("Manager", className="font-semibold"),
                "options": [
                    {"label": "Jack", "value": "jack"},
                    {"label": "Lucy", "value": "lucy"},
                ],
            },
            {
                "label": html.Span("Engineer", className="font-semibold"),
                "options": [{"label": "Tom", "value": "tom"}],
            },
        ],
    )


def coordinate():
    return dac.Flex(
        [
            dac.Select(
                id="select-province",
                value="Zhejiang",
                style={"width": 140},
                options=[{"label": province, "value": province} for province in CITY_DATA],
            ),
            dac.Select(
                id="select-city",
                value="Hangzhou",
                style={"width": 140},
                options=[{"label": city, "value": city} for city in CITY_DATA["Zhejiang"]],
            ),
        ],
        wrap=True,
        gap="small",
    )


def label_in_value():
    return dac.Select(
        labelInValue=True,
        defaultValue={"value": "lucy", "label": "Lucy (101)"},
        style={"width": 160},
        options=[
            {"value": "jack", "label": "Jack (100)"},
            {"value": "lucy", "label": "Lucy (101)"},
        ],
    )


def automatic_tokenization():
    return dac.Select(
        mode="tags",
        style={"width": "100%"},
        tokenSeparators=[",", " "],
        placeholder="输入标签后使用逗号或空格分隔",
    )


def custom_tokenization():
    return dac.Select(
        mode="tags",
        style={"width": "100%"},
        tokenSeparators={"function": "select.tokenize"},
        placeholder='尝试粘贴："San Francisco, CA", New York',
    )


def select_users():
    return dac.Select(
        id="select-users-search",
        mode="multiple",
        showSearch={"filterOption": False},
        options=[],
        optionRender={"function": "dataEntrySelect.userOption"},
        placeholder="选择用户",
        style={"width": "100%"},
    )


def prefix_suffix():
    shared: dict[str, Any] = {
        "defaultValue": "lucy",
        "placeholder": "选择用户",
        "options": PERSON_OPTIONS,
        "allowClear": True,
    }
    return dac.Flex(
        [
            dac.Select(**shared, prefix="User", style={"width": 200}),
            dac.Select(
                **shared,
                suffixIcon=dac.Icon(icon="smile-outlined"),
                style={"width": 140},
            ),
            dac.Select(
                **shared,
                suffixIcon=dac.Icon(icon="meh-outlined"),
                disabled=True,
                style={"width": 140},
            ),
        ],
        wrap=True,
        gap="small",
    )


def popup_render():
    return dac.Select(
        style={"width": 300, "maxWidth": "100%"},
        placeholder="自定义下拉内容",
        popupRender={
            "function": "dataEntrySelect.addOption",
            "options": {"placeholder": "输入新选项", "label": "新增选项"},
        },
        options=[
            {"label": "jack", "value": "jack"},
            {"label": "lucy", "value": "lucy"},
        ],
    )


def hide_selected():
    options = ["Apples", "Nails", "Bananas", "Helicopters"]
    return dac.Select(
        id="select-hide-selected",
        mode="multiple",
        placeholder="已选择项将从菜单隐藏",
        value=[],
        style={"width": "100%"},
        options=[{"value": item, "label": item} for item in options],
    )


def variants():
    return dac.Flex(
        [
            dac.Select(
                variant=variant,
                defaultValue="lucy",
                options=PERSON_OPTIONS,
                style={"width": 200},
            )
            for variant in ("outlined", "filled", "borderless", "underlined")
        ],
        vertical=True,
        gap="medium",
    )


def custom_tag():
    return dac.Select(
        mode="multiple",
        tagRender={"function": "select.tagRender"},
        defaultValue=["gold", "cyan"],
        style={"width": "100%"},
        options=[{"value": color, "label": color} for color in ("gold", "lime", "green", "cyan")],
    )


def custom_label():
    return dac.Select(
        labelRender={"function": "select.labelRender"},
        defaultValue="missing",
        style={"width": "100%"},
        options=[{"label": color, "value": color} for color in ("gold", "lime", "green", "cyan")],
    )


def responsive():
    return dac.Flex(
        [
            dac.Select(
                mode="multiple",
                defaultValue=["a10", "c12", "h17", "j19", "k20"],
                style={"width": "100%"},
                options=ALPHANUMERIC_OPTIONS,
                placeholder="选择项目",
                maxTagCount="responsive",
            ),
            dac.Select(
                mode="multiple",
                defaultValue=["a10", "c12", "h17", "j19", "k20"],
                style={"width": "100%"},
                options=ALPHANUMERIC_OPTIONS,
                placeholder="选择项目",
                maxTagCount=2,
                maxTagPlaceholder=dac.Tooltip(
                    html.Span("悬停查看", className="cursor-help"),
                    title="其余选择项已折叠",
                ),
            ),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def big_data():
    return dac.Select(
        id="select-big-data-control",
        showSearch={"optionFilterProp": "label"},
        style={"width": 240},
        placeholder="搜索十万条数据",
        options=[],
    )


def status():
    return dac.Flex(
        [
            dac.Select(status="error", placeholder="错误状态", style={"width": 200}),
            dac.Select(status="warning", placeholder="警告状态", style={"width": 200}),
        ],
        vertical=True,
        gap="medium",
    )


def placement():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="select-placement-control",
                value="topLeft",
                optionType="button",
                options=[{"label": value, "value": value} for value in ("topLeft", "topRight", "bottomLeft", "bottomRight")],
                style={"width": "fit-content"},
            ),
            dac.Select(
                id="select-placement-target",
                defaultValue="HangZhou",
                style={"width": 180},
                popupMatchSelectWidth=False,
                placement="topLeft",
                options=[
                    {"value": "HangZhou", "label": "HangZhou #310000"},
                    {"value": "NingBo", "label": "NingBo #315000"},
                    {"value": "WenZhou", "label": "WenZhou #325000"},
                ],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def max_count():
    return dac.Select(
        mode="multiple",
        maxCount=3,
        defaultValue=["Ava Swift"],
        style={"width": "100%"},
        suffixIcon=dac.Flex(
            [html.Span("最多 3 项"), dac.Icon(icon="down-outlined")],
            align="center",
            gap=4,
        ),
        placeholder="请选择",
        options=[
            {"value": name, "label": name}
            for name in (
                "Ava Swift",
                "Cole Reed",
                "Mia Blake",
                "Jake Stone",
                "Lily Lane",
                "Ryan Chase",
                "Zoe Fox",
            )
        ],
    )


def semantic_style():
    options = [
        {"value": "GuangZhou", "label": "GuangZhou"},
        {"value": "ShenZhen", "label": "ShenZhen"},
    ]
    return dac.Flex(
        [
            dac.Select(
                options=options,
                classNames={"root": "rounded-lg"},
                prefix=dac.Icon(icon="meh-outlined"),
                styles={
                    "prefix": {"color": "var(--ant-color-primary)"},
                    "suffix": {"color": "var(--ant-color-primary)"},
                },
                placeholder="对象样式",
                style={"width": 300, "maxWidth": "100%"},
            ),
            dac.Select(
                options=options,
                classNames={"root": "rounded-lg"},
                prefix=dac.Icon(icon="meh-outlined"),
                styles={
                    "prefix": {"color": "var(--ant-purple)"},
                    "suffix": {"color": "var(--ant-purple)"},
                    "popup": {"root": {"border": "1px solid var(--ant-purple)"}},
                },
                placeholder="Python 样式",
                variant="filled",
                style={"width": 300, "maxWidth": "100%"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Select(
                id="select-state",
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                open=False,
                searchValue="",
                showSearch={"optionFilterProp": "label"},
                allowClear=True,
                placeholder="搜索并选择",
                options=PERSON_OPTIONS,
                style={"width": 260, "maxWidth": "100%"},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            id="select-state-output",
                            className="m-0 whitespace-pre-wrap rounded bg-[var(--ant-color-fill-quaternary)] p-4",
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


SELECT_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};







dacfuncs.select.tokenize = function (input) {
    var tokens = [];
    var regex = /"([^"]*)"|([^,\\n]+)/g;
    var match = regex.exec(input);
    while (match) {
        tokens.push((match[1] || match[2]).trim());
        match = regex.exec(input);
    }
    return tokens.filter(Boolean);
};

dacfuncs.select.popupRender = function (menu) {
    return React.createElement(
        "div",
        null,
        menu,
        React.createElement(
            "div",
            { style: { borderTop: "1px solid var(--ant-color-split)", marginTop: 8, padding: "8px 12px 4px" } },
            "自定义页脚"
        )
    );
};

dacfuncs.select.tagRender = function (props) {
    var dac = window.dash_antd_components;
    return React.createElement(
        dac.Tag,
        { color: props.value, closable: Boolean(props.closable) },
        props.label
    );
};

dacfuncs.select.labelRender = function (props) {
    return props.label ? props.value : React.createElement("span", null, "无匹配选项");
};

"""

USER_OPTION_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntrySelect = dacfuncs.dataEntrySelect || {};
dacfuncs.dataEntrySelect.userOption = function (option) {
    const {Avatar, Flex} = window.dash_antd_components;
    return React.createElement(Flex, {align: "center", gap: "small"},
        React.createElement(Avatar, {size: "small"}, option.label.charAt(0)), option.label);
};
"""

ADD_OPTION_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntrySelect = dacfuncs.dataEntrySelect || {};

function AddOption({menu, labels, select}) {
    const [text, setText] = React.useState("");
    const input = React.useRef(null);
    const {Button, Divider, Flex} = window.dash_antd_components;
    const value = text.trim();
    const exists = select.options.some(option => option.value === value);
    function add() {
        if (!value || exists) return;
        select.setProps({options: [...select.options, {label: value, value}]});
        setText("");
        input.current?.focus();
    }
    return React.createElement("div", null, menu,
        React.createElement(Divider, {style: {margin: "8px 0"}}),
        React.createElement(Flex, {gap: "small", style: {padding: "0 8px 4px"},
            onMouseDown: event => event.stopPropagation()},
            React.createElement("input", {ref: input, value: text, className: "ant-input",
                "aria-label": labels.placeholder, placeholder: labels.placeholder,
                onChange: event => setText(event.target.value),
                onKeyDown: event => {
                    if (event.key !== "Escape") event.stopPropagation();
                    if (event.key === "Enter") { event.preventDefault(); add(); }
                }}),
            React.createElement(Button, {type: "text", disabled: !value || exists,
                onMouseDown: event => event.preventDefault(), onClick: add}, labels.label)));
}

dacfuncs.dataEntrySelect.addOption = function (menu, labels, context) {
    return React.createElement(AddOption, {menu, labels, select: context.props});
};
"""

COORDINATE_CALLBACK = """@app.callback(
    Output("select-city", "options"),
    Output("select-city", "value"),
    Input("select-province", "value"),
)
def update_cities(province):
    cities = CITY_DATA[province]
    return [{"label": city, "value": city} for city in cities], cities[0]
"""

HIDE_SELECTED_CALLBACK = """@app.callback(
    Output("select-hide-selected", "options"),
    Input("select-hide-selected", "value"),
)
def hide_selected_options(selected):
    options = ["Apples", "Nails", "Bananas", "Helicopters"]
    selected = selected or []
    return [{"label": item, "value": item} for item in options if item not in selected]
"""

PLACEMENT_CALLBACK = """@app.callback(
    Output("select-placement-target", "placement"),
    Input("select-placement-control", "value"),
)
def update_select_placement(placement):
    return placement
"""

STATE_CALLBACK = """@app.callback(
    Output("select-state-output", "code"),
    Input("select-state", "value"),
    Input("select-state", "searchValue"),
    Input("select-state", "open"),
    Input("select-state", "n_blur"),
)
def show_select_state(value, search_value, open_, n_blur):
    return (
        f"value={value!r}\\n"
        f"searchValue={search_value!r}\\n"
        f"open={open_!r}, n_blur={n_blur}"
    )
"""

DEMOS = (
    DemoSpec("select-basic", "select", "基本使用", "基本选择、禁用、加载和可清除状态", basic),
    DemoSpec("select-search", "select", "带搜索框", "使用 showSearch 配置选项字段搜索", search),
    DemoSpec(
        "select-search-filter-option",
        "select",
        "自定义搜索",
        "使用 showSearch 配置按 label 字段过滤，无需浏览器函数。",
        custom_search,
        javascript=SELECT_JS,
    ),
    DemoSpec(
        "select-search-multi-field",
        "select",
        "多字段搜索",
        "同时按照 label 和自定义字段进行匹配",
        multi_field_search,
    ),
    DemoSpec("select-multiple", "select", "多选", "选择多个选项并支持清除", multiple),
    DemoSpec("select-size", "select", "三种大小", "展示大、中、小三种选择框尺寸", sizes),
    DemoSpec(
        "select-option-render",
        "select",
        "自定义下拉选项",
        "使用 Python 构建选项 label，并保留搜索文本与选中标签。",
        option_render,
        javascript=SELECT_JS,
    ),
    DemoSpec(
        "select-search-sort",
        "select",
        "带排序的搜索",
        "使用 Python sorted 预先排序选项，再由 Select 处理搜索。",
        search_sort,
        javascript=SELECT_JS,
    ),
    DemoSpec("select-tags", "select", "标签", "输入内容创建新标签", tags),
    DemoSpec("select-optgroup", "select", "分组", "使用嵌套 options 对选项分组", option_group),
    DemoSpec(
        "select-coordinate",
        "select",
        "联动",
        "选择省份后同步更新城市选项和当前值",
        coordinate,
        python_callback=COORDINATE_CALLBACK,
    ),
    DemoSpec(
        "select-label-in-value",
        "select",
        "获得选项的文本",
        "labelInValue 让 value 同时包含选项值和文本",
        label_in_value,
    ),
    DemoSpec(
        "select-automatic-tokenization",
        "select",
        "自动分词",
        "使用分隔符数组将输入内容拆分为标签",
        automatic_tokenization,
    ),
    DemoSpec(
        "select-custom-tokenization",
        "select",
        "自定义分词",
        "使用命名函数将带引号的粘贴文本拆分为标签",
        custom_tokenization,
        javascript=SELECT_JS,
    ),
    DemoSpec(
        "select-users",
        "select",
        "搜索用户",
        "使用本地模拟演示防抖、加载状态和过期响应丢弃。",
        select_users,
        javascript=USER_OPTION_JS,
        python_callback=USER_SEARCH_CALLBACK,
    ),
    DemoSpec("select-suffix", "select", "前后缀", "自定义选择框的 prefix 和 suffixIcon", prefix_suffix),
    DemoSpec(
        "select-custom-popup",
        "select",
        "扩展菜单",
        "在下拉菜单中输入新选项，按回车或点击按钮添加。",
        popup_render,
        javascript=ADD_OPTION_JS,
    ),
    DemoSpec(
        "select-hide-selected",
        "select",
        "隐藏已选择选项",
        "使用 Dash 回调从菜单中移除已经选择的项目",
        hide_selected,
        python_callback=HIDE_SELECTED_CALLBACK,
    ),
    DemoSpec("select-variant", "select", "形态变体", "展示四种选择框形态", variants),
    DemoSpec(
        "select-custom-tag",
        "select",
        "自定义选择标签",
        "通过 tagRender 自定义多选标签",
        custom_tag,
        javascript=SELECT_JS,
    ),
    DemoSpec(
        "select-custom-label",
        "select",
        "自定义选中标签",
        "labelRender 可为不存在的选项提供回填内容",
        custom_label,
        javascript=SELECT_JS,
    ),
    DemoSpec(
        "select-responsive",
        "select",
        "响应式 maxTagCount",
        "自动或固定折叠超出空间的标签",
        responsive,
    ),
    DemoSpec(
        "select-big-data",
        "select",
        "大数据",
        "虚拟滚动流畅展示十万条选项",
        big_data,
        python_callback=(
            "app.clientside_callback(\n"
            f'    """{BIG_DATA_CALLBACK_JS}""",\n'
            '    Output("select-big-data-control", "options"),\n'
            '    Input("select-big-data-control", "id"),\n'
            ")"
        ),
    ),
    DemoSpec("select-status", "select", "自定义状态", "展示错误和警告校验状态", status),
    DemoSpec(
        "select-placement",
        "select",
        "弹出位置",
        "切换下拉菜单相对选择框的位置",
        placement,
        python_callback=PLACEMENT_CALLBACK,
    ),
    DemoSpec("select-max-count", "select", "最大选中数量", "限制多选模式下最多选择三项", max_count),
    DemoSpec(
        "select-style-class",
        "select",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "select-dash-state",
        "select",
        "Dash 状态回调",
        "读取当前值、搜索文本、展开状态和失焦次数",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
