"""Custom Python annotations used by ``dash-generate-components``.

Dash calls each registered generator with the extracted prop metadata, component
name, and prop name. Keep overrides limited to types that the standard Dash
generator cannot recover from the TypeScript metadata.
"""

from collections.abc import Callable
from typing import Any, TypeAlias

TypeInfo: TypeAlias = dict[str, Any]
TypeGenerator: TypeAlias = Callable[[TypeInfo, str, str], str]


def _static_type(annotation: str) -> TypeGenerator:
    def generate_type(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
        return annotation

    return generate_type


mapping_prop = _static_type("typing.Dict[str, typing.Any]")
bool_or_mapping_prop = _static_type("typing.Union[bool, typing.Dict[str, typing.Any]]")
function_props = _static_type("FunctionPropsType")
function_props_or_bool = _static_type("typing.Union[bool, FunctionPropsType]")
json_value_prop = _static_type("typing.Union[str, NumberType, bool, typing.Dict[str, typing.Any], typing.Sequence[typing.Any]]")
json_sequence_prop = _static_type("typing.Sequence[typing.Any]")
item_sequence_prop = _static_type("typing.Sequence[typing.Dict[str, typing.Any]]")
date_picker_preset_sequence_prop = _static_type("typing.Sequence[DatePickerPresetType]")
time_picker_preset_sequence_prop = _static_type("typing.Sequence[TimePickerPresetType]")
masonry_item_sequence_prop = _static_type("typing.Sequence[typing.Union[ComponentType, typing.Dict[str, typing.Any]]]")
option_sequence_prop = _static_type("typing.Sequence[typing.Union[str, NumberType, typing.Dict[str, typing.Any]]]")
key_sequence_prop = _static_type("typing.Sequence[typing.Union[str, NumberType]]")
string_sequence_prop = _static_type("typing.Sequence[str]")
number_sequence_prop = _static_type("typing.Sequence[NumberType]")
string_or_number_prop = _static_type("typing.Union[str, NumberType]")
string_or_string_sequence_prop = _static_type("typing.Union[str, typing.Sequence[str]]")
string_or_mapping_sequence_prop = _static_type(
    "typing.Union[str, typing.Sequence[typing.Dict[str, typing.Union[str, NumberType]]]]"
)
bool_or_string_sequence_prop = _static_type("typing.Union[bool, typing.Sequence[str]]")
bool_or_bool_sequence_prop = _static_type("typing.Union[bool, typing.Sequence[bool]]")
string_or_key_sequence_prop = _static_type("typing.Union[str, NumberType, typing.Sequence[typing.Union[str, NumberType]]]")
component_sequence_prop = _static_type("typing.Sequence[ComponentType]")
component_or_mapping_prop = _static_type("typing.Union[ComponentType, typing.Dict[str, typing.Any]]")
react_node_or_mapping_prop = _static_type("typing.Union[ComponentType, str, NumberType, bool, typing.Dict[str, typing.Any]]")
react_node_or_function_props = _static_type("typing.Union[ComponentType, str, NumberType, bool, FunctionPropsType]")
component_or_string_sequence_prop = _static_type("typing.Union[ComponentType, str, typing.Sequence[str]]")
number_or_breakpoint_mapping_prop = _static_type("typing.Union[NumberType, typing.Dict[str, NumberType]]")
avatar_size_prop = _static_type(
    "typing.Union[NumberType, typing.Literal['small', 'medium', 'default', 'large'], typing.Dict[str, NumberType]]"
)
string_or_string_mapping_prop = _static_type("typing.Union[str, typing.Dict[str, str]]")
string_or_mapping_prop = _static_type("typing.Union[str, typing.Dict[str, typing.Any]]")
slider_marks_prop = _static_type(
    "typing.Dict[typing.Union[str, NumberType], typing.Union[ComponentType, typing.Dict[str, typing.Any]]]"
)
table_sorter_result_prop = _static_type("typing.Union[TableSorterResult, typing.Sequence[TableSorterResult]]")

_MENU_TYPE_IMPORTS = """from dash.development.base_component import ComponentType as DashComponentType

MenuItemType = TypedDict(
    "MenuItemType",
    {
        "key": typing.Union[str, NumberType],
        "label": NotRequired[DashComponentType],
        "icon": NotRequired[DashComponentType],
        "extra": NotRequired[DashComponentType],
        "danger": NotRequired[bool],
        "disabled": NotRequired[bool],
        "title": NotRequired[str],
        "href": NotRequired[str],
        "target": NotRequired[str],
        "refresh": NotRequired[bool],
        "style": NotRequired[typing.Dict[str, typing.Any]],
    },
)
SubMenuType = TypedDict(
    "SubMenuType",
    {
        "key": str,
        "label": NotRequired[DashComponentType],
        "icon": NotRequired[DashComponentType],
        "children": typing.Sequence["ItemType"],
        "disabled": NotRequired[bool],
        "popupClassName": NotRequired[str],
        "popupOffset": NotRequired[typing.Tuple[NumberType, NumberType]],
        "popupStyle": NotRequired[typing.Dict[str, typing.Any]],
        "theme": NotRequired[Literal["light", "dark"]],
        "popupRender": NotRequired[typing.Dict[str, typing.Any]],
        "style": NotRequired[typing.Dict[str, typing.Any]],
    },
)
MenuItemGroupType = TypedDict(
    "MenuItemGroupType",
    {
        "type": Literal["group"],
        "label": NotRequired[DashComponentType],
        "children": NotRequired[typing.Sequence["ItemType"]],
    },
)
MenuDividerType = TypedDict(
    "MenuDividerType",
    {
        "type": Literal["divider"],
        "dashed": NotRequired[bool],
    },
)
ItemType = typing.Union[
    MenuItemType,
    SubMenuType,
    MenuItemGroupType,
    MenuDividerType,
    None,
]"""
menu_item_sequence_prop = _static_type("typing.Sequence[ItemType]")

_FUNCTION_PROPS_TYPE_IMPORTS = """FunctionPropsType = TypedDict(
    "FunctionPropsType",
    {
        "function": str,
        "options": NotRequired[typing.Dict[str, typing.Any]],
    },
)"""

_DATE_PICKER_TYPE_IMPORTS = """import datetime
from dash.development.base_component import ComponentType as DashComponentType

DatePresetValueType = typing.Union[
    str,
    datetime.date,
    datetime.datetime,
    typing.Sequence[typing.Optional[typing.Union[str, datetime.date, datetime.datetime]]],
    typing.Dict[str, typing.Any],
]
DatePickerPresetType = TypedDict(
    "DatePickerPresetType",
    {
        "label": typing.Union[DashComponentType, str, NumberType],
        "value": DatePresetValueType,
    },
)"""

_TIME_PICKER_TYPE_IMPORTS = """import datetime
from dash.development.base_component import ComponentType as DashComponentType

TimePresetValueType = typing.Union[
    str,
    datetime.time,
    datetime.datetime,
    typing.Sequence[typing.Optional[typing.Union[str, datetime.time, datetime.datetime]]],
    typing.Dict[str, typing.Any],
]
TimePickerPresetType = TypedDict(
    "TimePickerPresetType",
    {
        "label": typing.Union[DashComponentType, str, NumberType],
        "value": TimePresetValueType,
    },
)"""

_TABLE_SORTER_RESULT_TYPE_IMPORTS = """TableSorterResult = TypedDict(
    "TableSorterResult",
    {
        "column": NotRequired[typing.Dict[str, typing.Any]],
        "order": NotRequired[typing.Optional[Literal["ascend", "descend"]]],
        "field": NotRequired[typing.Union[str, NumberType, typing.Sequence[typing.Union[str, NumberType]]]],
        "columnKey": NotRequired[typing.Union[str, NumberType]],
    },
)"""


def space_size_prop(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
    value = "typing.Union[typing.Literal['small', 'medium', 'large'], NumberType]"
    return f"typing.Union[{value}, typing.Tuple[{value}, {value}]]"


def _with_style(props: dict[str, TypeGenerator]) -> dict[str, TypeGenerator]:
    return {"style": mapping_prop, **props}


def _with_semantic_styles(props: dict[str, TypeGenerator]) -> dict[str, TypeGenerator]:
    return {
        "classNames": mapping_prop,
        "styles": mapping_prop,
        **_with_style(props),
    }


custom_imports: dict[str, list[str]] = {
    "DatePicker": [_DATE_PICKER_TYPE_IMPORTS],
    "DateRangePicker": [_DATE_PICKER_TYPE_IMPORTS],
    "TimePicker": [_TIME_PICKER_TYPE_IMPORTS],
    "TimeRangePicker": [_TIME_PICKER_TYPE_IMPORTS],
    "Menu": [_MENU_TYPE_IMPORTS],
    "Table": [_TABLE_SORTER_RESULT_TYPE_IMPORTS],
}


custom_props: dict[str, dict[str, TypeGenerator]] = {
    "*": _with_style({}),
    "Alert": _with_semantic_styles({"closable": bool_or_mapping_prop}),
    "App": _with_semantic_styles({"message": mapping_prop, "notification": mapping_prop}),
    "Avatar": _with_semantic_styles({"size": avatar_size_prop}),
    "AvatarGroup": _with_semantic_styles({"size": avatar_size_prop}),
    "BorderBeam": _with_semantic_styles({"color": string_or_mapping_sequence_prop}),
    "Button": _with_semantic_styles({}),
    "Card": _with_semantic_styles({"actions": component_sequence_prop}),
    "FloatButton": _with_semantic_styles({}),
    "Typography": _with_semantic_styles({}),
    "Link": _with_semantic_styles({}),
    "Input": _with_semantic_styles({"value": json_value_prop}),
    "InputNumber": _with_semantic_styles(
        {
            "value": string_or_number_prop,
            "formatter": function_props,
            "parser": function_props,
        }
    ),
    "OTPInput": _with_style(
        {
            "value": json_value_prop,
            "separator": react_node_or_mapping_prop,
        }
    ),
    "PasswordInput": _with_style({"value": json_value_prop}),
    "SearchInput": _with_style(
        {
            "value": json_value_prop,
            "enterButton": react_node_or_mapping_prop,
        }
    ),
    "TextAreaInput": _with_style(
        {
            "value": json_value_prop,
            "autoSize": bool_or_mapping_prop,
        }
    ),
    "Paragraph": _with_semantic_styles({}),
    "Text": _with_semantic_styles({}),
    "Title": _with_semantic_styles({}),
    "Breadcrumb": _with_semantic_styles({}),
    "Collapse": _with_semantic_styles(
        {
            "activeKey": string_or_key_sequence_prop,
            "expandIcon": react_node_or_function_props,
        }
    ),
    "Dropdown": _with_semantic_styles({"arrow": bool_or_mapping_prop, "menu": mapping_prop}),
    "Masonry": _with_semantic_styles({"items": masonry_item_sequence_prop}),
    "MasonryItem": _with_style({"data": json_value_prop}),
    "Markdown": _with_style(
        {
            "components": mapping_prop,
            "config": mapping_prop,
            "dompurifyConfig": mapping_prop,
            "streaming": mapping_prop,
            "disableDefaultStyles": bool_or_string_sequence_prop,
        }
    ),
    "Menu": _with_semantic_styles({"items": menu_item_sequence_prop}),
    "Tabs": _with_semantic_styles(
        {
            "addIcon": react_node_or_mapping_prop,
            "removeIcon": react_node_or_mapping_prop,
            "moreIcon": react_node_or_mapping_prop,
        }
    ),
    "Space": _with_style({"size": space_size_prop}),
    "AutoComplete": _with_semantic_styles(
        {
            "defaultValue": json_value_prop,
            "showSearch": bool_or_mapping_prop,
            "selectedValue": json_value_prop,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Cascader": _with_semantic_styles(
        {
            "displayRender": function_props,
            "fieldNames": mapping_prop,
            "value": json_value_prop,
            "options": item_sequence_prop,
        }
    ),
    "CascaderPanel": _with_style({"value": json_value_prop}),
    "CheckboxGroup": _with_style({"value": json_sequence_prop}),
    "ColorPicker": _with_semantic_styles(
        {
            "defaultValue": json_value_prop,
            "value": json_value_prop,
        }
    ),
    "DatePicker": _with_semantic_styles(
        {
            "placeholder": string_or_string_sequence_prop,
            "format": json_value_prop,
            "renderExtraFooter": react_node_or_function_props,
            "showTime": bool_or_mapping_prop,
            "disabledDate": function_props,
            "disabledTime": function_props,
            "presets": date_picker_preset_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "DateRangePicker": _with_style(
        {
            "placeholder": string_or_string_sequence_prop,
            "format": json_value_prop,
            "renderExtraFooter": react_node_or_function_props,
            "presets": date_picker_preset_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "Form": _with_semantic_styles(
        {
            "initialValues": mapping_prop,
            "labelCol": mapping_prop,
            "wrapperCol": mapping_prop,
            "feedbackIcons": mapping_prop,
            "scrollToFirstError": bool_or_mapping_prop,
            "validateMessages": mapping_prop,
            "values": mapping_prop,
        }
    ),
    "FormItem": _with_semantic_styles(
        {
            "initialValue": json_value_prop,
            "tooltip": component_or_mapping_prop,
            "labelCol": mapping_prop,
            "wrapperCol": mapping_prop,
            "normalize": function_props,
            "shouldUpdate": function_props_or_bool,
        }
    ),
    "Mentions": _with_semantic_styles(
        {
            "prefix": string_or_string_sequence_prop,
            "filterOption": function_props_or_bool,
            "getPopupContainer": function_props,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Radio": _with_semantic_styles({"value": json_value_prop}),
    "RadioButton": _with_style({"value": json_value_prop}),
    "RadioGroup": _with_style({"value": json_value_prop}),
    "Rate": _with_semantic_styles({"characterRender": function_props, "value": json_value_prop}),
    "Select": _with_semantic_styles(
        {
            "defaultValue": json_value_prop,
            "filterOption": function_props_or_bool,
            "filterSort": function_props,
            "optionRender": function_props,
            "popupRender": function_props,
            "tagRender": function_props,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Slider": _with_semantic_styles(
        {
            "disabled": bool_or_bool_sequence_prop,
            "range": bool_or_mapping_prop,
            "marks": slider_marks_prop,
            "tooltip": mapping_prop,
        }
    ),
    "TimePicker": _with_semantic_styles(
        {
            "placeholder": string_or_string_sequence_prop,
            "cellRender": function_props,
            "disabledTime": function_props,
            "renderExtraFooter": react_node_or_function_props,
            "presets": time_picker_preset_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "TimeRangePicker": _with_style(
        {
            "placeholder": string_or_string_sequence_prop,
            "renderExtraFooter": react_node_or_function_props,
            "presets": time_picker_preset_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "Transfer": _with_semantic_styles(
        {
            "dataSource": item_sequence_prop,
            "targetKeys": key_sequence_prop,
            "selectedKeys": key_sequence_prop,
            "filterOption": function_props,
            "footer": react_node_or_function_props,
            "locale": mapping_prop,
            "pagination": bool_or_mapping_prop,
            "render": function_props,
            "selectAllLabels": component_sequence_prop,
        }
    ),
    "TreeSelect": _with_semantic_styles(
        {
            "treeData": item_sequence_prop,
            "defaultValue": json_value_prop,
            "fieldNames": mapping_prop,
            "filterTreeNode": function_props_or_bool,
            "loadData": function_props,
            "treeDataSimpleMode": bool_or_mapping_prop,
            "treeLine": bool_or_mapping_prop,
            "treeTitleRender": function_props,
            "value": json_value_prop,
        }
    ),
    "TreeSelectNode": _with_style({"value": json_value_prop}),
    "Upload": _with_semantic_styles(
        {
            "fileList": item_sequence_prop,
            "defaultFileList": item_sequence_prop,
            "beforeUpload": function_props,
            "customRequest": function_props,
            "data": mapping_prop,
            "iconRender": function_props,
            "itemRender": function_props,
            "progress": mapping_prop,
            "showUploadList": bool_or_mapping_prop,
        }
    ),
    "UploadDragger": _with_semantic_styles(
        {
            "fileList": item_sequence_prop,
            "defaultFileList": item_sequence_prop,
            "beforeUpload": function_props,
            "customRequest": function_props,
            "data": mapping_prop,
            "progress": mapping_prop,
            "showUploadList": bool_or_mapping_prop,
        }
    ),
    "Descriptions": _with_semantic_styles({"column": number_or_breakpoint_mapping_prop}),
    "QRCode": _with_semantic_styles({"statusRender": react_node_or_function_props}),
    "Table": _with_semantic_styles(
        {
            "footer": react_node_or_function_props,
            "sorter": table_sorter_result_prop,
            "title": react_node_or_function_props,
        }
    ),
    "DirectoryTree": _with_semantic_styles({"checkedKeys": json_value_prop}),
    "Progress": _with_semantic_styles(
        {
            "success": mapping_prop,
            "strokeColor": string_or_string_mapping_prop,
            "format": function_props,
            "size": json_value_prop,
            "rounding": function_props,
        }
    ),
    "Skeleton": _with_semantic_styles(
        {
            "avatar": bool_or_mapping_prop,
            "title": bool_or_mapping_prop,
            "paragraph": bool_or_mapping_prop,
        }
    ),
    "Tree": _with_semantic_styles({"checkedKeys": json_value_prop}),
    "Watermark": _with_semantic_styles(
        {
            "content": component_or_string_sequence_prop,
            "font": mapping_prop,
            "gap": number_sequence_prop,
            "offset": number_sequence_prop,
        }
    ),
    "Drawer": _with_semantic_styles(
        {
            "resizable": bool_or_mapping_prop,
            "closable": bool_or_mapping_prop,
            "mask": bool_or_mapping_prop,
            "focusable": bool_or_mapping_prop,
            "getContainer": function_props,
            "rootStyle": mapping_prop,
        }
    ),
    "Modal": _with_semantic_styles(
        {
            "closable": bool_or_mapping_prop,
            "mask": bool_or_mapping_prop,
            "width": string_or_number_prop,
            "okButtonProps": mapping_prop,
            "cancelButtonProps": mapping_prop,
            "getContainer": function_props,
            "rootStyle": mapping_prop,
            "focusable": bool_or_mapping_prop,
            "modalRender": function_props,
        }
    ),
    "ModalConfirm": _with_semantic_styles({"okButtonProps": mapping_prop, "cancelButtonProps": mapping_prop}),
    "Notification": _with_semantic_styles({"closable": bool_or_mapping_prop}),
    "Popconfirm": _with_semantic_styles(
        {
            "okButtonProps": mapping_prop,
            "cancelButtonProps": mapping_prop,
            "trigger": string_or_string_sequence_prop,
            "getPopupContainer": function_props,
            "align": mapping_prop,
        }
    ),
    "EventSource": _with_style(
        {
            "headers": mapping_prop,
            "body": json_value_prop,
        }
    ),
    "Chart": _with_style(
        {
            "figure": mapping_prop,
            "config": mapping_prop,
        }
    ),
    "DragDropProvider": _with_style(
        {
            "dragEvent": mapping_prop,
            "eventTypes": string_sequence_prop,
        }
    ),
    "Draggable": _with_style({"data": mapping_prop}),
    "Droppable": _with_style(
        {
            "data": mapping_prop,
            "accept": string_or_key_sequence_prop,
        }
    ),
    "Sortable": _with_style(
        {
            "data": mapping_prop,
            "accept": string_or_key_sequence_prop,
        }
    ),
    "DragOverlay": _with_style({"dropAnimation": mapping_prop}),
}


_CONFIG_PROVIDER_MAPPING_PROPS = (
    "locale",
    "alert",
    "affix",
    "anchor",
    "app",
    "avatar",
    "badge",
    "borderBeam",
    "breadcrumb",
    "calendar",
    "card",
    "cardMeta",
    "carousel",
    "cascader",
    "checkbox",
    "collapse",
    "colorPicker",
    "datePicker",
    "descriptions",
    "divider",
    "drawer",
    "dropdown",
    "empty",
    "flex",
    "floatButton",
    "floatButtonGroup",
    "form",
    "image",
    "input",
    "inputNumber",
    "inputPassword",
    "inputSearch",
    "otp",
    "layout",
    "list",
    "masonry",
    "mentions",
    "menu",
    "message",
    "modal",
    "notification",
    "pagination",
    "popconfirm",
    "popover",
    "progress",
    "qrcode",
    "radio",
    "rangePicker",
    "rate",
    "result",
    "ribbon",
    "segmented",
    "select",
    "skeleton",
    "slider",
    "space",
    "spin",
    "splitter",
    "statistic",
    "steps",
    "switch",
    "table",
    "tabs",
    "tag",
    "textArea",
    "timePicker",
    "timeline",
    "tooltip",
    "tour",
    "transfer",
    "tree",
    "treeSelect",
    "typography",
    "upload",
    "watermark",
)

custom_props["ConfigProvider"] = {
    **dict.fromkeys(_CONFIG_PROVIDER_MAPPING_PROPS, mapping_prop),
    "locale": string_or_mapping_prop,
    "renderEmpty": react_node_or_function_props,
}

for _component_name, _component_props in custom_props.items():
    if any(
        generator in {function_props, function_props_or_bool, react_node_or_function_props}
        for generator in _component_props.values()
    ):
        custom_imports.setdefault(_component_name, []).append(_FUNCTION_PROPS_TYPE_IMPORTS)
