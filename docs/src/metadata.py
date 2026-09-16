"""Metadata supplied by the local or installed component distribution."""

from __future__ import annotations

import json
from importlib.metadata import version as package_version
from importlib.resources import files
from typing import Any, cast

import dash_antd_components as dac


def _json_resource(name: str) -> dict[str, Any]:
    resource = files(dac).joinpath(name)
    return cast(dict[str, Any], json.loads(resource.read_text(encoding="utf-8")))


def component_api_metadata() -> dict[str, Any]:
    """Return the generated Dash component metadata."""
    return _json_resource("metadata.json")


PACKAGE_METADATA = _json_resource("package-info.json")
LIBRARY_VERSION = dac.__version__
ANTD_VERSION = str(PACKAGE_METADATA["dependencies"]["antd"]).lstrip("^~")
DASH_VERSION = package_version("dash")
FASTAPI_VERSION = package_version("fastapi")

PERSISTED_PROPS_BY_COMPONENT: dict[str, tuple[str, ...]] = {
    "AutoComplete": ("value",),
    "Calendar": ("value",),
    "Card": ("activeTabKey",),
    "Cascader": ("value",),
    "CascaderPanel": ("value",),
    "CheckableTag": ("checked",),
    "CheckableTagGroup": ("value",),
    "Checkbox": ("checked",),
    "CheckboxGroup": ("value",),
    "Collapse": ("activeKey",),
    "ColorPicker": ("value",),
    "ConfigProvider": ("theme",),
    "DatePicker": ("value",),
    "DateRangePicker": ("value",),
    "DirectoryTree": ("selectedKeys", "checkedKeys", "expandedKeys"),
    "Drawer": ("open",),
    "Image": ("open",),
    "ImagePreviewGroup": ("open", "current"),
    "Input": ("value",),
    "InputNumber": ("value",),
    "Link": ("editableText",),
    "LunarCalendar": ("value",),
    "Mentions": ("value",),
    "Menu": ("selectedKeys", "openKeys"),
    "Modal": ("open",),
    "OTPInput": ("value",),
    "Pagination": ("current", "pageSize"),
    "Paragraph": ("editableText",),
    "PasswordInput": ("value",),
    "Popconfirm": ("open",),
    "Popover": ("open",),
    "Radio": ("checked",),
    "X6": ("data",),
    "RadioGroup": ("value",),
    "Rate": ("value",),
    "SearchInput": ("value",),
    "Segmented": ("value",),
    "Select": ("value",),
    "Sider": ("collapsed",),
    "Slider": ("value",),
    "Splitter": ("sizes", "collapsed"),
    "Steps": ("current",),
    "Switch": ("checked",),
    "Table": ("selectedRowKeys", "expandedRowKeys"),
    "Tabs": ("activeKey",),
    "Text": ("editableText",),
    "TextAreaInput": ("value",),
    "TimePicker": ("value",),
    "TimeRangePicker": ("value",),
    "Title": ("editableText",),
    "Tooltip": ("open",),
    "Tour": ("open", "current"),
    "Transfer": ("targetKeys",),
    "Tree": ("selectedKeys", "checkedKeys", "expandedKeys"),
    "TreeSelect": ("value",),
    "Upload": ("fileList",),
    "UploadDragger": ("fileList",),
}
