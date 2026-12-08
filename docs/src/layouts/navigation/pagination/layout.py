from __future__ import annotations

from typing import Any

import dash_antd_components as dac

from ...spec import DemoSpec

PAGINATION_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.pagination = dacfuncs.pagination || {};

dacfuncs.pagination.totalItems = function (total, _range, options) {
    return options.prefix + " " + total + " " + options.suffix;
};

dacfuncs.pagination.rangeItems = function (total, range, options) {
    return range[0] + "-" + range[1] + " / " + total + " " + options.suffix;
};

dacfuncs.pagination.itemRender = function (_page, type, originalElement, options) {
    if (type === "prev") {
        return React.createElement("a", null, options.previous);
    }
    if (type === "next") {
        return React.createElement("a", null, options.next);
    }
    return originalElement;
};

dacfuncs.pagination.sizeChanger = function (props, options) {
    return React.createElement(
        "input",
        {
            type: "number",
            defaultValue: props.value,
            disabled: props.disabled,
            className: props.className,
            "aria-label": options.label,
            min: 1,
            step: 1,
            style: {
                width: 100, padding: "4px 8px",
                border: "1px solid var(--ant-color-border, #d9d9d9)",
                borderRadius: "var(--ant-border-radius, 6px)",
                background: "var(--ant-color-bg-container, white)",
                color: "var(--ant-color-text, inherit)",
            },
            onBlur: function ({currentTarget}) {
                const value = currentTarget.valueAsNumber;
                const valid = Number.isSafeInteger(value) && value > 0;
                currentTarget.value = valid ? value : props.value;
                if (valid && value !== props.value) props.onChange(value);
            },
            onKeyDown: function (event) {
                if (event.key === "Enter") event.currentTarget.blur();
            },
        }
    );
};

"""

TOTAL_ITEMS = {
    "function": "pagination.totalItems",
    "options": {"prefix": "总计", "suffix": "条数据"},
}


def basic():
    return dac.Pagination(total=50)


def align():
    return dac.Flex(
        [
            dac.Pagination(align="start", total=50),
            dac.Pagination(align="center", total=50),
            dac.Pagination(align="end", total=50),
        ],
        vertical=True,
        gap="medium",
    )


def more():
    return dac.Pagination(defaultCurrent=6, total=500)


def changer():
    return dac.Flex(
        [
            dac.Pagination(showSizeChanger=True, defaultCurrent=3, total=500),
            dac.Pagination(showSizeChanger=True, defaultCurrent=3, total=500, disabled=True),
        ],
        vertical=True,
        gap="medium",
    )


def custom_size_changer():
    return dac.Pagination(
        defaultCurrent=3,
        total=500,
        showSizeChanger=True,
        components={"sizeChanger": {"function": "pagination.sizeChanger", "options": {"label": "每页条目数"}}},
    )


def jumper():
    return dac.Flex(
        [
            dac.Pagination(showQuickJumper=True, defaultCurrent=2, total=500),
            dac.Pagination(showQuickJumper=True, defaultCurrent=2, total=500, disabled=True),
        ],
        vertical=True,
        gap="medium",
    )


def sizes():
    return dac.Flex(
        [
            dac.Divider("小尺寸", titlePlacement="start"),
            dac.Pagination(size="small", total=50),
            dac.Pagination(size="small", total=50, showSizeChanger=True, showQuickJumper=True),
            dac.Pagination(size="small", total=50, showTotal=TOTAL_ITEMS),
            dac.Pagination(
                size="small",
                total=50,
                disabled=True,
                showTotal=TOTAL_ITEMS,
                showSizeChanger=True,
                showQuickJumper=True,
            ),
            dac.Divider("大尺寸", titlePlacement="start"),
            dac.Pagination(size="large", total=50),
            dac.Pagination(size="large", total=50, showSizeChanger=True, showQuickJumper=True),
            dac.Pagination(size="large", total=50, showTotal=TOTAL_ITEMS),
            dac.Pagination(
                size="large",
                total=50,
                disabled=True,
                showTotal=TOTAL_ITEMS,
                showSizeChanger=True,
                showQuickJumper=True,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def simple():
    return dac.Flex(
        [
            dac.Pagination(simple=True, defaultCurrent=2, total=50),
            dac.Pagination(simple={"readOnly": True}, defaultCurrent=2, total=50),
            dac.Pagination(disabled=True, simple=True, defaultCurrent=2, total=50),
        ],
        vertical=True,
        gap="medium",
    )


def controlled():
    return dac.Pagination(id="pagination-controlled-demo", current=3, total=50)


def total():
    return dac.Flex(
        [
            dac.Pagination(
                total=85,
                showTotal=TOTAL_ITEMS,
                defaultPageSize=20,
            ),
            dac.Pagination(
                total=85,
                showTotal={
                    "function": "pagination.rangeItems",
                    "options": {"suffix": "条数据"},
                },
                defaultPageSize=20,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def all_features():
    return dac.Pagination(
        total=85,
        showSizeChanger=True,
        showQuickJumper=True,
        showTotal=TOTAL_ITEMS,
    )


def item_render():
    return dac.Pagination(
        total=500,
        itemRender={
            "function": "pagination.itemRender",
            "options": {"previous": "上一页", "next": "下一页"},
        },
    )


def semantic_style():
    shared: dict[str, Any] = {
        "total": 500,
        "classNames": {"root": "border-2 border-dashed border-[#ccc] p-2"},
    }
    return dac.Flex(
        [
            dac.Pagination(
                **shared,
                styles={"item": {"borderRadius": 999}},
            ),
            dac.Pagination(
                **shared,
                size="small",
                styles={"item": {"backgroundColor": "rgba(200, 200, 200, 0.3)", "marginInlineEnd": 4}},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Pagination(
                id="pagination-state-demo",
                current=2,
                pageSize=10,
                persistence=True,
                persisted_props=["current", "pageSize"],
                persistence_type="local",
                total=200,
                showSizeChanger=True,
            ),
            dac.Text(
                "current=2, pageSize=10, pageSize=0",
                id="pagination-state-output",
                type="secondary",
            ),
        ],
        vertical=True,
        gap=12,
    )


STATE_CALLBACK = """
@app.callback(
    Output("pagination-state-output", "children"),
    Input("pagination-state-demo", "current"),
    Input("pagination-state-demo", "pageSize"),
)
def show_pagination_state(current, page_size):
    return f"current={current}, pageSize={page_size}"
"""


DEMOS = (
    DemoSpec("pagination-basic", "pagination", "基本", "基础分页器", basic),
    DemoSpec("pagination-align", "pagination", "对齐", "设置分页器的对齐位置", align),
    DemoSpec("pagination-more", "pagination", "更多", "展示更多页码", more),
    DemoSpec("pagination-changer", "pagination", "改变每页条目数", "切换每页显示的条目数", changer),
    DemoSpec("pagination-jumper", "pagination", "快速跳转", "快速跳转到指定页面", jumper),
    DemoSpec("pagination-size", "pagination", "尺寸", "使用小尺寸或大尺寸分页器", sizes),
    DemoSpec("pagination-simple", "pagination", "简洁", "使用简洁分页模式", simple),
    DemoSpec("pagination-controlled", "pagination", "受控", "使用 current 控制当前页", controlled),
    DemoSpec(
        "pagination-total",
        "pagination",
        "总数",
        "通过 showTotal 显示数据总量和当前范围",
        total,
        javascript=PAGINATION_JS,
    ),
    DemoSpec("pagination-all", "pagination", "全部展示", "展示分页器的全部功能", all_features),
    DemoSpec(
        "pagination-item-render",
        "pagination",
        "自定义上一页和下一页",
        "通过 itemRender 自定义页项内容",
        item_render,
        javascript=PAGINATION_JS,
    ),
    DemoSpec(
        "pagination-custom-size-changer",
        "pagination",
        "定制组件",
        "通过 components.sizeChanger 使用数字输入框，输入任意正整数作为每页条目数",
        custom_size_changer,
        javascript=PAGINATION_JS,
    ),
    DemoSpec(
        "pagination-style-class",
        "pagination",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "pagination-dash-state",
        "pagination",
        "Dash 状态回调",
        "通过受控属性监听当前页和每页条目数",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
