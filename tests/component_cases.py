from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from dash import html

import dash_antd_components as dac

ASSETS_FOLDER = str(Path(__file__).with_name("assets"))
IMAGE_DATA_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24'%3E"
    "%3Crect width='24' height='24' fill='%231677ff'/%3E%3C/svg%3E"
)


SPECIAL_PROPS: dict[str, dict[str, Any]] = {
    "Alert": {"title": "Alert"},
    "Anchor": {"items": [{"key": "anchor", "href": "#component-gallery", "title": "Anchor"}]},
    "AutoComplete": {"options": [{"value": "alpha"}], "style": {"width": 160}},
    "BackTop": {"visibilityHeight": 0, "style": {"position": "static"}},
    "Breadcrumb": {"items": [{"title": "Home"}, {"title": "Current"}]},
    "Calendar": {"fullscreen": False},
    "G2": {"style": {"height": 180}},
    "Infographic": {"style": {"height": 180}},
    "S2": {"style": {"height": 180}},
    "Carousel": {"dotPlacement": "bottom"},
    "Cascader": {"options": [{"value": "a", "label": "A"}], "style": {"width": 160}},
    "CascaderPanel": {"options": [{"value": "a", "label": "A"}]},
    "CheckableTag": {"checked": False},
    "CheckableTagGroup": {"options": [{"label": "One", "value": "one"}]},
    "Checkbox": {"checked": False},
    "CheckboxGroup": {"options": [{"label": "One", "value": "one"}]},
    "Collapse": {"items": [{"key": "one", "label": "One", "children": "Content"}]},
    "ColorPicker": {"value": "#1677ff"},
    "DatePicker": {"value": "2026-07-17"},
    "DateRangePicker": {"value": ["2026-07-17", "2026-07-18"]},
    "Descriptions": {"items": [{"key": "one", "label": "Label", "children": "Value"}]},
    "DirectoryTree": {"treeData": [{"key": "one", "title": "Node"}]},
    "DragDropProvider": {"eventTypes": ["dragStart", "dragEnd"]},
    "DragOverlay": {"children": "Dragging"},
    "Draggable": {"dragId": "draggable-one"},
    "Drawer": {"open": False, "title": "Drawer"},
    "Droppable": {"dropId": "droppable-one"},
    "Dropdown": {"menu": {"items": [{"key": "one", "label": "One"}]}},
    "ECharts": {"style": {"height": 180}},
    "EventSource": {"url": "/test-events", "immediate": False},
    "FloatButton": {
        "style": {"position": "static"},
        "tooltip": {"title": "Float button tooltip", "placement": "left"},
    },
    "Icon": {"icon": "smile-outlined"},
    "IconFont": {"scriptUrl": [], "type": "icon-test"},
    "ImgCrop": {"children": dac.Upload("Upload", beforeUpload={"function": "testBeforeUpload"})},
    "Image": {"src": IMAGE_DATA_URI, "width": 24},
    "Input": {"value": "Input"},
    "InputNumber": {"value": 1},
    "OTPInput": {"value": "123456"},
    "PasswordInput": {"value": "secret"},
    "SearchInput": {"value": "search"},
    "TextAreaInput": {"value": "textarea"},
    "Markdown": {"content": "# Markdown"},
    "Listy": {
        "items": [{"id": "one", "children": dac.Text("List item")}],
        "height": 80,
        "rowKey": "id",
    },
    "Masonry": {
        "columns": 2,
        "items": [
            {"key": "one", "data": 30, "children": html.Div("One", style={"height": 30})},
            {"key": "two", "data": 45, "children": html.Div("Two", style={"height": 45})},
        ],
    },
    "Mentions": {"options": [{"value": "ant", "label": "ant"}]},
    "Menu": {"items": [{"key": "one", "label": "One"}]},
    "Message": {"content": "Message"},
    "Modal": {"open": False, "title": "Modal"},
    "ModalConfirm": {"title": "Confirm", "open": False},
    "Notification": {"title": "Notification", "operation": "destroy"},
    "TopProgress": {"spinning": False},
    "Pagination": {"total": 20, "current": 1},
    "Popconfirm": {"title": "Confirm?", "open": False},
    "Popover": {"title": "Popover", "content": "Content", "open": False},
    "Prism": {"code": "print('hello')", "language": "python"},
    "Progress": {"percent": 50},
    "QRCode": {"value": "https://dash.plotly.com"},
    "Radio": {"checked": False, "value": "one"},
    "RadioGroup": {"options": [{"label": "One", "value": "one"}], "value": "one"},
    "Rate": {"value": 3},
    "Segmented": {"options": ["One", "Two"], "value": "One"},
    "Select": {"options": [{"label": "One", "value": "one"}], "value": "one", "style": {"width": 160}},
    "Slider": {"value": 30},
    "Splitter": {"style": {"height": 80, "width": 260}},
    "Sortable": {"sortableId": "sortable-one", "index": 0},
    "Statistic": {"value": 42},
    "StatisticTimer": {"type": "countdown", "value": int(time.time() * 1000) + 60_000},
    "Steps": {"current": 0, "items": [{"title": "One"}, {"title": "Two"}]},
    "Switch": {"checked": False},
    "Table": {
        "columns": [{"title": "Name", "dataIndex": "name", "key": "name"}],
        "dataSource": [{"key": "1", "name": "Dash"}],
        "pagination": False,
    },
    "Tabs": {"activeKey": "one", "items": [{"key": "one", "label": "One", "children": "Content"}]},
    "TimePicker": {"value": "12:30:00"},
    "TimeRangePicker": {"value": ["12:00:00", "13:00:00"]},
    "Tour": {"open": False, "steps": [{"title": "Step", "description": "Description"}]},
    "Transfer": {"dataSource": [{"key": "one", "title": "One"}], "targetKeys": []},
    "Tree": {"treeData": [{"key": "one", "title": "Node"}]},
    "TreeSelect": {"treeData": [{"value": "one", "title": "Node"}], "style": {"width": 160}},
    "Upload": {"fileList": [], "beforeUpload": {"function": "testBeforeUpload"}},
    "Watermark": {"content": "Dash"},
}


REQUIRED_PROPS: dict[str, dict[str, Any]] = {
    "ECharts": {
        "options": {
            "xAxis": {"type": "category", "data": ["A", "B"]},
            "yAxis": {"type": "value"},
            "series": [{"type": "bar", "data": [1, 2]}],
        }
    },
    "G2": {
        "options": {
            "type": "interval",
            "data": [{"category": "A", "value": 1}, {"category": "B", "value": 2}],
            "encode": {"x": "category", "y": "value"},
        }
    },
    "Infographic": {
        "options": (
            "infographic list-row-simple-horizontal-arrow\ndata\n  lists\n"
            "    - label One\n      desc First\n    - label Two\n      desc Second"
        )
    },
    "S2": {
        "dataCfg": {
            "fields": {"rows": ["region"], "columns": ["type"], "values": ["value"]},
            "data": [{"region": "East", "type": "Sales", "value": 100}],
        }
    },
    "CountUp": {"end": 100},
    "CountDown": {"date": int(time.time() * 1000) + 60_000},
    "Draggable": {"dragId": "draggable-one"},
    "Droppable": {"dropId": "droppable-one"},
    "EventSource": {"url": "/test-events", "immediate": False},
    "FormList": {"name": "users", "render": {"function": "testFormList"}},
    "Icon": {"icon": "smile-outlined"},
    "IconFont": {"scriptUrl": [], "type": "icon-test"},
    "ImgCrop": {"children": dac.Upload("Upload", beforeUpload={"function": "testBeforeUpload"})},
    "Listy": {"rowKey": "id"},
    "QRCode": {"value": "Dash"},
    "Segmented": {"options": ["One"]},
    "StatisticTimer": {"type": "countdown"},
    "Sortable": {"sortableId": "sortable-one", "index": 0},
}


CHILDREN_COMPONENTS = {
    "AlertErrorBoundary",
    "App",
    "Avatar",
    "BackTop",
    "BorderBeam",
    "Button",
    "Card",
    "CardGrid",
    "Carousel",
    "CheckableTag",
    "Checkbox",
    "Col",
    "CollapsePanel",
    "ConfigProvider",
    "Content",
    "Divider",
    "DragDropProvider",
    "DragOverlay",
    "Draggable",
    "Drawer",
    "Droppable",
    "Dropdown",
    "Empty",
    "Flex",
    "FloatButton",
    "Footer",
    "Form",
    "FormErrorList",
    "FormItem",
    "Header",
    "HappyProvider",
    "ImgCrop",
    "Layout",
    "Link",
    "MenuItem",
    "MenuItemGroup",
    "Modal",
    "SplitterPanel",
    "Paragraph",
    "Popconfirm",
    "Popover",
    "RadioButton",
    "Result",
    "Ribbon",
    "Row",
    "Sider",
    "Skeleton",
    "Space",
    "AddonSpace",
    "CompactSpace",
    "Spin",
    "Splitter",
    "Sortable",
    "SubMenu",
    "TabPane",
    "Tag",
    "Text",
    "TimelineItem",
    "Title",
    "Tooltip",
    "Typography",
    "Upload",
    "Watermark",
}


def component_id(name: str) -> str:
    return f"component-{name.lower()}"


def _available_properties(name: str) -> set[str]:
    component = getattr(dac, name)(**REQUIRED_PROPS.get(name, {}))
    return set(component.available_properties)


def make_target(name: str):  # noqa: C901
    component_class = getattr(dac, name)
    properties = _available_properties(name)
    kwargs = {**REQUIRED_PROPS.get(name, {}), **SPECIAL_PROPS.get(name, {})}

    if "id" in properties:
        kwargs["id"] = component_id(name)
    if "className" in properties:
        kwargs.setdefault("className", f"test-component test-{name.lower()}")
    if "hidden" in properties:
        kwargs.setdefault("hidden", False)
    if name in CHILDREN_COMPONENTS and "children" in properties and "children" not in kwargs:
        kwargs["children"] = html.Span(name)

    if name == "FloatButtonGroup":
        kwargs["children"] = dac.FloatButton(style={"position": "static"})
    elif name == "ImagePreviewGroup":
        kwargs["children"] = dac.Image(src=IMAGE_DATA_URI, width=24)
    elif name == "FormProvider":
        kwargs["children"] = dac.Form(dac.FormItem(dac.Input(value="value"), label="Field"))
    elif name == "RadioButton":
        kwargs["children"] = "Radio button"
    elif name == "MenuItemGroup":
        kwargs["title"] = "Group"
        kwargs["children"] = dac.MenuItem("Grouped item", key="grouped-item")
    elif name == "SubMenu":
        kwargs["title"] = "Submenu"
        kwargs["children"] = dac.MenuItem("Submenu item", key="submenu-item")
    elif name == "TreeNode":
        kwargs.update(title="Tree node", nodeKey="tree-node")
    elif name == "TreeSelectNode":
        kwargs.update(title="Tree select node", nodeKey="tree-select-node", value="tree-select-node")

    return component_class(**kwargs)


def wrap_target(name: str, target):  # noqa: C901
    if name == "Col":
        return dac.Row(target)
    if name in {"Header", "Content", "Footer", "Sider"}:
        return dac.Layout(target)
    if name == "SplitterPanel":
        return dac.Splitter(target, style={"height": 80})
    if name in {"CardGrid", "CardMeta"}:
        return dac.Card(target)
    if name == "CollapsePanel":
        return dac.Collapse(target)
    if name == "TimelineItem":
        return dac.Timeline(target)
    if name == "TreeNode":
        return dac.Tree(target)
    if name == "TreeSelectNode":
        return dac.TreeSelect(target, style={"width": 160})
    if name == "RadioButton":
        return dac.RadioGroup(target)
    if name in {"FormItem", "FormList", "FormErrorList"}:
        return dac.Form(target)
    if name in {"MenuDivider", "MenuItem", "MenuItemGroup", "SubMenu"}:
        return dac.Menu(target)
    if name == "TabPane":
        return html.Div(
            [
                dac.Tabs(items=[{"key": "component-tab", "label": "Tab", "children": "Content"}]),
                target,
            ]
        )
    if name == "AddonSpace":
        return dac.Space(target)
    if name == "ThemeToken":
        return dac.ConfigProvider(target)
    if name == "TableColumn":
        return dac.Table(target, dataSource=[{"key": "one", "value": "One"}], pagination=False)
    if name == "TableColumnGroup":
        return dac.Table(target, dataSource=[{"key": "one", "value": "One"}], pagination=False)
    if name == "TableSummaryCell":
        summary = dac.TableSummary(dac.TableSummaryRow(target))
        return dac.Table(
            id=f"context-{component_id(name)}",
            columns=[{"title": "Value", "dataIndex": "value"}],
            dataSource=[{"key": "one", "value": "One"}],
            pagination=False,
            summary=summary,
        )
    if name == "TableSummaryRow":
        return dac.Table(
            id=f"context-{component_id(name)}",
            columns=[{"title": "Value", "dataIndex": "value"}],
            dataSource=[{"key": "one", "value": "One"}],
            pagination=False,
            summary=dac.TableSummary(target),
        )
    if name == "TableSummary":
        return dac.Table(
            id=f"context-{component_id(name)}",
            columns=[{"title": "Value", "dataIndex": "value"}],
            dataSource=[{"key": "one", "value": "One"}],
            pagination=False,
            summary=target,
        )
    return target


def make_case(name: str):
    return wrap_target(name, make_target(name))


def collect_component_types(value: Any) -> set[str]:
    if hasattr(value, "to_plotly_json"):
        descriptor = value.to_plotly_json()
        found = {descriptor["type"]} if descriptor.get("namespace") == "dash_antd_components" else set()
        found.update(collect_component_types(descriptor.get("props", {})))
        return found
    if isinstance(value, dict):
        found: set[str] = set()
        for item in value.values():
            found.update(collect_component_types(item))
        return found
    if isinstance(value, (list, tuple)):
        found: set[str] = set()
        for item in value:
            found.update(collect_component_types(item))
        return found
    return set()
