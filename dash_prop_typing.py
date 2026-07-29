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
function_reference_prop = _static_type("typing.Dict[str, typing.Any]")
function_or_bool_prop = _static_type("typing.Union[bool, typing.Dict[str, typing.Any]]")
json_value_prop = _static_type(
    "typing.Union[str, NumberType, bool, typing.Dict[str, typing.Any], typing.Sequence[typing.Any]]"
)
json_sequence_prop = _static_type("typing.Sequence[typing.Any]")
item_sequence_prop = _static_type("typing.Sequence[typing.Dict[str, typing.Any]]")
masonry_item_sequence_prop = _static_type("typing.Sequence[typing.Union[ComponentType, typing.Dict[str, typing.Any]]]")
option_sequence_prop = _static_type("typing.Sequence[typing.Union[str, NumberType, typing.Dict[str, typing.Any]]]")
key_sequence_prop = _static_type("typing.Sequence[typing.Union[str, NumberType]]")
string_sequence_prop = _static_type("typing.Sequence[str]")
number_sequence_prop = _static_type("typing.Sequence[NumberType]")
string_or_number_prop = _static_type("typing.Union[str, NumberType]")
string_or_string_sequence_prop = _static_type("typing.Union[str, typing.Sequence[str]]")
bool_or_string_sequence_prop = _static_type("typing.Union[bool, typing.Sequence[str]]")
string_or_key_sequence_prop = _static_type(
    "typing.Union[str, NumberType, typing.Sequence[typing.Union[str, NumberType]]]"
)
component_sequence_prop = _static_type("typing.Sequence[ComponentType]")
component_or_mapping_prop = _static_type("typing.Union[ComponentType, typing.Dict[str, typing.Any]]")
react_node_or_mapping_prop = _static_type(
    "typing.Union[ComponentType, str, NumberType, bool, typing.Dict[str, typing.Any]]"
)
component_or_string_sequence_prop = _static_type("typing.Union[ComponentType, str, typing.Sequence[str]]")
number_or_breakpoint_mapping_prop = _static_type("typing.Union[NumberType, typing.Dict[str, NumberType]]")
string_or_string_mapping_prop = _static_type("typing.Union[str, typing.Dict[str, str]]")
string_or_mapping_prop = _static_type("typing.Union[str, typing.Dict[str, typing.Any]]")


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


custom_imports: dict[str, list[str]] = {}


custom_props: dict[str, dict[str, TypeGenerator]] = {
    "*": _with_style({}),
    "Alert": _with_semantic_styles({"closable": bool_or_mapping_prop}),
    "App": _with_semantic_styles({"message": mapping_prop, "notification": mapping_prop}),
    "BorderBeam": _with_semantic_styles({"color": string_or_string_sequence_prop}),
    "Button": _with_semantic_styles({}),
    "Card": _with_semantic_styles({"actions": component_sequence_prop}),
    "FloatButton": _with_semantic_styles({}),
    "Typography": _with_semantic_styles({}),
    "Link": _with_semantic_styles({}),
    "Input": _with_semantic_styles({"value": json_value_prop, "onPressEnter": function_reference_prop}),
    "InputNumber": _with_semantic_styles(
        {
            "value": string_or_number_prop,
            "formatter": function_reference_prop,
            "parser": function_reference_prop,
        }
    ),
    "OTPInput": _with_style({"value": json_value_prop}),
    "PasswordInput": _with_style({"value": json_value_prop}),
    "SearchInput": _with_style({"value": json_value_prop}),
    "TextAreaInput": _with_style({"value": json_value_prop}),
    "Paragraph": _with_semantic_styles({}),
    "Text": _with_semantic_styles({}),
    "Title": _with_semantic_styles({}),
    "Breadcrumb": _with_semantic_styles({"items": item_sequence_prop}),
    "Collapse": _with_semantic_styles({"activeKey": string_or_key_sequence_prop}),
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
    "Menu": _with_semantic_styles({"items": item_sequence_prop}),
    "Tabs": _with_semantic_styles(
        {
            "items": item_sequence_prop,
            "addIcon": react_node_or_mapping_prop,
            "removeIcon": react_node_or_mapping_prop,
            "moreIcon": react_node_or_mapping_prop,
            "tabBarExtraContent": json_value_prop,
        }
    ),
    "Space": _with_style({"size": space_size_prop}),
    "AutoComplete": _with_semantic_styles(
        {
            "defaultValue": json_value_prop,
            "filterOption": function_or_bool_prop,
            "showSearch": bool_or_mapping_prop,
            "selectedValue": json_value_prop,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Cascader": _with_semantic_styles(
        {
            "displayRender": function_reference_prop,
            "fieldNames": mapping_prop,
            "value": json_value_prop,
            "options": item_sequence_prop,
        }
    ),
    "CascaderPanel": _with_style({"value": json_value_prop}),
    "CheckboxGroup": _with_style({"value": json_sequence_prop}),
    "ColorPicker": _with_semantic_styles({"presets": item_sequence_prop, "value": json_value_prop}),
    "DatePicker": _with_semantic_styles(
        {
            "placeholder": string_or_string_sequence_prop,
            "format": json_value_prop,
            "renderExtraFooter": function_reference_prop,
            "showTime": bool_or_mapping_prop,
            "disabledDate": function_reference_prop,
            "disabledTime": function_reference_prop,
            "presets": item_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "DateRangePicker": _with_style(
        {
            "placeholder": string_or_string_sequence_prop,
            "format": json_value_prop,
            "value": json_value_prop,
        }
    ),
    "Form": _with_semantic_styles(
        {
            "labelCol": mapping_prop,
            "wrapperCol": mapping_prop,
            "feedbackIcons": mapping_prop,
            "scrollToFirstError": bool_or_mapping_prop,
            "validateMessages": mapping_prop,
        }
    ),
    "FormItem": _with_semantic_styles(
        {
            "initialValue": json_value_prop,
            "tooltip": component_or_mapping_prop,
            "labelCol": mapping_prop,
            "wrapperCol": mapping_prop,
            "normalize": function_reference_prop,
            "shouldUpdate": function_or_bool_prop,
        }
    ),
    "Mentions": _with_semantic_styles(
        {
            "prefix": string_or_string_sequence_prop,
            "filterOption": function_or_bool_prop,
            "getPopupContainer": function_reference_prop,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Radio": _with_semantic_styles(
        {
            "radioValue": json_value_prop,
            "defaultValue": json_value_prop,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "RadioButton": _with_style({"value": json_value_prop}),
    "RadioGroup": _with_style({"value": json_value_prop}),
    "Rate": _with_semantic_styles({"characterRender": function_reference_prop, "value": json_value_prop}),
    "Select": _with_semantic_styles(
        {
            "defaultValue": json_value_prop,
            "filterOption": function_or_bool_prop,
            "filterSort": function_reference_prop,
            "optionRender": function_reference_prop,
            "optionLabelRender": function_reference_prop,
            "popupRender": function_reference_prop,
            "tagRender": function_reference_prop,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Slider": _with_semantic_styles(
        {
            "range": bool_or_mapping_prop,
            "marks": mapping_prop,
            "tooltip": mapping_prop,
        }
    ),
    "TimePicker": _with_semantic_styles(
        {
            "placeholder": string_or_string_sequence_prop,
            "cellRender": function_reference_prop,
            "disabledTime": function_reference_prop,
            "value": json_value_prop,
        }
    ),
    "TimeRangePicker": _with_style(
        {
            "placeholder": string_or_string_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "Transfer": _with_semantic_styles(
        {
            "dataSource": item_sequence_prop,
            "targetKeys": key_sequence_prop,
            "selectedKeys": key_sequence_prop,
            "defaultTargetKeys": key_sequence_prop,
            "defaultSelectedKeys": key_sequence_prop,
            "titles": string_sequence_prop,
            "operations": string_sequence_prop,
            "filterOption": function_reference_prop,
            "footer": function_reference_prop,
            "listStyle": mapping_prop,
            "locale": mapping_prop,
            "operationStyle": mapping_prop,
            "pagination": bool_or_mapping_prop,
            "render": function_reference_prop,
            "selectAllLabels": component_sequence_prop,
        }
    ),
    "TreeSelect": _with_semantic_styles(
        {
            "treeData": item_sequence_prop,
            "defaultValue": json_value_prop,
            "fieldNames": mapping_prop,
            "filterTreeNode": function_or_bool_prop,
            "loadData": function_reference_prop,
            "treeDataSimpleMode": bool_or_mapping_prop,
            "treeLine": bool_or_mapping_prop,
            "treeTitleRender": function_reference_prop,
            "value": json_value_prop,
        }
    ),
    "TreeSelectNode": _with_style({"value": json_value_prop}),
    "Upload": _with_semantic_styles(
        {
            "fileList": item_sequence_prop,
            "defaultFileList": item_sequence_prop,
            "beforeUpload": function_reference_prop,
            "customRequest": function_reference_prop,
            "data": mapping_prop,
            "iconRender": function_reference_prop,
            "itemRender": function_reference_prop,
            "progress": mapping_prop,
            "showUploadList": bool_or_mapping_prop,
        }
    ),
    "Descriptions": _with_semantic_styles({"column": number_or_breakpoint_mapping_prop}),
    "DirectoryTree": _with_semantic_styles({"checkedKeys": json_value_prop}),
    "Progress": _with_semantic_styles(
        {
            "success": mapping_prop,
            "strokeColor": string_or_string_mapping_prop,
            "format": function_reference_prop,
            "size": json_value_prop,
            "rounding": function_reference_prop,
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
            "getContainer": function_reference_prop,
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
            "getContainer": function_reference_prop,
            "rootStyle": mapping_prop,
            "focusable": bool_or_mapping_prop,
            "modalRender": function_reference_prop,
        }
    ),
    "ModalConfirm": _with_semantic_styles({"okButtonProps": mapping_prop, "cancelButtonProps": mapping_prop}),
    "Notification": _with_semantic_styles({"closable": bool_or_mapping_prop}),
    "Popconfirm": _with_semantic_styles(
        {
            "okButtonProps": mapping_prop,
            "cancelButtonProps": mapping_prop,
            "trigger": string_or_string_sequence_prop,
            "getPopupContainer": function_reference_prop,
            "align": mapping_prop,
        }
    ),
    "EventSource": _with_style(
        {
            "headers": mapping_prop,
            "body": json_value_prop,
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
}
