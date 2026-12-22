"""Custom Python annotations used by ``dash-generate-components``.

Dash calls each registered generator with the extracted prop metadata, component
name, and prop name. Keep overrides limited to types that the standard Dash
generator cannot recover from the TypeScript metadata.
"""

import json
import keyword
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, TypeAlias

TypeInfo: TypeAlias = dict[str, Any]
TypeGenerator: TypeAlias = Callable[[TypeInfo, str, str], str]


def _static_type(annotation: str) -> TypeGenerator:
    def generate_type(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
        return annotation

    return generate_type


_ICON_MODULE_DIR = Path(__file__).parent / "node_modules" / "@ant-design" / "icons" / "es" / "icons"
_CSSTYPE_PATH = Path(__file__).parent / "node_modules" / "csstype" / "index.d.ts"
_SEMANTIC_DOM_PATH = Path(__file__).parent / "build" / "semantic-dom.json"


def _kebab_icon_name(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1-\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name).lower()


def _icon_name_type(alias: str, themes: tuple[str, ...]) -> tuple[TypeGenerator, str]:
    names = sorted(
        {
            f"{_kebab_icon_name(path.stem.removesuffix(theme))}-{'twotone' if theme == 'TwoTone' else theme.lower()}"
            for theme in themes
            for path in _ICON_MODULE_DIR.glob(f"*{theme}.js")
        }
    )
    if not names:
        raise RuntimeError(f"No icon modules found for {themes!r} in {_ICON_MODULE_DIR}")

    values = ",\n    ".join(repr(name) for name in names)
    return _static_type(alias), f"{alias} = typing.Literal[\n    {values},\n]"


icon_name_prop, _ICON_NAME_IMPORTS = _icon_name_type("IconName", ("Outlined", "Filled", "TwoTone"))


def _style_property_names() -> tuple[str, ...]:
    try:
        source = _CSSTYPE_PATH.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise RuntimeError(f"CSS type definitions not found at {_CSSTYPE_PATH}") from error

    property_names = tuple(sorted(set(re.findall(r"^  ([A-Za-z][A-Za-z0-9]*)\?:", source, flags=re.MULTILINE))))
    if not property_names:
        raise RuntimeError(f"No CSS properties found in {_CSSTYPE_PATH}")
    return property_names


_STYLE_PROPERTY_NAMES = _style_property_names()


def _style_type_definitions() -> str:
    fields = "\n".join(f"    {name}: StyleValue" for name in _STYLE_PROPERTY_NAMES)
    # ty suppresses TypedDict key completions when PEP 728 ``extra_items`` is present.
    return f"StyleValue = typing.Union[str, NumberType, None]\n\n\nclass StyleType(TypedDict, total=False):\n{fields}"


_STYLE_TYPE_DEFINITIONS = _style_type_definitions()
style_prop = _static_type("typing.Union[StyleType, typing.Mapping[str, StyleValue]]")
semantic_class_names_prop = _static_type("typing.Union[SemanticClassNamesType, FunctionPropsType, typing.Mapping[str, str]]")
semantic_styles_prop = _static_type("typing.Union[SemanticStylesType, FunctionPropsType, typing.Mapping[str, typing.Any]]")
mapping_prop = _static_type("typing.Dict[str, typing.Any]")
bool_or_mapping_prop = _static_type("typing.Union[bool, typing.Dict[str, typing.Any]]")
function_props = _static_type("FunctionPropsType")
function_props_or_bool = _static_type("typing.Union[bool, FunctionPropsType]")
json_value_prop = _static_type("typing.Union[str, NumberType, bool, typing.Dict[str, typing.Any], typing.Sequence[typing.Any]]")
json_sequence_prop = _static_type("typing.Sequence[typing.Any]")
lottie_src_prop = _static_type("typing.Union[str, typing.Mapping[str, typing.Any]]")
item_sequence_prop = _static_type("typing.Sequence[typing.Dict[str, typing.Any]]")
date_picker_preset_sequence_prop = _static_type(
    "typing.Sequence[typing.Union[DatePickerPresetType, typing.Mapping[str, typing.Any]]]"
)
time_picker_preset_sequence_prop = _static_type("typing.Sequence[TimePickerPresetType]")
masonry_item_sequence_prop = _static_type("typing.Sequence[MasonryItemType]")
masonry_layout_data_sequence_prop = _static_type("typing.Sequence[MasonryLayoutDataItemType]")
masonry_gutter_prop = _static_type(
    "typing.Union[NumberType, MasonryGapType, typing.Sequence[typing.Union[NumberType, MasonryGapType]]]"
)
option_sequence_prop = _static_type("typing.Sequence[typing.Union[str, NumberType, typing.Dict[str, typing.Any]]]")
key_sequence_prop = _static_type("typing.Sequence[typing.Union[str, NumberType]]")
string_sequence_prop = _static_type("typing.Sequence[str]")
number_sequence_prop = _static_type("typing.Sequence[NumberType]")
string_or_number_prop = _static_type("typing.Union[str, NumberType]")
string_or_string_sequence_prop = _static_type("typing.Union[str, typing.Sequence[str]]")
string_or_mapping_sequence_prop = _static_type(
    "typing.Union[str, typing.Sequence[typing.Mapping[str, typing.Union[str, NumberType]]]]"
)
bool_or_string_sequence_prop = _static_type("typing.Union[bool, typing.Sequence[str]]")
bool_or_bool_sequence_prop = _static_type("typing.Union[bool, typing.Sequence[bool]]")
string_or_key_sequence_prop = _static_type("typing.Union[str, NumberType, typing.Sequence[typing.Union[str, NumberType]]]")
component_sequence_prop = _static_type("typing.Sequence[ComponentType]")
component_or_mapping_prop = _static_type("typing.Union[ComponentType, typing.Dict[str, typing.Any]]")


def react_node_or_mapping_prop(
    type_info: TypeInfo,
    component_name: str,
    prop_name: str,
) -> str:
    # react-docgen can drop ReactNode from unions that also contain a shape.
    # Dash derives _children_props from this metadata after custom typing runs,
    # so restore the node marker as well as the Python ComponentType annotation.
    has_node = any(item.get("name") == "node" for item in type_info.get("value", []))
    if type_info.get("name") == "union" and not has_node:
        type_info.setdefault("value", []).append({"name": "node", "raw": "ReactNode"})
    return "typing.Union[ComponentType, str, NumberType, bool, typing.Dict[str, typing.Any]]"


def float_button_tooltip_prop(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
    annotation = react_node_or_mapping_prop(type_info, component_name, prop_name)
    # Dash's TypeScript parser can omit imported TooltipProps from this union.
    # Restore the object branch before it generates browser-side validators.
    if type_info.get("name") == "union" and not any(
        item.get("name") in {"object", "objectOf", "shape", "exact", "any"} for item in type_info.get("value", [])
    ):
        type_info.setdefault("value", []).append({"name": "object", "raw": "TooltipProps"})
    return annotation


def react_node_or_function_props(
    type_info: TypeInfo,
    component_name: str,
    prop_name: str,
) -> str:
    # react-docgen drops ReactElement from ReactNode unions. Dash collects
    # component-valued props after custom typing runs, so restore that marker.
    has_node = any(item.get("name") == "node" for item in type_info.get("value", []))
    if type_info.get("name") == "union" and not has_node:
        type_info.setdefault("value", []).append({"name": "node", "raw": "ReactNode"})
    return "typing.Union[ComponentType, str, NumberType, bool, FunctionPropsType]"


component_or_string_sequence_prop = _static_type("typing.Union[ComponentType, str, typing.Sequence[str]]")
number_or_breakpoint_mapping_prop = _static_type("typing.Union[NumberType, typing.Dict[str, NumberType]]")
avatar_size_prop = _static_type(
    "typing.Union[NumberType, typing.Literal['small', 'medium', 'default', 'large'], typing.Dict[str, NumberType]]"
)
string_or_string_mapping_prop = _static_type("typing.Union[str, typing.Dict[str, str]]")
string_or_mapping_prop = _static_type("typing.Union[str, typing.Dict[str, typing.Any]]")
slider_marks_prop = _static_type("typing.Mapping[typing.Any, typing.Any]")
table_sorter_result_prop = _static_type("typing.Union[TableSorterResult, typing.Sequence[TableSorterResult]]")


def table_cell_mapping_type() -> TypeInfo:
    return {
        "name": "objectOf",
        "value": {"name": "union", "value": [{"name": "any"}, {"name": "node", "raw": "ReactNode"}]},
    }


def table_data_source_prop(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
    # Preserve record-cell node paths so controls added by callbacks enter Dash's ID index.
    type_info.update({"name": "arrayOf", "value": table_cell_mapping_type()})
    return "typing.Sequence[typing.Mapping[str, typing.Any]]"


def table_locale_prop(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
    type_info.update(table_cell_mapping_type())
    return "typing.Mapping[str, typing.Any]"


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
menu_item_sequence_prop = _static_type("typing.Sequence[typing.Union[ItemType, typing.Dict[str, typing.Any]]]")

_FUNCTION_PROPS_TYPE_IMPORTS = """FunctionPropsType = TypedDict(
    "FunctionPropsType",
    {
        "function": str,
        "options": NotRequired[typing.Dict[str, typing.Any]],
    },
)"""

_DATE_PICKER_TYPE_DEFINITIONS = """DatePresetValueType = typing.Union[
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

_TIME_PICKER_TYPE_DEFINITIONS = """TimePresetValueType = typing.Union[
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

_COLOR_PICKER_TYPE_IMPORTS = """ColorPickerPresetType = TypedDict(
    "ColorPickerPresetType",
    {
        "label": typing.Union["ComponentType", str, NumberType],
        "defaultOpen": NotRequired[bool],
        "key": NotRequired[typing.Union[str, NumberType]],
        "colors": typing.Sequence[typing.Any],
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

_LISTY_TYPE_IMPORTS = """ListyItemType = typing.Mapping[
    str,
    typing.Union["ComponentType", typing.Any],
]
ListyGroupType = TypedDict(
    "ListyGroupType",
    {
        "key": FunctionPropsType,
        "title": FunctionPropsType,
    },
)
ListyScrollPositionType = TypedDict(
    "ListyScrollPositionType",
    {
        "top": NotRequired[NumberType],
        "left": NotRequired[NumberType],
    },
)
ListyScrollItemType = TypedDict(
    "ListyScrollItemType",
    {
        "key": typing.Union[str, NumberType],
        "align": NotRequired[Literal["top", "bottom", "auto"]],
        "offset": NotRequired[NumberType],
    },
)
ListyScrollGroupType = TypedDict(
    "ListyScrollGroupType",
    {
        "groupKey": typing.Union[str, NumberType],
        "align": NotRequired[Literal["top", "bottom", "auto"]],
        "offset": NotRequired[NumberType],
    },
)
ListyScrollToType = typing.Union[
    NumberType,
    ListyScrollPositionType,
    ListyScrollItemType,
    ListyScrollGroupType,
]"""

_MASONRY_TYPE_IMPORTS = """MasonryItemType = TypedDict(
    "MasonryItemType",
    {
        "key": typing.Union[str, NumberType],
        "data": typing.Any,
        "column": NotRequired[int],
        "height": NotRequired[NumberType],
        "children": NotRequired[
            typing.Union["ComponentType", str, NumberType, bool, typing.Sequence[typing.Any]]
        ],
    },
)
MasonryLayoutDataItemType = TypedDict(
    "MasonryLayoutDataItemType",
    {
        "key": typing.Union[str, NumberType],
        "column": int,
    },
)
MasonryGapType = TypedDict(
    "MasonryGapType",
    {
        "xs": NotRequired[NumberType],
        "sm": NotRequired[NumberType],
        "md": NotRequired[NumberType],
        "lg": NotRequired[NumberType],
        "xl": NotRequired[NumberType],
        "xxl": NotRequired[NumberType],
    },
)"""

_EVENT_TYPE_IMPORTS = """EventSubscriptionOptionsType = TypedDict(
    "EventSubscriptionOptionsType",
    {
        "throttle": NotRequired[NumberType],
        "debounce": NotRequired[NumberType],
        "maxItems": NotRequired[int],
    },
)
EventSubscriptionsType = typing.Union[
    typing.Sequence[str],
    typing.Mapping[str, typing.Union[bool, EventSubscriptionOptionsType]],
]"""

_JSON_VIEWER_TYPE_IMPORTS = """JsonViewerPathType = typing.Sequence[typing.Union[str, int]]
JsonViewerEventDetailType = TypedDict(
    "JsonViewerEventDetailType",
    {
        "path": str,
        "pathSegments": JsonViewerPathType,
        "all": NotRequired[bool],
        "value": NotRequired[typing.Any],
    },
)
JsonViewerEventDataType = TypedDict(
    "JsonViewerEventDataType",
    {
        "schemaVersion": typing.Literal[1],
        "source": typing.Literal["jsonViewer"],
        "name": typing.Literal["click", "expand", "collapse", "copy"],
        "category": str,
        "sequence": int,
        "timestamp": NumberType,
        "detail": JsonViewerEventDetailType,
    },
)"""

_JSON_TREE_TYPE_IMPORTS = """JsonTreePathType = typing.Sequence[typing.Union[str, int]]
JsonTreeStructuralEditsType = TypedDict(
    "JsonTreeStructuralEditsType",
    {"add": bool, "remove": bool, "rename": bool, "reorder": bool},
    total=False,
)
JsonTreeEventDetailType = TypedDict(
    "JsonTreeEventDetailType",
    {
        "path": str,
        "pathSegments": JsonTreePathType,
        "all": NotRequired[bool],
        "key": NotRequired[typing.Union[str, int]],
        "oldKey": NotRequired[str],
        "newKey": NotRequired[str],
        "fromIndex": NotRequired[int],
        "toIndex": NotRequired[int],
        "value": NotRequired[typing.Any],
        "oldValue": NotRequired[typing.Any],
    },
)
JsonTreeEventDataType = TypedDict(
    "JsonTreeEventDataType",
    {
        "schemaVersion": typing.Literal[1],
        "source": typing.Literal["jsonTree"],
        "name": typing.Literal["click", "expand", "collapse", "copy", "edit", "add", "remove", "rename", "reorder"],
        "category": str,
        "sequence": int,
        "timestamp": NumberType,
        "detail": JsonTreeEventDetailType,
    },
)"""

_CHART_TYPE_IMPORTS = """ChartPaddingType = typing.Union[NumberType, typing.Literal["auto"]]
ChartSpecType = TypedDict(
    "ChartSpecType",
    {
        "type": NotRequired[str],
        "data": NotRequired[typing.Any],
        "encode": NotRequired[typing.Mapping[str, typing.Any]],
        "transform": NotRequired[typing.Sequence[typing.Mapping[str, typing.Any]]],
        "scale": NotRequired[typing.Mapping[str, typing.Mapping[str, typing.Any]]],
        "coordinate": NotRequired[typing.Mapping[str, typing.Any]],
        "axis": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "legend": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "tooltip": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "interaction": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "style": NotRequired[typing.Mapping[str, typing.Any]],
        "labels": NotRequired[typing.Sequence[typing.Mapping[str, typing.Any]]],
        "animate": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "theme": NotRequired[typing.Union[str, typing.Mapping[str, typing.Any]]],
        "children": NotRequired[typing.Sequence["ChartSpecType"]],
        "clip": NotRequired[bool],
        "layout": NotRequired[typing.Mapping[str, typing.Any]],
        "title": NotRequired[typing.Union[str, typing.Mapping[str, typing.Any]]],
        "slider": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "scrollbar": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "width": NotRequired[NumberType],
        "height": NotRequired[NumberType],
        "margin": NotRequired[NumberType],
        "marginTop": NotRequired[NumberType],
        "marginRight": NotRequired[NumberType],
        "marginBottom": NotRequired[NumberType],
        "marginLeft": NotRequired[NumberType],
        "padding": NotRequired[ChartPaddingType],
        "paddingTop": NotRequired[ChartPaddingType],
        "paddingRight": NotRequired[ChartPaddingType],
        "paddingBottom": NotRequired[ChartPaddingType],
        "paddingLeft": NotRequired[ChartPaddingType],
        "autoFit": NotRequired[bool],
    },
)
ChartPointerType = TypedDict("ChartPointerType", {"x": NumberType, "y": NumberType})
ChartEventDetailType = TypedDict(
    "ChartEventDetailType",
    {
        "datum": NotRequired[typing.Any],
        "data": NotRequired[typing.Sequence[typing.Any]],
        "selection": NotRequired[typing.Any],
        "pointer": NotRequired[ChartPointerType],
        "count": NotRequired[int],
        "truncated": NotRequired[bool],
    },
)
ChartEventDataType = TypedDict(
    "ChartEventDataType",
    {
        "schemaVersion": typing.Literal[1],
        "source": typing.Literal["g2"],
        "name": str,
        "category": typing.Literal["pointer", "selection", "sort", "filter", "viewport", "lifecycle"],
        "sequence": int,
        "timestamp": NumberType,
        "detail": NotRequired[ChartEventDetailType],
    },
)
ChartSelectionStateType = TypedDict(
    "ChartSelectionStateType",
    {
        "mode": typing.Literal["element", "brush", "axis"],
        "data": typing.Sequence[typing.Any],
        "count": int,
        "truncated": bool,
        "selection": NotRequired[typing.Any],
        "timestamp": NumberType,
    },
)
ChartViewStateType = TypedDict(
    "ChartViewStateType",
    {"width": NumberType, "height": NumberType, "autoFit": bool, "timestamp": NumberType},
)
ChartImageExportConfig = TypedDict(
    "ChartImageExportConfig",
    {
        "label": str,
        "format": typing.Literal["png", "jpeg", "webp"],
        "filename": str,
        "quality": NumberType,
        "pixelRatio": NumberType,
    },
    total=False,
)


class ChartExportRequest(ChartImageExportConfig):
    requestId: typing.Union[str, NumberType]
"""

_INFOGRAPHIC_CONFIG_TYPE_IMPORTS = """InfographicConfigType = TypedDict(
    "InfographicConfigType",
    {
        "width": typing.Union[str, NumberType],
        "height": typing.Union[str, NumberType],
        "padding": typing.Union[NumberType, typing.Sequence[NumberType]],
        "template": str,
        "theme": str,
        "design": typing.Mapping[str, typing.Any],
        "themeConfig": typing.Mapping[str, typing.Any],
        "svg": typing.Mapping[str, typing.Any],
        "editable": bool,
    },
    total=False,
)
InfographicImageExportConfig = TypedDict(
    "InfographicImageExportConfig",
    {
        "label": str,
        "format": typing.Literal["png", "svg"],
        "filename": str,
        "pixelRatio": NumberType,
    },
    total=False,
)


class InfographicExportRequest(InfographicImageExportConfig):
    requestId: typing.Union[str, NumberType]
"""

_SOCKET_IO_OPTIONS_TYPE_IMPORTS = """SocketIOOptionsType = TypedDict(
    "SocketIOOptionsType",
    {
        "path": str,
        "query": typing.Mapping[str, typing.Union[str, NumberType, bool]],
        "transports": typing.Sequence[typing.Literal["polling", "websocket", "webtransport"]],
        "withCredentials": bool,
        "reconnection": bool,
        "reconnectionAttempts": NumberType,
        "reconnectionDelay": NumberType,
        "reconnectionDelayMax": NumberType,
        "randomizationFactor": NumberType,
        "timeout": NumberType,
    },
    total=False,
)"""

_SHEET_TYPE_IMPORTS = """SheetCustomTreeNodeType = TypedDict(
    "SheetCustomTreeNodeType",
    {
        "field": str,
        "title": NotRequired[str],
        "collapsed": NotRequired[bool],
        "description": NotRequired[str],
        "children": NotRequired[typing.Sequence["SheetCustomTreeNodeType"]],
    },
)
SheetHeaderFieldType = typing.Union[str, SheetCustomTreeNodeType]
SheetFieldsType = TypedDict(
    "SheetFieldsType",
    {
        "rows": typing.Sequence[SheetHeaderFieldType],
        "columns": typing.Sequence[SheetHeaderFieldType],
        "values": typing.Sequence[str],
        "valueInCols": bool,
        "customValueOrder": typing.Optional[int],
        "customTreeItems": typing.Sequence[typing.Mapping[str, typing.Any]],
    },
    total=False,
)
SheetDataConfigType = TypedDict(
    "SheetDataConfigType",
    {
        "fields": SheetFieldsType,
        "data": typing.Sequence[typing.Mapping[str, typing.Any]],
        "meta": typing.Sequence[typing.Mapping[str, typing.Any]],
        "sortParams": typing.Sequence[typing.Mapping[str, typing.Any]],
        "filterParams": typing.Sequence[typing.Mapping[str, typing.Any]],
    },
    total=False,
)
SheetOptionsType = TypedDict(
    "SheetOptionsType",
    {
        "width": NotRequired[NumberType],
        "height": NotRequired[NumberType],
        "debug": NotRequired[bool],
        "hierarchyType": NotRequired[typing.Literal["grid", "tree", "grid-tree"]],
        "interaction": NotRequired[typing.Mapping[str, typing.Any]],
        "style": NotRequired[typing.Mapping[str, typing.Any]],
        "conditions": NotRequired[typing.Mapping[str, typing.Any]],
        "tooltip": NotRequired[typing.Mapping[str, typing.Any]],
        "totals": NotRequired[typing.Mapping[str, typing.Any]],
        "pagination": NotRequired[typing.Mapping[str, typing.Any]],
        "seriesNumber": NotRequired[typing.Mapping[str, typing.Any]],
        "frozen": NotRequired[typing.Mapping[str, typing.Any]],
        "cornerText": NotRequired[str],
        "cornerExtraFieldText": NotRequired[str],
        "placeholder": NotRequired[typing.Mapping[str, typing.Any]],
        "device": NotRequired[typing.Literal["pc", "mobile"]],
        "showDefaultHeaderActionIcon": NotRequired[bool],
        "headerActionIcons": NotRequired[typing.Sequence[typing.Mapping[str, typing.Any]]],
        "customSVGIcons": NotRequired[typing.Sequence[typing.Mapping[str, typing.Any]]],
        "dataCell": NotRequired[typing.Mapping[str, typing.Any]],
        "cornerCell": NotRequired[typing.Mapping[str, typing.Any]],
        "seriesNumberCell": NotRequired[typing.Mapping[str, typing.Any]],
        "rowCell": NotRequired[typing.Mapping[str, typing.Any]],
        "colCell": NotRequired[typing.Mapping[str, typing.Any]],
        "mergedCell": NotRequired[typing.Mapping[str, typing.Any]],
        "frame": NotRequired[typing.Mapping[str, typing.Any]],
    },
)
SheetCellType = TypedDict(
    "SheetCellType",
    {
        "cellType": str,
        "rowIndex": NotRequired[int],
        "colIndex": NotRequired[int],
        "field": NotRequired[str],
        "value": NotRequired[typing.Any],
        "label": NotRequired[str],
        "rowQuery": NotRequired[typing.Mapping[str, typing.Any]],
        "colQuery": NotRequired[typing.Mapping[str, typing.Any]],
        "isTotals": NotRequired[bool],
    },
)
SheetEventDetailType = TypedDict(
    "SheetEventDetailType",
    {
        "cell": NotRequired[SheetCellType],
        "cells": NotRequired[typing.Sequence[SheetCellType]],
        "operation": NotRequired[typing.Any],
        "count": NotRequired[int],
        "truncated": NotRequired[bool],
    },
)
SheetEventDataType = TypedDict(
    "SheetEventDataType",
    {
        "schemaVersion": typing.Literal[1],
        "source": typing.Literal["s2"],
        "name": str,
        "category": typing.Literal["pointer", "selection", "sort", "filter", "viewport", "lifecycle"],
        "sequence": int,
        "timestamp": NumberType,
        "detail": NotRequired[SheetEventDetailType],
    },
)
SheetSelectionStateType = TypedDict(
    "SheetSelectionStateType",
    {
        "cells": typing.Sequence[SheetCellType],
        "count": int,
        "truncated": bool,
        "timestamp": NumberType,
    },
)
SheetOperationStateType = TypedDict(
    "SheetOperationStateType",
    {
        "value": NotRequired[typing.Any],
        "timestamp": NumberType,
    },
)"""

_TYPOGRAPHY_ELLIPSIS_TYPE_DEFINITIONS = """TextEllipsisConfigType = TypedDict(
    "TextEllipsisConfigType",
    {
        "suffix": NotRequired[str],
        "symbol": NotRequired[typing.Union[DashComponentType, str, NumberType, bool, FunctionPropsType]],
        "defaultExpanded": NotRequired[bool],
        "expanded": NotRequired[bool],
        "tooltip": NotRequired[
            typing.Union[DashComponentType, str, NumberType, bool, typing.Mapping[str, typing.Any]]
        ],
    },
)
TypographyEllipsisConfigType = TypedDict(
    "TypographyEllipsisConfigType",
    {
        "rows": NotRequired[NumberType],
        "expandable": NotRequired[typing.Union[bool, Literal["collapsible"]]],
        "suffix": NotRequired[str],
        "symbol": NotRequired[typing.Union[DashComponentType, str, NumberType, bool, FunctionPropsType]],
        "defaultExpanded": NotRequired[bool],
        "expanded": NotRequired[bool],
        "tooltip": NotRequired[
            typing.Union[DashComponentType, str, NumberType, bool, typing.Mapping[str, typing.Any]]
        ],
    },
)"""

_MESSAGE_STACK_CONFIG_TYPE_DEFINITIONS = """MessageStackConfigType = TypedDict(
    "MessageStackConfigType",
    {
        "threshold": NotRequired[int],
    },
    total=False,
)"""

_MESSAGE_GLOBAL_CONFIG_TYPE_IMPORTS = """MessageGlobalConfigType = TypedDict(
    "MessageGlobalConfigType",
    {
        "duration": NotRequired[NumberType],
        "getContainer": NotRequired[typing.Union[str, FunctionPropsType]],
        "maxCount": NotRequired[int],
        "prefixCls": NotRequired[str],
        "rtl": NotRequired[bool],
        "stack": NotRequired[typing.Union[bool, MessageStackConfigType]],
        "top": NotRequired[typing.Union[str, NumberType]],
        "pauseOnHover": NotRequired[bool],
        "classNames": NotRequired[typing.Union[FunctionPropsType, typing.Mapping[str, str]]],
        "styles": NotRequired[typing.Union[FunctionPropsType, typing.Mapping[str, typing.Any]]],
    },
    total=False,
)"""

message_global_config_prop = _static_type("typing.Union[MessageGlobalConfigType, typing.Mapping[str, typing.Any]]")

_NOTIFICATION_GLOBAL_CONFIG_TYPE_IMPORTS = """NotificationStackConfigType = TypedDict(
    "NotificationStackConfigType",
    {
        "threshold": NotRequired[int],
    },
    total=False,
)
NotificationGlobalConfigType = TypedDict(
    "NotificationGlobalConfigType",
    {
        "top": NotRequired[NumberType],
        "bottom": NotRequired[NumberType],
        "duration": NotRequired[typing.Union[NumberType, bool]],
        "showProgress": NotRequired[bool],
        "pauseOnHover": NotRequired[bool],
        "prefixCls": NotRequired[str],
        "getContainer": NotRequired[typing.Union[str, FunctionPropsType]],
        "placement": NotRequired[typing.Literal['top', 'topLeft', 'topRight', 'bottom', 'bottomLeft', 'bottomRight']],
        "maxCount": NotRequired[int],
        "rtl": NotRequired[bool],
        "stack": NotRequired[typing.Union[bool, NotificationStackConfigType]],
        "classNames": NotRequired[typing.Union[FunctionPropsType, typing.Mapping[str, str]]],
        "styles": NotRequired[typing.Union[FunctionPropsType, typing.Mapping[str, typing.Any]]],
    },
    total=False,
)"""

notification_global_config_prop = _static_type("typing.Union[NotificationGlobalConfigType, typing.Mapping[str, typing.Any]]")

_MESSAGE_CONFIG_TYPE_IMPORTS = """MessageConfigType = TypedDict(
    "MessageConfigType",
    {
        "duration": NotRequired[NumberType],
        "getContainer": NotRequired[typing.Union[str, FunctionPropsType]],
        "maxCount": NotRequired[int],
        "prefixCls": NotRequired[str],
        "rtl": NotRequired[bool],
        "stack": NotRequired[typing.Union[bool, MessageStackConfigType]],
        "top": NotRequired[typing.Union[str, NumberType]],
    },
    total=False,
)"""

message_config_prop = _static_type("typing.Union[MessageConfigType, typing.Mapping[str, typing.Any]]")


def space_size_prop(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
    value = "typing.Union[typing.Literal['small', 'medium', 'large'], NumberType]"
    return f"typing.Union[{value}, typing.Sequence[{value}]]"


def generated_item_sequence_prop(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
    return "typing.Sequence[typing.Union[ComponentType, typing.Mapping[str, typing.Any]]]"


def generated_preset_sequence_prop(type_info: TypeInfo, component_name: str, prop_name: str) -> str:
    return "typing.Sequence[typing.Union[ColorPickerPresetType, typing.Mapping[str, typing.Any]]]"


def _with_style(props: dict[str, TypeGenerator]) -> dict[str, TypeGenerator]:
    return {"style": style_prop, **props}


def _with_semantic_styles(props: dict[str, TypeGenerator]) -> dict[str, TypeGenerator]:
    return _with_style(props)


def _load_semantic_dom() -> dict[str, dict[str, dict[str, Any]]]:
    try:
        return json.loads(_SEMANTIC_DOM_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise RuntimeError(f"Semantic DOM definitions not found at {_SEMANTIC_DOM_PATH}") from error


_SEMANTIC_DOM = _load_semantic_dom()


def _pascal_case(value: str) -> str:
    return "".join(part[:1].upper() + part[1:] for part in re.split(r"[^A-Za-z0-9]+", value) if part)


def _semantic_type_imports(definitions: dict[str, dict[str, Any]]) -> str:
    aliases: list[str] = []

    def build(alias: str, shape: dict[str, Any], leaf_type: str) -> None:
        fields: list[tuple[str, str]] = []

        for key, nested_shape in shape.items():
            if key.startswith("$"):
                continue
            if nested_shape is None:
                annotation = leaf_type
            else:
                nested_alias = f"{alias}{_pascal_case(key)}"
                build(nested_alias, nested_shape, leaf_type)
                annotation = nested_alias
                if nested_shape.get("$string"):
                    annotation = f"typing.Union[str, {nested_alias}]"
            fields.append((key, annotation))

        # Some Ant Design slots accept CSSProperties directly as well as a
        # nested Semantic DOM map. Inherit from the shared StyleType instead of
        # re-inlining ~860 CSS properties into the component module.
        if shape.get("$style"):
            if all(key.isidentifier() and not keyword.iskeyword(key) for key, _ in fields):
                body = "\n".join(f"    {key}: {annotation}" for key, annotation in fields) or "    pass"
                aliases.append(f"class {alias}(StyleType, total=False):\n{body}")
                return
            fields = [(property_name, "StyleValue") for property_name in _STYLE_PROPERTY_NAMES] + fields

        field_source = ",\n        ".join(f"{key!r}: {annotation}" for key, annotation in fields)
        aliases.append(
            f'''{alias} = TypedDict(
    "{alias}",
    {{
        {field_source},
    }},
    total=False,
)'''
        )

    build("SemanticClassNamesType", definitions["classNames"], "str")
    build("SemanticStylesType", definitions["styles"], "StyleType")
    return "\n\n".join(aliases)


def render_shared_types_module() -> str:
    """Render the shared ``dash_antd_components._types`` module."""
    return f'''# AUTO GENERATED FILE - DO NOT EDIT

import datetime
import typing  # noqa: F401

from dash.development.base_component import ComponentType as DashComponentType
from typing_extensions import Literal, NotRequired, TypedDict  # noqa: F401

try:
    from dash.types import NumberType  # noqa: F401
except ImportError:
    # Backwards compatibility for dash<=4.1.0
    if typing.TYPE_CHECKING:
        raise
    NumberType = typing.Union[  # noqa: F401
        typing.SupportsFloat, typing.SupportsInt, typing.SupportsComplex
    ]

{_STYLE_TYPE_DEFINITIONS}

{_FUNCTION_PROPS_TYPE_IMPORTS}

{_ICON_NAME_IMPORTS}

{_EVENT_TYPE_IMPORTS}

{_DATE_PICKER_TYPE_DEFINITIONS}

{_TIME_PICKER_TYPE_DEFINITIONS}

{_MESSAGE_STACK_CONFIG_TYPE_DEFINITIONS}

{_TYPOGRAPHY_ELLIPSIS_TYPE_DEFINITIONS}

__all__ = [
    "DatePickerPresetType",
    "DatePresetValueType",
    "EventSubscriptionOptionsType",
    "EventSubscriptionsType",
    "FunctionPropsType",
    "IconName",
    "MessageStackConfigType",
    "NumberType",
    "StyleType",
    "StyleValue",
    "TextEllipsisConfigType",
    "TimePickerPresetType",
    "TimePresetValueType",
    "TypographyEllipsisConfigType",
]
'''


def write_shared_types_module(package_dir: Path | None = None) -> Path:
    """Write ``dash_antd_components/_types.py`` so generated components import shared types once."""
    target_dir = package_dir or (Path(__file__).parent / "dash_antd_components")
    target = target_dir / "_types.py"
    rendered = render_shared_types_module()
    if not target.exists() or target.read_text(encoding="utf-8") != rendered:
        target.write_text(rendered, encoding="utf-8")
    return target


_local_imports: dict[str, list[str]] = {
    "JsonTree": [_JSON_TREE_TYPE_IMPORTS],
    "JsonViewer": [_JSON_VIEWER_TYPE_IMPORTS],
    "App": [_MESSAGE_GLOBAL_CONFIG_TYPE_IMPORTS, _NOTIFICATION_GLOBAL_CONFIG_TYPE_IMPORTS],
    "Message": [_MESSAGE_CONFIG_TYPE_IMPORTS],
    "ColorPicker": [_COLOR_PICKER_TYPE_IMPORTS],
    "Menu": [_MENU_TYPE_IMPORTS],
    "Table": [_TABLE_SORTER_RESULT_TYPE_IMPORTS],
    "Listy": [_LISTY_TYPE_IMPORTS],
    "Masonry": [_MASONRY_TYPE_IMPORTS],
    "Chart": [_CHART_TYPE_IMPORTS],
    "ScrollArea": [
        """ScrollAreaCommand = TypedDict(
    "ScrollAreaCommand",
    {
        "left": NotRequired[NumberType],
        "top": NotRequired[NumberType],
        "position": NotRequired[typing.Literal["top", "bottom"]],
        "target": NotRequired[typing.Union[str, typing.Mapping[str, typing.Union[str, int, float, bool]]]],
        "align": NotRequired[typing.Literal["start", "center", "end", "nearest"]],
        "behavior": NotRequired[typing.Literal["auto", "instant", "smooth"]],
        "requestId": NotRequired[typing.Union[str, NumberType]],
    },
)"""
    ],
    "Infographic": [_INFOGRAPHIC_CONFIG_TYPE_IMPORTS],
    "Sheet": [_SHEET_TYPE_IMPORTS],
    "SocketIO": [_SOCKET_IO_OPTIONS_TYPE_IMPORTS],
}

_shared_imports: dict[str, set[str]] = {
    "GridLayout": {"EventSubscriptionsType"},
    "JsonTree": {"EventSubscriptionsType"},
    "JsonViewer": {"EventSubscriptionsType"},
    "App": {"FunctionPropsType", "MessageStackConfigType"},
    "Message": {"FunctionPropsType", "MessageStackConfigType"},
    "Icon": {"IconName"},
    "DatePicker": {"DatePickerPresetType"},
    "DateRangePicker": {"DatePickerPresetType"},
    "TimePicker": {"TimePickerPresetType"},
    "TimeRangePicker": {"TimePickerPresetType"},
    "Listy": {"FunctionPropsType"},
    "Chart": {"EventSubscriptionsType"},
    "Audio": {"EventSubscriptionsType"},
    "Sheet": {"EventSubscriptionsType"},
    "Video": {"EventSubscriptionsType"},
    "Paragraph": {"TypographyEllipsisConfigType"},
    "Text": {"TextEllipsisConfigType"},
    "Title": {"TypographyEllipsisConfigType"},
}

observer_target_prop = _static_type("typing.Union[str, typing.Mapping[str, typing.Union[str, int, float, bool]]]")


def _json_display_props(component: str) -> dict[str, TypeGenerator]:
    return {
        "data": json_value_prop,
        "rootName": _static_type("typing.Union[str, typing.Literal[False]]"),
        "sortKeys": function_props_or_bool,
        "highlightItems": _static_type('typing.Mapping[str, typing.Literal["added", "removed", "changed"]]'),
        "labels": _static_type("typing.Mapping[str, str]"),
        "selectedPath": _static_type(f"{component}PathType"),
        "events": _static_type("EventSubscriptionsType"),
        "eventData": _static_type(f"{component}EventDataType"),
        **dict.fromkeys(
            ("groupArraysAfterLength", "collapseStringsAfterLength", "maxDisplayLength"),
            _static_type("typing.Union[NumberType, typing.Literal[False]]"),
        ),
    }


custom_props: dict[str, dict[str, TypeGenerator]] = {
    "SizeObserver": _with_style({"target": observer_target_prop}),
    "ViewObserver": _with_style({"target": observer_target_prop, "root": observer_target_prop}),
    "ScrollArea": _with_style({"scrollTo": _static_type("ScrollAreaCommand")}),
    "JsonViewer": _with_semantic_styles(_json_display_props("JsonViewer")),
    "JsonTree": _with_semantic_styles(
        {
            **_json_display_props("JsonTree"),
            "editable": function_props_or_bool,
            "highlightNode": function_props,
            "structuralEdits": _static_type("typing.Union[bool, JsonTreeStructuralEditsType]"),
        }
    ),
    "MediaQuery": _with_style(
        {"queries": _static_type("typing.Mapping[str, str]"), "results": _static_type("typing.Mapping[str, bool]")}
    ),
    "*": _with_style({}),
    "Alert": _with_semantic_styles({}),
    "App": _with_semantic_styles({"message": message_global_config_prop, "notification": notification_global_config_prop}),
    "Avatar": _with_semantic_styles({"size": avatar_size_prop}),
    "AvatarGroup": _with_semantic_styles({"max": mapping_prop, "size": avatar_size_prop}),
    "BorderBeam": _with_semantic_styles({"color": string_or_mapping_sequence_prop}),
    "Button": _with_semantic_styles({}),
    "Card": _with_semantic_styles({"actions": component_sequence_prop}),
    "CheckableTagGroup": _with_semantic_styles(
        {"value": string_or_key_sequence_prop, "defaultValue": string_or_key_sequence_prop}
    ),
    "Icon": _with_style({"icon": icon_name_prop}),
    "FloatButton": _with_semantic_styles({"tooltip": float_button_tooltip_prop}),
    "FloatButtonGroup": _with_semantic_styles({"tooltip": float_button_tooltip_prop}),
    "BackTop": _with_semantic_styles({"tooltip": float_button_tooltip_prop}),
    "Typography": _with_semantic_styles({}),
    "Link": _with_semantic_styles({}),
    "Input": _with_semantic_styles({}),
    "InputNumber": _with_semantic_styles(
        {
            "value": string_or_number_prop,
            "formatter": function_props,
            "parser": function_props,
        }
    ),
    "OTPInput": _with_style(
        {
            "separator": react_node_or_mapping_prop,
        }
    ),
    "PasswordInput": _with_style({}),
    "SearchInput": _with_style(
        {
            "enterButton": react_node_or_mapping_prop,
        }
    ),
    "TextAreaInput": _with_style(
        {
            "autoSize": bool_or_mapping_prop,
        }
    ),
    "Paragraph": _with_semantic_styles({"ellipsis": _static_type("typing.Union[bool, TypographyEllipsisConfigType]")}),
    "Text": _with_semantic_styles({"ellipsis": _static_type("typing.Union[bool, TextEllipsisConfigType]")}),
    "Title": _with_semantic_styles({"ellipsis": _static_type("typing.Union[bool, TypographyEllipsisConfigType]")}),
    "Breadcrumb": _with_semantic_styles({"itemRender": function_props, "items": generated_item_sequence_prop}),
    "Collapse": _with_semantic_styles(
        {
            "activeKey": string_or_key_sequence_prop,
            "expandIcon": react_node_or_function_props,
        }
    ),
    "Timeline": _with_semantic_styles({}),
    "Tour": _with_semantic_styles({"steps": item_sequence_prop}),
    "Listy": _with_semantic_styles(
        {
            "items": _static_type("typing.Sequence[ListyItemType]"),
            "itemRender": _static_type("typing.Union[str, FunctionPropsType]"),
            "group": _static_type("ListyGroupType"),
            "scrollTo": _static_type("ListyScrollToType"),
        }
    ),
    "Dropdown": _with_semantic_styles({"arrow": bool_or_mapping_prop}),
    "Masonry": _with_semantic_styles(
        {
            "gutter": masonry_gutter_prop,
            "items": masonry_item_sequence_prop,
            "layoutData": masonry_layout_data_sequence_prop,
        }
    ),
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
            "items": generated_item_sequence_prop,
            "removeIcon": react_node_or_mapping_prop,
        }
    ),
    "Space": _with_style({"size": space_size_prop}),
    "AutoComplete": _with_semantic_styles(
        {
            "defaultValue": json_value_prop,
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
            "presets": generated_preset_sequence_prop,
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
            "getPopupContainer": function_props,
            "locale": mapping_prop,
            "presets": date_picker_preset_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "DateRangePicker": _with_style(
        {
            "allowEmpty": _static_type("typing.Sequence[bool]"),
            "placeholder": string_or_string_sequence_prop,
            "format": json_value_prop,
            "renderExtraFooter": react_node_or_function_props,
            "getPopupContainer": function_props,
            "locale": mapping_prop,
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
            "tooltip": component_or_mapping_prop,
            "validateMessages": mapping_prop,
            "values": mapping_prop,
        }
    ),
    "FormItem": _with_semantic_styles(
        {
            "initialValue": json_value_prop,
            "messageVariables": mapping_prop,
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
            "popupRender": function_props,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Radio": _with_semantic_styles({"value": json_value_prop}),
    "RadioGroup": _with_style({"options": option_sequence_prop, "value": json_value_prop}),
    "Rate": _with_semantic_styles({"characterRender": function_props, "value": json_value_prop}),
    "Select": _with_semantic_styles(
        {
            "defaultValue": json_value_prop,
            "optionRender": function_props,
            "popupRender": function_props,
            "tagRender": function_props,
            "value": json_value_prop,
            "options": option_sequence_prop,
        }
    ),
    "Segmented": _with_semantic_styles({"options": option_sequence_prop}),
    "SplitterPanel": _with_style({"collapsible": bool_or_mapping_prop}),
    "Steps": _with_semantic_styles({"items": generated_item_sequence_prop}),
    "Anchor": _with_semantic_styles({"items": generated_item_sequence_prop}),
    "Pagination": _with_semantic_styles({"itemRender": function_props, "showTotal": mapping_prop}),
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
            "getPopupContainer": function_props,
            "renderExtraFooter": react_node_or_function_props,
            "presets": time_picker_preset_sequence_prop,
            "value": json_value_prop,
        }
    ),
    "TimeRangePicker": _with_style(
        {
            "placeholder": string_or_string_sequence_prop,
            "getPopupContainer": function_props,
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
            "selectAllLabels": _static_type("typing.Sequence[typing.Union[ComponentType, str, NumberType, FunctionPropsType]]"),
        }
    ),
    "TreeSelect": _with_semantic_styles(
        {
            "treeData": item_sequence_prop,
            "defaultValue": json_value_prop,
            "fieldNames": mapping_prop,
            "getPopupContainer": function_props,
            "loadData": function_props_or_bool,
            "showSearch": bool_or_mapping_prop,
            "treeDataSimpleMode": bool_or_mapping_prop,
            "treeTitleRender": function_props,
            "switcherIcon": react_node_or_function_props,
            "value": json_value_prop,
        }
    ),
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
    "Descriptions": _with_semantic_styles(
        {
            "column": number_or_breakpoint_mapping_prop,
            "items": item_sequence_prop,
        }
    ),
    "QRCode": _with_semantic_styles({"statusRender": react_node_or_function_props}),
    "Table": _with_semantic_styles(
        {
            "dataSource": table_data_source_prop,
            "footer": react_node_or_function_props,
            "locale": table_locale_prop,
            "pagination": bool_or_mapping_prop,
            "rowSelection": mapping_prop,
            "sorter": table_sorter_result_prop,
            "title": react_node_or_function_props,
        }
    ),
    "Progress": _with_semantic_styles(
        {
            "success": mapping_prop,
            "strokeColor": json_value_prop,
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
            "mask": bool_or_mapping_prop,
            "focusable": bool_or_mapping_prop,
            "getContainer": function_props_or_bool,
            "rootStyle": style_prop,
        }
    ),
    "Modal": _with_semantic_styles(
        {
            "footer": react_node_or_function_props,
            "mask": bool_or_mapping_prop,
            "width": string_or_number_prop,
            "okButtonProps": mapping_prop,
            "cancelButtonProps": mapping_prop,
            "getContainer": function_props,
            "rootStyle": style_prop,
            "focusable": bool_or_mapping_prop,
            "modalRender": function_props,
        }
    ),
    "ModalConfirm": _with_semantic_styles({"okButtonProps": mapping_prop, "cancelButtonProps": mapping_prop}),
    "Message": _with_semantic_styles(
        {
            "config": message_config_prop,
            "operation": _static_type("typing.Literal['destroy']"),
        }
    ),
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
            "options": _static_type("ChartSpecType"),
            "events": _static_type("EventSubscriptionsType"),
            "eventData": _static_type("ChartEventDataType"),
            "selectionState": _static_type("ChartSelectionStateType"),
            "viewState": _static_type("ChartViewStateType"),
            "tooltipBoundary": _static_type('typing.Literal["viewport", "container", False]'),
            "export": _static_type("typing.Union[bool, ChartImageExportConfig]"),
            "exportRequest": _static_type("ChartExportRequest"),
        }
    ),
    "Audio": _with_style(
        {
            "events": _static_type("EventSubscriptionsType"),
            "styles": _static_type("typing.Mapping[str, typing.Mapping[str, typing.Any]]"),
        }
    ),
    "Lottie": _with_style({"src": lottie_src_prop}),
    "Infographic": _with_style(
        {
            "options": _static_type("typing.Union[str, typing.Dict[str, typing.Any]]"),
            "config": _static_type("typing.Union[InfographicConfigType, typing.Mapping[str, typing.Any]]"),
            "export": _static_type("typing.Union[bool, InfographicImageExportConfig]"),
            "exportRequest": _static_type("InfographicExportRequest"),
        }
    ),
    "Sheet": _with_style(
        {
            "dataCfg": _static_type("SheetDataConfigType"),
            "options": _static_type("SheetOptionsType"),
            "events": _static_type("EventSubscriptionsType"),
            "eventData": _static_type("SheetEventDataType"),
            "selectionState": _static_type("SheetSelectionStateType"),
            "sortState": _static_type("SheetOperationStateType"),
            "filterState": _static_type("SheetOperationStateType"),
            "themeCfg": mapping_prop,
        }
    ),
    "Video": _with_style(
        {
            "events": _static_type("EventSubscriptionsType"),
            "styles": _static_type("typing.Mapping[str, typing.Mapping[str, typing.Any]]"),
        }
    ),
    "SocketIO": _with_style(
        {
            "auth": mapping_prop,
            "options": _static_type("SocketIOOptionsType"),
        }
    ),
    "DragDropProvider": _with_style(
        {
            "dragEvent": mapping_prop,
            "eventTypes": _static_type(
                "typing.Sequence[typing.Literal['beforeDragStart', 'collision', 'dragStart', 'dragMove', 'dragOver', 'dragEnd']]"
            ),
        }
    ),
    "GridLayout": _with_style(
        {
            "layouts": _static_type("typing.Mapping[str, typing.Sequence['GridLayout.Layout']]"),
            "events": _static_type("EventSubscriptionsType"),
            "eventData": mapping_prop,
            "breakpoints": _static_type("typing.Mapping[str, int]"),
            "cols": _static_type("typing.Union[int, typing.Mapping[str, int]]"),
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
            "handleStyle": mapping_prop,
        }
    ),
    "DragOverlay": _with_style({"dropAnimation": mapping_prop}),
}

_CONFIG_PROVIDER_MAPPING_PROPS = (
    "autoComplete",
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

for _component_name, _semantic_definitions in _SEMANTIC_DOM.items():
    _component_props = custom_props.setdefault(_component_name, _with_style({}))
    _component_props["classNames"] = semantic_class_names_prop
    _component_props["styles"] = semantic_styles_prop

    _shared_imports.setdefault(_component_name, set()).update({"StyleType", "StyleValue", "FunctionPropsType"})
    _component_locals = _local_imports.setdefault(_component_name, [])
    _semantic_block = _semantic_type_imports(_semantic_definitions)
    if _semantic_block not in _component_locals:
        _component_locals.append(_semantic_block)

for _component_name, _component_props in custom_props.items():
    if style_prop in _component_props.values():
        _shared_imports.setdefault(_component_name, set()).update({"StyleType", "StyleValue"})
    if any(
        generator in {function_props, function_props_or_bool, react_node_or_function_props}
        for generator in _component_props.values()
    ):
        _shared_imports.setdefault(_component_name, set()).add("FunctionPropsType")

custom_imports: dict[str, list[str]] = {}
for _component_name in sorted(_shared_imports.keys() | _local_imports.keys()):
    _imports: list[str] = []
    _shared = sorted(_shared_imports.get(_component_name, ()))
    if _shared:
        _imports.append(f"from ._types import {', '.join(_shared)}  # noqa: F401")
    _imports.extend(_local_imports.get(_component_name, ()))
    custom_imports[_component_name] = _imports
