from copy import deepcopy
from typing import cast

import dash_antd_components as dac
from dash_antd_components.X6 import X6DataType

from ...spec import DemoSpec

DATA = {
    "cells": [
        {"id": "input", "shape": "rect", "x": 40, "y": 100, "width": 120, "height": 48, "label": "数据输入"},
        {"id": "process", "shape": "rect", "x": 240, "y": 100, "width": 120, "height": 48, "label": "数据处理"},
        {"id": "output", "shape": "rect", "x": 440, "y": 100, "width": 120, "height": 48, "label": "结果输出"},
        {"id": "input-process", "shape": "edge", "source": "input", "target": "process"},
        {"id": "process-output", "shape": "edge", "source": "process", "target": "output"},
    ]
}


def basic():
    return dac.X6(data=cast(X6DataType, DATA), style={"height": 400})


def connections():
    data = deepcopy(DATA)
    data["cells"] = data["cells"][:3]
    for node in data["cells"]:
        node["ports"] = {
            "groups": {
                side: {
                    "position": side,
                    "attrs": {"circle": {"r": 5, "magnet": True, "stroke": "#1677ff", "fill": "#fff"}},
                }
                for side in ("left", "right")
            },
            "items": [{"id": "in", "group": "left"}, {"id": "out", "group": "right"}],
        }
    return dac.X6(
        data=cast(X6DataType, data),
        options={"connecting": {"snap": True, "allowNode": False, "allowMulti": False}},
        plugins={"transform": {"resizing": True, "rotating": False}, "clipboard": True},
        style={"height": 400},
    )


def persistence():
    return dac.Flex(
        [
            dac.Button("重置", id="x6-reset"),
            dac.X6(
                id="x6-editor",
                data=cast(X6DataType, DATA),
                persistence=True,
                persistence_type="session",
                clear_on_unhover=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(id="x6-output", language="json", theme="system"),
                    }
                ]
            ),
        ],
        vertical=True,
        gap="middle",
    )


CALLBACK = """app.clientside_callback(
    "(data, selectedData) => JSON.stringify({data, selectedData}, null, 2)",
    Output("x6-output", "code"),
    Input("x6-editor", "data"),
    Input("x6-editor", "selectedData"),
)

@app.callback(
    Output("x6-editor", "data"),
    Input("x6-reset", "n_clicks"),
    prevent_initial_call=True,
)
def reset_diagram(n_clicks):
    return DATA
"""

DEMOS = (
    DemoSpec("x6-basic", "x6", "基础流程图", "拖动节点编辑流程，使用工具栏撤销、重做与调整视图。", basic),
    DemoSpec("x6-connections", "x6", "连接桩与节点编辑", "拖动连接桩建立连线，选中节点后调整尺寸，支持复制与粘贴。", connections),
    DemoSpec(
        "x6-persistence",
        "x6",
        "编辑与持久化",
        "编辑结果通过 data 回传，并在当前浏览器会话中保存；重置按钮恢复初始流程。",
        persistence,
        python_callback=CALLBACK,
        source="dash",
    ),
)
