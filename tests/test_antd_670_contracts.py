import json
from importlib import import_module
from pathlib import Path

import dash_antd_components as dac

ROOT = Path(__file__).resolve().parents[1]


def test_antd_670_generated_python_contracts():
    components = [
        dac.BorderBeam(items=[{"color": "#1677ff", "size": 60}, {"color": "#52c41a", "lineWidth": 2}]),
        dac.Text("Loading", shimmer={"duration": (1, 2)}),
        dac.InputNumber(value=1, allowClear={"label": "Clear", "tabIndex": -1}, n_clear=0),
        dac.Select(suffix={"function": "test.suffix"}, autoComplete="off"),
        dac.ConfigProvider(autoComplete={"allowClear": {"disabled": True}}),
        dac.ConfigProvider(popupMatchSelectWidth=320),
        dac.Sider(breakpoint="xxxl"),
        dac.Form(labelAlign="start"),
        dac.FormItem(labelAlign="end"),
        dac.Cascader(checkStrictly=True),
        dac.CascaderPanel(checkStrictly=True),
        dac.Listy(rowKey={"function": "test.key"}, scrollWidth=600, rowHoverable=False),
        dac.Space(align="stretch"),
        dac.Slider(ariaDescribedByForHandle=["start-help", "end-help"]),
        dac.CheckboxGroup(classNames={"root": "group", "itemLabel": "label"}),
        dac.RadioGroup(styles={"itemLabel": {"color": "red"}}),
        dac.Tabs(more={"open": True}),
        dac.Table(expandable={"showExpandAll": True}, expandedAll=False),
        dac.Pagination(recommendPage=2),
    ]
    for component in components:
        json.dumps(component.to_plotly_json())
    package = json.loads((ROOT / "package.json").read_text())
    assert package["dependencies"]["antd"] == "^6.7.5"
    assert package["devDependencies"]["react"] == "18.3.1"


def test_antd_675_semantic_slots():
    for component, slot in (("Cascader", "clear"), ("InputNumber", "action")):
        module = import_module(f"dash_antd_components.{component}")
        assert slot in module.SemanticClassNamesType.__annotations__
        assert slot in module.SemanticStylesType.__annotations__


def test_picker_metadata_accepts_new_slots_and_components():
    for component_type in (dac.DatePicker, dac.DateRangePicker, dac.TimePicker, dac.TimeRangePicker):
        component = component_type(
            suffix=dac.Icon(icon="calendar-outlined"),
            allowClear={"label": "Clear", "tabIndex": -1, "disabled": False},
            components={"nowButton": {"function": "test.now"}, "okButton": {"function": "test.ok"}},
        )
        props = component.to_plotly_json()["props"]
        assert props["allowClear"]["tabIndex"] == -1
        assert "suffix" in component._children_props
        assert {"nowButton", "okButton", "input", "date", "time"} <= component_type.Components.__annotations__.keys()
