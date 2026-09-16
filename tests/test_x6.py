import inspect
import json
import typing

import dash_antd_components as dac


def test_x6_data_and_async_resource():
    component = dac.X6(data={"cells": [{"id": "a", "shape": "rect", "data": {"nested": [1, 2]}}]}, persistence=True)
    assert json.loads(json.dumps(component.to_plotly_json()))["props"]["data"]["cells"][0]["data"] == {"nested": [1, 2]}
    assert any(item.get("relative_package_path") == "async-x6.js" and item.get("async") for item in dac._js_dist)
    from dash_antd_components.X6 import X6DataType

    assert X6DataType in typing.get_args(inspect.signature(dac.X6.__init__).parameters["data"].annotation)


def test_x6_demos_and_persistence_metadata():
    from docs.src.layouts.extensions.x6.layout import DATA, DEMOS
    from docs.src.metadata import PERSISTED_PROPS_BY_COMPONENT
    from docs.src.utils.i18n import localize_component

    assert PERSISTED_PROPS_BY_COMPONENT["X6"] == ("data",)
    assert len({cell["id"] for cell in DATA["cells"]}) == len(DATA["cells"])
    assert len(DEMOS) == 3
    for demo in DEMOS:
        assert demo.layout() is not None
    translated = localize_component(DATA, "en_US")
    assert translated["cells"][0]["label"] == "Data Input"
    assert DATA["cells"][0]["label"] == "数据输入"
