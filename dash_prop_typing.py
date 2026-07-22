"""Custom Python type hints used by ``dash-generate-components``.

Dash imports this module while generating the Python component classes.  The
React metadata is still the source of truth; these overrides only handle
JSON-safe Ant Design props whose TypeScript definitions are too generic for
react-docgen to translate into useful Python annotations.
"""


def mapping_prop(*_):
    """A JSON object with component-specific keys."""
    return "typing.Dict[str, typing.Any]"


def bool_or_mapping_prop(*_):
    """A boolean shorthand or an options object."""
    return "typing.Union[bool, typing.Dict[str, typing.Any]]"


def function_reference_prop(*_):
    """A named browser function reference, optionally with extra options."""
    return "typing.Dict[str, typing.Any]"


def function_or_bool_prop(*_):
    """A boolean switch or a named browser function reference."""
    return "typing.Union[bool, typing.Dict[str, typing.Any]]"


def json_value_prop(*_):
    """A JSON-serializable controlled value."""
    return "typing.Union[str, NumberType, bool, typing.Dict[str, typing.Any], typing.Sequence[typing.Any]]"


def json_sequence_prop(*_):
    """A sequence of JSON-serializable values."""
    return "typing.Sequence[typing.Any]"


def item_sequence_prop(*_):
    """Ant Design's common ``items``/``dataSource`` object sequence."""
    return "typing.Sequence[typing.Dict[str, typing.Any]]"


def option_sequence_prop(*_):
    """Options accepted as scalar values or option objects."""
    return "typing.Sequence[typing.Union[str, NumberType, typing.Dict[str, typing.Any]]]"


def key_sequence_prop(*_):
    """Component keys accepted as strings or numbers."""
    return "typing.Sequence[typing.Union[str, NumberType]]"


def string_sequence_prop(*_):
    return "typing.Sequence[str]"


def number_sequence_prop(*_):
    return "typing.Sequence[NumberType]"


def string_or_number_prop(*_):
    return "typing.Union[str, NumberType]"


def string_or_string_sequence_prop(*_):
    return "typing.Union[str, typing.Sequence[str]]"


def string_or_key_sequence_prop(*_):
    return "typing.Union[str, NumberType, typing.Sequence[typing.Union[str, NumberType]]]"


def row_gutter_prop(*_):
    """Responsive Row gutter: scalar, pair, or breakpoint mapping."""
    return "typing.Union[NumberType, typing.Sequence[NumberType], typing.Dict[str, NumberType]]"


def component_sequence_prop(*_):
    return "typing.Sequence[ComponentType]"


def component_or_mapping_prop(*_):
    return "typing.Union[ComponentType, typing.Dict[str, typing.Any]]"


def component_or_string_sequence_prop(*_):
    return "typing.Union[ComponentType, str, typing.Sequence[str]]"


def number_or_breakpoint_mapping_prop(*_):
    return "typing.Union[NumberType, typing.Dict[str, NumberType]]"


def string_or_string_mapping_prop(*_):
    return "typing.Union[str, typing.Dict[str, str]]"


def string_or_mapping_prop(*_):
    return "typing.Union[str, typing.Dict[str, typing.Any]]"


def _with_semantic_styles(props):
    """Add the common Ant Design semantic DOM customization props."""
    return {
        "classNames": mapping_prop,
        "styles": mapping_prop,
        "style": mapping_prop,
        **props,
    }


# Imports can be supplied per component when a custom type references an
# external class.  All types below use names already emitted by Dash.
custom_imports = {}


custom_props = {
    "*": _with_semantic_styles({}),
    # General and typography
    "Alert": _with_semantic_styles({"closable": bool_or_mapping_prop}),
    "App": _with_semantic_styles({"message": mapping_prop, "notification": mapping_prop}),
    "BorderBeam": _with_semantic_styles({"color": string_or_string_sequence_prop}),
    "Button": _with_semantic_styles({"onClick": function_reference_prop}),
    "Card": _with_semantic_styles({"actions": component_sequence_prop}),
    "FloatButton": _with_semantic_styles({"badge": mapping_prop}),
    "Icon": _with_semantic_styles({"twoToneColor": string_or_string_sequence_prop}),
    "Typography": _with_semantic_styles({}),
    "Link": _with_semantic_styles(
        {
            "copyable": bool_or_mapping_prop,
            "editable": bool_or_mapping_prop,
        }
    ),
    "Input": _with_semantic_styles({"value": json_value_prop, "onPressEnter": function_reference_prop}),
    "InputNumber": _with_semantic_styles(
        {
            "value": string_or_number_prop,
            "defaultValue": string_or_number_prop,
            "formatter": function_reference_prop,
            "parser": function_reference_prop,
        }
    ),
    "InputOTP": _with_semantic_styles({"value": json_value_prop}),
    "InputPassword": _with_semantic_styles({"value": json_value_prop}),
    "InputSearch": _with_semantic_styles({"value": json_value_prop}),
    "InputTextArea": _with_semantic_styles({"value": json_value_prop}),
    "Paragraph": _with_semantic_styles(
        {
            "copyable": bool_or_mapping_prop,
            "editable": bool_or_mapping_prop,
            "ellipsis": bool_or_mapping_prop,
        }
    ),
    "Text": _with_semantic_styles(
        {
            "copyable": bool_or_mapping_prop,
            "editable": bool_or_mapping_prop,
            "ellipsis": bool_or_mapping_prop,
        }
    ),
    "Title": _with_semantic_styles(
        {
            "copyable": bool_or_mapping_prop,
            "editable": bool_or_mapping_prop,
            "ellipsis": bool_or_mapping_prop,
        }
    ),
    # Layout and navigation
    "Breadcrumb": _with_semantic_styles({"items": item_sequence_prop}),
    "Collapse": _with_semantic_styles({"activeKey": string_or_key_sequence_prop}),
    "Dropdown": _with_semantic_styles({"arrow": bool_or_mapping_prop, "menu": mapping_prop}),
    "Masonry": _with_semantic_styles({"items": item_sequence_prop}),
    "Menu": _with_semantic_styles({"items": item_sequence_prop}),
    "Row": _with_semantic_styles({"gutter": row_gutter_prop}),
    # Data entry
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
    "CascaderPanel": _with_semantic_styles({"value": json_value_prop}),
    "CheckboxGroup": _with_semantic_styles({"value": json_sequence_prop, "options": option_sequence_prop}),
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
    "DateRangePicker": _with_semantic_styles(
        {
            "placeholder": string_or_string_sequence_prop,
            "format": json_value_prop,
            "renderExtraFooter": function_reference_prop,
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
    "RadioButton": _with_semantic_styles({"value": json_value_prop}),
    "RadioGroup": _with_semantic_styles({"value": json_value_prop, "options": option_sequence_prop}),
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
    "TimeRangePicker": _with_semantic_styles(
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
    "TreeSelectNode": _with_semantic_styles({"value": json_value_prop}),
    "Upload": _with_semantic_styles(
        {
            "fileList": item_sequence_prop,
            "defaultFileList": item_sequence_prop,
            "beforeUpload": function_reference_prop,
            "customRequest": function_reference_prop,
            "data": mapping_prop,
            "headers": mapping_prop,
            "iconRender": function_reference_prop,
            "itemRender": function_reference_prop,
            "progress": mapping_prop,
            "showUploadList": bool_or_mapping_prop,
        }
    ),
    # Data display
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
    # Feedback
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
    # Extensions
    "EventSource": _with_semantic_styles(
        {
            "headers": mapping_prop,
            "body": json_value_prop,
            "events": string_sequence_prop,
        }
    ),
}


_CONFIG_PROVIDER_MAPPING_PROPS = (
    "locale",
    "theme",
    "warning",
    "alert",
    "affix",
    "anchor",
    "app",
    "avatar",
    "badge",
    "borderBeam",
    "breadcrumb",
    "button",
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

custom_props["ConfigProvider"] = _with_semantic_styles(
    {
        **dict.fromkeys(_CONFIG_PROVIDER_MAPPING_PROPS, mapping_prop),
        "locale": string_or_mapping_prop,
        "getTargetContainer": function_reference_prop,
        "getPopupContainer": function_reference_prop,
        "renderEmpty": function_reference_prop,
    }
)
