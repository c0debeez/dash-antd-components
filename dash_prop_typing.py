"""Custom Python annotations used by ``dash-generate-components``.

Dash calls each registered generator with the extracted prop metadata, component
name, and prop name. Keep overrides limited to types that the standard Dash
generator cannot recover from the TypeScript metadata.
"""

import json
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
_SEMANTIC_DOM_PATH = Path(__file__).parent / "docs" / "src" / "resources" / "generated" / "semantic-dom.json"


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


def _style_type_imports() -> str:
    property_names = _STYLE_PROPERTY_NAMES

    fields = ",\n        ".join(f"{name!r}: StyleValue" for name in property_names)
    # ty suppresses TypedDict key completions when PEP 728 ``extra_items`` is present.
    return f"""StyleValue = typing.Union[str, NumberType, None]
StyleType = TypedDict(
    \"StyleType\",
    {{
        {fields},
    }},
    total=False,
)"""


_STYLE_TYPE_IMPORTS = _style_type_imports()
style_prop = _static_type("typing.Union[StyleType, typing.Mapping[str, StyleValue]]")
semantic_class_names_prop = _static_type(
    "typing.Union[SemanticClassNamesType, FunctionPropsType, typing.Mapping[str, str]]"
)
semantic_styles_prop = _static_type(
    "typing.Union[SemanticStylesType, FunctionPropsType, typing.Mapping[str, typing.Any]]"
)
mapping_prop = _static_type("typing.Dict[str, typing.Any]")
bool_or_mapping_prop = _static_type("typing.Union[bool, typing.Dict[str, typing.Any]]")
function_props = _static_type("FunctionPropsType")
function_props_or_bool = _static_type("typing.Union[bool, FunctionPropsType]")
json_value_prop = _static_type(
    "typing.Union[str, NumberType, bool, typing.Dict[str, typing.Any], typing.Sequence[typing.Any]]"
)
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
string_or_key_sequence_prop = _static_type(
    "typing.Union[str, NumberType, typing.Sequence[typing.Union[str, NumberType]]]"
)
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

_G2_IMAGE_EXPORT_TYPE_IMPORTS = """G2ImageExportConfig = TypedDict(
    "G2ImageExportConfig",
    {
        "label": str,
        "format": typing.Literal["png", "jpeg", "webp"],
        "filename": str,
        "quality": NumberType,
        "pixelRatio": NumberType,
    },
    total=False,
)"""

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
)"""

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

_S2_TYPE_IMPORTS = """S2FieldsType = TypedDict(
    "S2FieldsType",
    {
        "rows": typing.Sequence[str],
        "columns": typing.Sequence[str],
        "values": typing.Sequence[str],
        "valueInCols": bool,
    },
    total=False,
)
S2DataConfigType = TypedDict(
    "S2DataConfigType",
    {
        "fields": S2FieldsType,
        "data": typing.Sequence[typing.Mapping[str, typing.Any]],
        "meta": typing.Sequence[typing.Mapping[str, typing.Any]],
        "sortParams": typing.Mapping[str, typing.Any],
        "filterParams": typing.Sequence[typing.Mapping[str, typing.Any]],
    },
    total=False,
)
S2CellInteractionType = TypedDict(
    "S2CellInteractionType",
    {
        "event": str,
        "cellType": str,
        "rowIndex": NotRequired[int],
        "colIndex": NotRequired[int],
        "field": NotRequired[str],
        "value": NotRequired[typing.Any],
        "label": NotRequired[str],
        "rowQuery": NotRequired[typing.Mapping[str, typing.Any]],
        "colQuery": NotRequired[typing.Mapping[str, typing.Any]],
        "isTotals": NotRequired[bool],
        "timestamp": NumberType,
    },
)
S2SelectionDataType = TypedDict(
    "S2SelectionDataType",
    {
        "cells": typing.Sequence[typing.Mapping[str, typing.Any]],
        "count": int,
        "truncated": bool,
        "timestamp": NumberType,
    },
)
S2OperationDataType = TypedDict(
    "S2OperationDataType",
    {
        "data": NotRequired[typing.Any],
        "timestamp": NumberType,
    },
)"""

_MESSAGE_GLOBAL_CONFIG_TYPE_IMPORTS = """MessageStackConfigType = TypedDict(
    "MessageStackConfigType",
    {
        "threshold": NotRequired[int],
    },
    total=False,
)
MessageGlobalConfigType = TypedDict(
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

_MESSAGE_CONFIG_TYPE_IMPORTS = """MessageStackConfigType = TypedDict(
    "MessageStackConfigType",
    {
        "threshold": NotRequired[int],
    },
    total=False,
)
MessageConfigType = TypedDict(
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

        # Some Ant Design slots accept CSSProperties directly as well as a
        # nested Semantic DOM map. Flatten CSS keys into the same TypedDict so
        # ty keeps key completion for dictionaries containing multiple keys.
        if shape.get("$style"):
            fields.extend((property_name, "StyleValue") for property_name in _STYLE_PROPERTY_NAMES)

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


X6_TYPES = """X6PluginsType = TypedDict(
    "X6PluginsType",
    {
        "selection": NotRequired[typing.Union[bool, typing.Dict[str, typing.Any]]],
        "history": NotRequired[typing.Union[bool, typing.Dict[str, typing.Any]]],
        "keyboard": NotRequired[typing.Union[bool, typing.Dict[str, typing.Any]]],
        "snapline": NotRequired[typing.Union[bool, typing.Dict[str, typing.Any]]],
        "transform": NotRequired[typing.Union[bool, typing.Dict[str, typing.Any]]],
        "clipboard": NotRequired[typing.Union[bool, typing.Dict[str, typing.Any]]],
    },
)
X6DataType = TypedDict(
    "X6DataType",
    {
        "cells": NotRequired[typing.Sequence[typing.Dict[str, typing.Any]]],
        "nodes": NotRequired[typing.Sequence[typing.Dict[str, typing.Any]]],
        "edges": NotRequired[typing.Sequence[typing.Dict[str, typing.Any]]],
    },
)
X6EventType = TypedDict(
    "X6EventType",
    {
        "event": str,
        "id": str,
        "elementType": Literal["node", "edge"],
        "data": typing.Dict[str, typing.Any],
        "timestamp": NumberType,
    },
)
"""


L7_TYPES = """LeafletTileOptionsType = TypedDict(
    "LeafletTileOptionsType",
    {
        "subdomains": NotRequired[typing.Union[str, typing.Sequence[str]]],
        "attribution": NotRequired[str],
        "minZoom": NotRequired[NumberType],
        "maxZoom": NotRequired[NumberType],
        "tileSize": NotRequired[NumberType],
        "zoomOffset": NotRequired[NumberType],
    },
)
MapType = TypedDict(
    "MapType",
    {
        "type": NotRequired[Literal[
            "Map", "Gaode", "Baidu", "Tencent", "Mapbox", "MapLibre",
            "Leaflet", "Tianditu", "Google", "Earth",
        ]],
        "center": NotRequired[typing.Sequence[NumberType]],
        "zoom": NotRequired[NumberType],
        "minZoom": NotRequired[NumberType],
        "maxZoom": NotRequired[NumberType],
        "pitch": NotRequired[NumberType],
        "rotation": NotRequired[NumberType],
        "bearing": NotRequired[NumberType],
        "minPitch": NotRequired[NumberType],
        "maxPitch": NotRequired[NumberType],
        "rotateEnable": NotRequired[bool],
        "interactive": NotRequired[bool],
        "scrollZoom": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "boxZoom": NotRequired[bool],
        "dragRotate": NotRequired[bool],
        "dragPan": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "keyboard": NotRequired[bool],
        "doubleClickZoom": NotRequired[bool],
        "touchZoomRotate": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "touchPitch": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "cooperativeGestures": NotRequired[typing.Union[bool, typing.Mapping[str, typing.Any]]],
        "trackResize": NotRequired[bool],
        "renderWorldCopies": NotRequired[bool],
        "maxBounds": NotRequired[typing.Sequence[typing.Sequence[NumberType]]],
        "bounds": NotRequired[typing.Sequence[typing.Sequence[NumberType]]],
        "fitBoundsOptions": NotRequired[typing.Mapping[str, typing.Any]],
        "bearingSnap": NotRequired[NumberType],
        "fadeDuration": NotRequired[NumberType],
        "clickTolerance": NotRequired[NumberType],
        "pitchWithRotate": NotRequired[bool],
        "style": NotRequired[typing.Union[str, typing.Mapping[str, typing.Any]]],
        "tileOptions": NotRequired[LeafletTileOptionsType],
        "token": NotRequired[str],
        "accessToken": NotRequired[str],
        "version": NotRequired[str],
        "plugin": NotRequired[typing.Sequence[str]],
        "libraries": NotRequired[typing.Sequence[str]],
        "mapSize": NotRequired[NumberType],
        "attributionControl": NotRequired[bool],
        "logoVisible": NotRequired[bool],
        "offsetCoordinate": NotRequired[bool],
        "offsetZoom": NotRequired[NumberType],
        "antialias": NotRequired[bool],
        "viewMode": NotRequired[Literal["2D", "3D"]],
        "options": NotRequired[typing.Mapping[str, typing.Any]],
    },
)
ControlPositionType = Literal[
    "topright", "topleft", "bottomright", "bottomleft", "topcenter", "bottomcenter",
    "leftcenter", "rightcenter", "lefttop", "righttop", "leftbottom", "rightbottom",
]
SceneOptionsType = TypedDict(
    "SceneOptionsType",
    {
        "logoPosition": NotRequired[ControlPositionType],
        "logoVisible": NotRequired[bool],
        "antialias": NotRequired[bool],
        "stencil": NotRequired[bool],
        "preserveDrawingBuffer": NotRequired[bool],
        "renderer": NotRequired[Literal["device", "regl"]],
        "animate": NotRequired[bool],
        "debug": NotRequired[bool],
        "pickBufferScale": NotRequired[NumberType],
        "fitBoundsOptions": NotRequired[typing.Mapping[str, typing.Any]],
        "enableMultiPassRenderer": NotRequired[bool],
        "enableWebGPU": NotRequired[bool],
        "shaderCompilerPath": NotRequired[str],
    },
)
ViewStateType = TypedDict(
    "ViewStateType",
    {
        "center": NotRequired[typing.Sequence[NumberType]],
        "zoom": NotRequired[NumberType],
        "pitch": NotRequired[NumberType],
        "rotation": NotRequired[NumberType],
        "bounds": NotRequired[typing.Sequence[typing.Sequence[NumberType]]],
        "fitBoundsOptions": NotRequired[typing.Mapping[str, typing.Any]],
    },
)
GeoJSONVTOptionsType = TypedDict(
    "GeoJSONVTOptionsType",
    {
        "maxZoom": NotRequired[int],
        "indexMaxZoom": NotRequired[int],
        "indexMaxPoints": NotRequired[int],
        "tolerance": NotRequired[NumberType],
        "extent": NotRequired[int],
        "buffer": NotRequired[int],
        "lineMetrics": NotRequired[bool],
        "promoteId": NotRequired[typing.Optional[str]],
        "generateId": NotRequired[bool],
        "debug": NotRequired[Literal[0, 1, 2]],
    },
)
WMTSOptionsType = TypedDict(
    "WMTSOptionsType",
    {
        "layer": str,
        "tileMatrixset": str,
        "format": str,
        "version": NotRequired[str],
        "style": NotRequired[str],
        "service": NotRequired[str],
    },
)
TileRequestParametersType = TypedDict(
    "TileRequestParametersType",
    {
        "headers": NotRequired[typing.Mapping[str, str]],
        "method": NotRequired[Literal["GET", "POST", "PUT"]],
        "body": NotRequired[str],
        "type": NotRequired[Literal["string", "json", "arrayBuffer"]],
        "credentials": NotRequired[Literal["same-origin", "include"]],
        "collectResourceTiming": NotRequired[bool],
    },
)
TileBandType = TypedDict(
    "TileBandType",
    {
        "url": str,
        "bands": typing.Sequence[int],
    },
)
ParserType = TypedDict(
    "ParserType",
    {
        "type": Literal[
            "csv", "json", "geojson", "image", "raster", "rasterRgb",
            "rgb", "ndi", "rasterTile", "mvt", "geojsonvt",
        ],
        "x": NotRequired[str],
        "y": NotRequired[str],
        "x1": NotRequired[str],
        "y1": NotRequired[str],
        "coordinates": NotRequired[typing.Union[str, typing.Sequence[typing.Sequence[NumberType]]]],
        "geometry": NotRequired[str],
        "tileSize": NotRequired[int],
        "minZoom": NotRequired[NumberType],
        "maxZoom": NotRequired[NumberType],
        "zoomOffset": NotRequired[NumberType],
        "extent": NotRequired[typing.Sequence[NumberType]],
        "width": NotRequired[int],
        "height": NotRequired[int],
        "min": NotRequired[NumberType],
        "max": NotRequired[NumberType],
        "dataType": NotRequired[Literal[
            "image", "customImage", "arraybuffer", "rgb", "terrainRGB",
            "customRGB", "customArrayBuffer", "customTerrainRGB",
        ]],
        "updateStrategy": NotRequired[Literal["realtime", "overlap", "replace"]],
        "warp": NotRequired[bool],
        "requestParameters": NotRequired[TileRequestParametersType],
        "featureId": NotRequired[str],
        "sourceLayer": NotRequired[str],
        "coord": NotRequired[str],
        "geojsonvtOptions": NotRequired[GeoJSONVTOptionsType],
        "wmtsOptions": NotRequired[WMTSOptionsType],
        "format": NotRequired[FunctionPropsType],
        "operation": NotRequired[typing.Any],
        "getCustomData": NotRequired[FunctionPropsType],
        "getURLFromTemplate": NotRequired[FunctionPropsType],
        "transformResponse": NotRequired[FunctionPropsType],
    },
)
AggregateTransformType = TypedDict(
    "AggregateTransformType",
    {
        "type": Literal["grid", "hexagon"],
        "size": NumberType,
        "field": NotRequired[str],
        "method": NotRequired[typing.Union[
            Literal["count", "max", "min", "sum", "mean"], FunctionPropsType,
        ]],
    },
)
JoinTransformType = TypedDict(
    "JoinTransformType",
    {
        "type": Literal["join"],
        "sourceField": str,
        "targetField": str,
        "data": typing.Sequence[typing.Any],
    },
)
CallbackTransformType = TypedDict(
    "CallbackTransformType",
    {
        "type": Literal["map", "filter"],
        "callback": FunctionPropsType,
    },
)
SourceTransformType = typing.Union[
    AggregateTransformType,
    JoinTransformType,
    CallbackTransformType,
    typing.Mapping[str, typing.Any],
]
ClusterOptionsType = TypedDict(
    "ClusterOptionsType",
    {
        "radius": NotRequired[NumberType],
        "minZoom": NotRequired[NumberType],
        "maxZoom": NotRequired[NumberType],
        "zoom": NotRequired[NumberType],
        "bbox": NotRequired[typing.Sequence[NumberType]],
        "field": NotRequired[str],
        "method": NotRequired[typing.Union[
            Literal["count", "max", "min", "sum", "mean"], FunctionPropsType,
        ]],
    },
)
SourceOptionsType = TypedDict(
    "SourceOptionsType",
    {
        "parser": NotRequired[typing.Union[ParserType, typing.Mapping[str, typing.Any]]],
        "transforms": NotRequired[typing.Sequence[SourceTransformType]],
        "cluster": NotRequired[bool],
        "clusterOptions": NotRequired[ClusterOptionsType],
        "autoRender": NotRequired[bool],
    },
)
SourceType = TypedDict(
    "SourceType",
    {
        "data": typing.Any,
        "options": NotRequired[typing.Union[SourceOptionsType, typing.Mapping[str, typing.Any]]],
    },
)
LayerOptionsType = TypedDict(
    "LayerOptionsType",
    {
        "autoFit": NotRequired[bool],
        "zIndex": NotRequired[NumberType],
        "minZoom": NotRequired[NumberType],
        "maxZoom": NotRequired[NumberType],
        "visible": NotRequired[bool],
        "blend": NotRequired[Literal["normal", "additive", "subtractive", "min", "max", "none"]],
        "fitBoundsOptions": NotRequired[typing.Mapping[str, typing.Any]],
        "mask": NotRequired[bool],
        "maskLayers": NotRequired[typing.Sequence[str]],
        "enableMask": NotRequired[bool],
        "maskInside": NotRequired[bool],
        "maskOperation": NotRequired[Literal["and", "or"]],
        "pickingBuffer": NotRequired[NumberType],
        "enablePropagation": NotRequired[bool],
        "enableRelativeCoordinates": NotRequired[bool],
        "enablePicking": NotRequired[bool],
        "featureId": NotRequired[str],
        "sourceLayer": NotRequired[str],
    },
)
ChannelMappingType = TypedDict(
    "ChannelMappingType",
    {"field": str, "values": NotRequired[typing.Any]},
)
ShapeType = typing.Union[
    str,
    typing.Sequence[str],
    ChannelMappingType,
    typing.Mapping[str, typing.Any],
]
ColorType = typing.Union[
    str,
    typing.Sequence[str],
    ChannelMappingType,
    typing.Mapping[str, typing.Any],
]
SizeType = typing.Union[
    NumberType,
    typing.Sequence[NumberType],
    ChannelMappingType,
    typing.Mapping[str, typing.Any],
]
RotateType = typing.Union[NumberType, ChannelMappingType, typing.Mapping[str, typing.Any]]
TextureType = typing.Union[
    str,
    typing.Sequence[str],
    ChannelMappingType,
    typing.Mapping[str, typing.Any],
]
FilterType = typing.Union[FunctionPropsType, ChannelMappingType, typing.Mapping[str, typing.Any]]
ScaleConfigType = TypedDict(
    "ScaleConfigType",
    {
        "type": NotRequired[Literal[
            "linear", "power", "log", "identity", "time", "quantile",
            "quantize", "threshold", "diverging", "sequential", "cat", "custom",
        ]],
        "neutral": NotRequired[NumberType],
        "field": NotRequired[str],
        "domain": NotRequired[typing.Sequence[typing.Any]],
        "range": NotRequired[typing.Sequence[typing.Any]],
        "unknown": NotRequired[typing.Any],
        "ticks": NotRequired[typing.Sequence[typing.Any]],
        "nice": NotRequired[bool],
        "clamp": NotRequired[bool],
        "format": NotRequired[FunctionPropsType],
    },
)
ScaleType = typing.Mapping[
    str,
    typing.Union[ScaleConfigType, typing.Mapping[str, typing.Any]],
]
AnimateOptionsType = TypedDict(
    "AnimateOptionsType",
    {
        "enable": NotRequired[bool],
        "type": NotRequired[str],
        "interval": NotRequired[NumberType],
        "duration": NotRequired[NumberType],
        "trailLength": NotRequired[NumberType],
        "repeat": NotRequired[NumberType],
        "speed": NotRequired[NumberType],
        "rings": NotRequired[NumberType],
    },
)
ActiveOptionsType = TypedDict(
    "ActiveOptionsType",
    {
        "color": typing.Union[str, typing.Sequence[NumberType]],
        "mix": NotRequired[NumberType],
    },
)
BaseStyleType = TypedDict(
    "BaseStyleType",
    {
        "opacity": NotRequired[NumberType],
        "depth": NotRequired[bool],
        "blend": NotRequired[str],
        "raisingHeight": NotRequired[NumberType],
        "heightfixed": NotRequired[bool],
        "zIndex": NotRequired[NumberType],
        "mask": NotRequired[bool],
        "maskInside": NotRequired[bool],
        "enableRelativeCoordinates": NotRequired[bool],
        "color": NotRequired[str],
        "size": NotRequired[NumberType],
    },
)
PointShapeNameType = typing.Union[
    Literal[
        "circle", "square", "triangle", "hexagon", "pentagon", "octogon",
        "hexagram", "rhombus", "vesica", "cylinder", "triangleColumn",
        "hexagonColumn", "squareColumn", "text", "image", "simple", "dot", "radar",
    ],
    str,
]
PointShapeType = typing.Union[
    PointShapeNameType,
    typing.Sequence[PointShapeNameType],
    ChannelMappingType,
    typing.Mapping[str, typing.Any],
]
PointAnchorType = Literal[
    "center", "top", "top-right", "right", "bottom-right", "bottom",
    "bottom-left", "left", "top-left", "bottom-center",
]
OpacityLinearType = TypedDict(
    "OpacityLinearType",
    {
        "enable": bool,
        "dir": Literal["up", "down"],
    },
)
PointStyleType = TypedDict(
    "PointStyleType",
    {
        "opacity": NotRequired[NumberType],
        "strokeOpacity": NotRequired[NumberType],
        "strokeWidth": NotRequired[NumberType],
        "stroke": NotRequired[str],
        "blur": NotRequired[NumberType],
        "offsets": NotRequired[typing.Sequence[NumberType]],
        "rotation": NotRequired[NumberType],
        "unit": NotRequired[Literal["pixel", "meter"]],
        "raisingHeight": NotRequired[NumberType],
        "heightfixed": NotRequired[bool],
        "depth": NotRequired[bool],
        "lightEnable": NotRequired[bool],
        "billboard": NotRequired[bool],
        "anchor": NotRequired[PointAnchorType],
        "textOffset": NotRequired[typing.Sequence[NumberType]],
        "textAnchor": NotRequired[PointAnchorType],
        "spacing": NotRequired[NumberType],
        "padding": NotRequired[typing.Sequence[NumberType]],
        "backgroundColor": NotRequired[str],
        "backgroundPadding": NotRequired[typing.Union[NumberType, typing.Sequence[NumberType]]],
        "backgroundRadius": NotRequired[NumberType],
        "backgroundShape": NotRequired[Literal["rect", "circle", "circle-rect"]],
        "halo": NotRequired[NumberType],
        "gamma": NotRequired[NumberType],
        "fontWeight": NotRequired[typing.Union[str, NumberType]],
        "fontFamily": NotRequired[str],
        "textAllowOverlap": NotRequired[bool],
        "allowOverlap": NotRequired[bool],
        "pickLight": NotRequired[bool],
        "sourceColor": NotRequired[str],
        "targetColor": NotRequired[str],
        "opacityLinear": NotRequired[OpacityLinearType],
        "speed": NotRequired[NumberType],
        "relativeOrigin": NotRequired[typing.Sequence[NumberType]],
        "coord": NotRequired[str],
        "featureId": NotRequired[str],
        "sourceLayer": NotRequired[str],
    },
)
LineShapeType = Literal["line", "arc", "arc3d", "greatcircle", "wall", "flowline", "simple"]
ArrowType = Literal["circle", "triangle", "rect", "diamond", "classic", "halfTriangle", "none"]
ArrowOptionsType = TypedDict(
    "ArrowOptionsType",
    {
        "type": ArrowType,
        "width": NotRequired[NumberType],
        "height": NotRequired[NumberType],
        "radius": NotRequired[NumberType],
    },
)
LineSymbolType = TypedDict(
    "LineSymbolType",
    {
        "source": typing.Union[ArrowType, ArrowOptionsType],
        "target": typing.Union[ArrowType, ArrowOptionsType],
    },
)
ColorRampType = TypedDict(
    "ColorRampType",
    {
        "type": NotRequired[Literal["cat", "linear", "quantize", "custom"]],
        "positions": typing.Sequence[NumberType],
        "colors": typing.Sequence[str],
    },
)
LineStyleType = TypedDict(
    "LineStyleType",
    {
        "opacity": NotRequired[NumberType],
        "lineType": NotRequired[Literal["solid", "dash"]],
        "dashArray": NotRequired[typing.Sequence[NumberType]],
        "segmentNumber": NotRequired[int],
        "forward": NotRequired[bool],
        "lineTexture": NotRequired[bool],
        "iconStep": NotRequired[NumberType],
        "iconStepCount": NotRequired[NumberType],
        "textureBlend": NotRequired[Literal["normal", "replace"]],
        "linearDir": NotRequired[Literal["vertical", "horizontal"]],
        "sourceColor": NotRequired[str],
        "targetColor": NotRequired[str],
        "thetaOffset": NotRequired[NumberType],
        "globalArcHeight": NotRequired[NumberType],
        "vertexHeightScale": NotRequired[NumberType],
        "borderWidth": NotRequired[NumberType],
        "borderColor": NotRequired[str],
        "strokeWidth": NotRequired[NumberType],
        "stroke": NotRequired[str],
        "strokeOpacity": NotRequired[NumberType],
        "blur": NotRequired[typing.Sequence[NumberType]],
        "symbol": NotRequired[LineSymbolType],
        "rampColors": NotRequired[ColorRampType],
        "gapWidth": NotRequired[NumberType],
        "offsets": NotRequired[typing.Sequence[NumberType]],
        "raisingHeight": NotRequired[NumberType],
        "heightfixed": NotRequired[bool],
        "depth": NotRequired[bool],
        "relativeOrigin": NotRequired[typing.Sequence[NumberType]],
        "coord": NotRequired[str],
        "featureId": NotRequired[str],
        "sourceLayer": NotRequired[str],
        "enablePicking": NotRequired[bool],
        "workerEnabled": NotRequired[bool],
    },
)
PolygonShapeNameType = typing.Union[
    Literal[
        "fill", "extrude", "extrusion", "line", "water", "ocean",
    ],
    PointShapeNameType,
]
PolygonShapeType = typing.Union[
    PolygonShapeNameType,
    typing.Sequence[PolygonShapeNameType],
    ChannelMappingType,
    typing.Mapping[str, typing.Any],
]
PolygonOpacityLinearType = TypedDict(
    "PolygonOpacityLinearType",
    {
        "enable": bool,
        "dir": Literal["in", "out"],
    },
)
PolygonStyleType = TypedDict(
    "PolygonStyleType",
    {
        "opacity": NotRequired[NumberType],
        "stroke": NotRequired[str],
        "strokeWidth": NotRequired[NumberType],
        "strokeOpacity": NotRequired[NumberType],
        "depth": NotRequired[bool],
        "raisingHeight": NotRequired[NumberType],
        "heightfixed": NotRequired[bool],
        "relativeOrigin": NotRequired[typing.Sequence[NumberType]],
        "coord": NotRequired[str],
        "opacityLinear": NotRequired[PolygonOpacityLinearType],
        "topsurface": NotRequired[bool],
        "sidesurface": NotRequired[bool],
        "mapTexture": NotRequired[str],
        "sourceColor": NotRequired[str],
        "targetColor": NotRequired[str],
        "pickLight": NotRequired[bool],
        "extrusionBase": NotRequired[NumberType],
        "waterTexture": NotRequired[str],
        "speed": NotRequired[NumberType],
        "watercolor": NotRequired[str],
        "watercolor2": NotRequired[str],
        "featureId": NotRequired[str],
        "sourceLayer": NotRequired[str],
    },
)
HeatmapStyleType = TypedDict(
    "HeatmapStyleType",
    {
        "opacity": NotRequired[NumberType],
        "intensity": NotRequired[NumberType],
        "radius": NotRequired[NumberType],
        "angle": NotRequired[NumberType],
        "rampColors": NotRequired[typing.Mapping[str, typing.Any]],
        "coverage": NotRequired[NumberType],
    },
)
RasterStyleType = TypedDict(
    "RasterStyleType",
    {
        "opacity": NotRequired[NumberType],
        "domain": NotRequired[typing.Sequence[NumberType]],
        "noDataValue": NotRequired[NumberType],
        "clampLow": NotRequired[bool],
        "clampHigh": NotRequired[bool],
        "rampColors": NotRequired[ColorRampType],
        "channelRMax": NotRequired[NumberType],
        "channelGMax": NotRequired[NumberType],
        "channelBMax": NotRequired[NumberType],
        "rScaler": NotRequired[NumberType],
        "gScaler": NotRequired[NumberType],
        "bScaler": NotRequired[NumberType],
        "offset": NotRequired[NumberType],
    },
)
RasterParserType = TypedDict(
    "RasterParserType",
    {
        "type": Literal["raster", "rasterRgb", "rgb", "ndi", "image", "rasterTile"],
        "extent": NotRequired[typing.Sequence[NumberType]],
        "coordinates": NotRequired[typing.Sequence[typing.Sequence[NumberType]]],
        "width": NotRequired[int],
        "height": NotRequired[int],
        "min": NotRequired[NumberType],
        "max": NotRequired[NumberType],
        "bands": NotRequired[typing.Sequence[int]],
        "countCut": NotRequired[typing.Sequence[NumberType]],
        "RMinMax": NotRequired[typing.Sequence[NumberType]],
        "GMinMax": NotRequired[typing.Sequence[NumberType]],
        "BMinMax": NotRequired[typing.Sequence[NumberType]],
        "tileSize": NotRequired[int],
        "minZoom": NotRequired[NumberType],
        "maxZoom": NotRequired[NumberType],
        "zoomOffset": NotRequired[NumberType],
        "dataType": NotRequired[Literal[
            "image", "customImage", "arraybuffer", "rgb", "terrainRGB",
            "customRGB", "customArrayBuffer", "customTerrainRGB",
        ]],
        "updateStrategy": NotRequired[Literal["realtime", "overlap", "replace"]],
        "warp": NotRequired[bool],
        "requestParameters": NotRequired[TileRequestParametersType],
        "format": NotRequired[FunctionPropsType],
        "operation": NotRequired[typing.Any],
        "getCustomData": NotRequired[FunctionPropsType],
        "getURLFromTemplate": NotRequired[FunctionPropsType],
        "transformResponse": NotRequired[FunctionPropsType],
    },
)
RasterSourceOptionsType = TypedDict(
    "RasterSourceOptionsType",
    {
        "parser": RasterParserType,
        "autoRender": NotRequired[bool],
    },
)
RasterSourceType = TypedDict(
    "RasterSourceType",
    {
        "data": typing.Union[
            str,
            typing.Sequence[str],
            typing.Sequence[NumberType],
            typing.Sequence[typing.Sequence[NumberType]],
            typing.Sequence[TileBandType],
            typing.Mapping[str, typing.Any],
            typing.Sequence[typing.Mapping[str, typing.Any]],
        ],
        "options": RasterSourceOptionsType,
    },
)
ImageParserType = TypedDict(
    "ImageParserType",
    {
        "type": Literal["image"],
        "extent": NotRequired[typing.Sequence[NumberType]],
        "coordinates": NotRequired[typing.Sequence[typing.Sequence[NumberType]]],
        "requestParameters": NotRequired[typing.Mapping[str, typing.Any]],
    },
)
ImageSourceOptionsType = TypedDict(
    "ImageSourceOptionsType",
    {
        "parser": ImageParserType,
        "autoRender": NotRequired[bool],
    },
)
ImageSourceType = TypedDict(
    "ImageSourceType",
    {
        "data": typing.Union[str, typing.Sequence[str]],
        "options": ImageSourceOptionsType,
    },
)
ImageStyleType = TypedDict(
    "ImageStyleType",
    {
        "opacity": NotRequired[NumberType],
        "brightness": NotRequired[NumberType],
        "contrast": NotRequired[NumberType],
        "saturation": NotRequired[NumberType],
        "gamma": NotRequired[NumberType],
    },
)
GeometryStyleType = TypedDict(
    "GeometryStyleType",
    {
        "opacity": NotRequired[NumberType],
        "mapTexture": NotRequired[str],
        "terrainTexture": NotRequired[str],
        "center": NotRequired[typing.Sequence[NumberType]],
        "width": NotRequired[NumberType],
        "height": NotRequired[NumberType],
        "widthSegments": NotRequired[int],
        "heightSegments": NotRequired[int],
        "terrainClipHeight": NotRequired[NumberType],
        "rgb2height": NotRequired[FunctionPropsType],
        "canvasWidth": NotRequired[int],
        "canvasHeight": NotRequired[int],
        "drawCanvas": NotRequired[FunctionPropsType],
        "spriteAnimate": NotRequired[Literal["up", "down"]],
        "spriteRadius": NotRequired[NumberType],
        "spriteCount": NotRequired[int],
        "spriteSpeed": NotRequired[NumberType],
        "spriteTop": NotRequired[NumberType],
        "spriteBottom": NotRequired[NumberType],
        "spriteUpdate": NotRequired[NumberType],
        "spriteScale": NotRequired[NumberType],
    },
)
CityBuildingSweepType = TypedDict(
    "CityBuildingSweepType",
    {
        "enable": bool,
        "sweepRadius": NumberType,
        "sweepColor": str,
        "sweepSpeed": NumberType,
        "sweepCenter": NotRequired[typing.Sequence[NumberType]],
    },
)
CityBuildingStyleType = TypedDict(
    "CityBuildingStyleType",
    {
        "opacity": NotRequired[NumberType],
        "baseColor": NotRequired[str],
        "brightColor": NotRequired[str],
        "windowColor": NotRequired[str],
        "time": NotRequired[NumberType],
        "sweep": NotRequired[CityBuildingSweepType],
    },
)
GeometryShapeType = Literal["plane", "sprite", "billboard"]
class LayerBaseType(TypedDict):
    id: str
    source: SourceType
    options: NotRequired[typing.Union[LayerOptionsType, typing.Mapping[str, typing.Any]]]
    texture: NotRequired[TextureType]
    animate: NotRequired[typing.Union[bool, AnimateOptionsType]]
    active: NotRequired[typing.Union[bool, ActiveOptionsType]]
    select: NotRequired[typing.Union[bool, ActiveOptionsType]]
    visible: NotRequired[bool]
class PointLayerType(LayerBaseType):
    type: Literal["point"]
    shape: NotRequired[PointShapeType]
    color: NotRequired[ColorType]
    size: NotRequired[SizeType]
    rotate: NotRequired[RotateType]
    filter: NotRequired[FilterType]
    scale: NotRequired[ScaleType]
    style: NotRequired[typing.Union[PointStyleType, BaseStyleType, typing.Mapping[str, typing.Any]]]
class LineLayerType(LayerBaseType):
    type: Literal["line"]
    shape: NotRequired[LineShapeType]
    color: NotRequired[ColorType]
    size: NotRequired[SizeType]
    filter: NotRequired[FilterType]
    scale: NotRequired[ScaleType]
    style: NotRequired[typing.Union[LineStyleType, BaseStyleType, typing.Mapping[str, typing.Any]]]
class PolygonLayerType(LayerBaseType):
    type: Literal["polygon"]
    shape: NotRequired[PolygonShapeType]
    color: NotRequired[ColorType]
    size: NotRequired[SizeType]
    filter: NotRequired[FilterType]
    scale: NotRequired[ScaleType]
    style: NotRequired[typing.Union[PolygonStyleType, BaseStyleType, typing.Mapping[str, typing.Any]]]
class HeatmapLayerType(LayerBaseType):
    type: Literal["heatmap"]
    shape: NotRequired[ShapeType]
    color: NotRequired[ColorType]
    size: NotRequired[SizeType]
    filter: NotRequired[FilterType]
    scale: NotRequired[ScaleType]
    style: NotRequired[typing.Union[HeatmapStyleType, BaseStyleType, typing.Mapping[str, typing.Any]]]
class RasterLayerType(TypedDict):
    id: str
    type: Literal["raster"]
    source: RasterSourceType
    options: NotRequired[typing.Union[LayerOptionsType, typing.Mapping[str, typing.Any]]]
    animate: NotRequired[typing.Union[bool, AnimateOptionsType]]
    active: NotRequired[typing.Union[bool, ActiveOptionsType]]
    select: NotRequired[typing.Union[bool, ActiveOptionsType]]
    visible: NotRequired[bool]
    style: NotRequired[typing.Union[RasterStyleType, typing.Mapping[str, typing.Any]]]
class TileDebugLayerType(TypedDict):
    id: str
    type: Literal["tileDebug"]
    options: NotRequired[typing.Union[LayerOptionsType, typing.Mapping[str, typing.Any]]]
    style: NotRequired[typing.Mapping[str, typing.Any]]
    visible: NotRequired[bool]
class ImageLayerType(TypedDict):
    id: str
    type: Literal["image"]
    source: ImageSourceType
    options: NotRequired[typing.Union[LayerOptionsType, typing.Mapping[str, typing.Any]]]
    animate: NotRequired[typing.Union[bool, AnimateOptionsType]]
    active: NotRequired[typing.Union[bool, ActiveOptionsType]]
    select: NotRequired[typing.Union[bool, ActiveOptionsType]]
    visible: NotRequired[bool]
    style: NotRequired[typing.Union[ImageStyleType, typing.Mapping[str, typing.Any]]]
class GeometryLayerType(TypedDict):
    id: str
    type: Literal["geometry"]
    source: NotRequired[SourceType]
    options: NotRequired[typing.Union[LayerOptionsType, typing.Mapping[str, typing.Any]]]
    texture: NotRequired[TextureType]
    animate: NotRequired[typing.Union[bool, AnimateOptionsType]]
    active: NotRequired[typing.Union[bool, ActiveOptionsType]]
    select: NotRequired[typing.Union[bool, ActiveOptionsType]]
    visible: NotRequired[bool]
    shape: NotRequired[GeometryShapeType]
    color: NotRequired[ColorType]
    size: NotRequired[SizeType]
    rotate: NotRequired[RotateType]
    filter: NotRequired[FilterType]
    scale: NotRequired[ScaleType]
    style: NotRequired[typing.Union[GeometryStyleType, BaseStyleType, typing.Mapping[str, typing.Any]]]
class CanvasLayerOptionsType(TypedDict):
    zIndex: NotRequired[int]
    contextType: NotRequired[Literal["canvas2d", "webgl", "webgl2", "webgpu"]]
    getContext: NotRequired[FunctionPropsType]
    trigger: NotRequired[Literal["change", "end"]]
class CanvasLayerType(TypedDict):
    id: str
    type: Literal["canvas"]
    options: NotRequired[typing.Union[CanvasLayerOptionsType, typing.Mapping[str, typing.Any]]]
    draw: FunctionPropsType
    visible: NotRequired[bool]
class CityBuildingLayerType(LayerBaseType):
    type: Literal["cityBuilding"]
    color: NotRequired[ColorType]
    size: NotRequired[SizeType]
    filter: NotRequired[FilterType]
    scale: NotRequired[ScaleType]
    style: NotRequired[typing.Union[CityBuildingStyleType, BaseStyleType, typing.Mapping[str, typing.Any]]]
    light: NotRequired[NumberType]
LayerType = typing.Union[
    PointLayerType,
    LineLayerType,
    PolygonLayerType,
    HeatmapLayerType,
    RasterLayerType,
    TileDebugLayerType,
    ImageLayerType,
    GeometryLayerType,
    CanvasLayerType,
    CityBuildingLayerType,
]
MarkerType = TypedDict(
    "MarkerType",
    {
        "id": str,
        "lngLat": typing.Sequence[NumberType],
        "color": NotRequired[str],
        "className": NotRequired[str],
        "style": NotRequired[typing.Mapping[str, typing.Union[str, NumberType]]],
        "anchor": NotRequired[Literal[
            "center", "top", "bottom", "bottom-center", "left", "right",
            "top-left", "top-right", "bottom-left", "bottom-right",
        ]],
        "offsets": NotRequired[typing.Sequence[NumberType]],
        "draggable": NotRequired[bool],
        "overflowHide": NotRequired[bool],
        "data": NotRequired[typing.Any],
    },
)
MarkerClusterOptionType = TypedDict(
    "MarkerClusterOptionType",
    {
        "className": NotRequired[str],
        "style": NotRequired[typing.Mapping[str, typing.Union[str, NumberType]]],
        "field": NotRequired[str],
        "method": NotRequired[Literal["sum", "max", "min", "mean"]],
        "radius": NotRequired[NumberType],
        "maxZoom": NotRequired[NumberType],
        "minZoom": NotRequired[NumberType],
        "zoom": NotRequired[NumberType],
    },
)
MarkerDefaultsType = TypedDict(
    "MarkerDefaultsType",
    {
        "color": NotRequired[str],
        "className": NotRequired[str],
        "style": NotRequired[typing.Mapping[str, typing.Union[str, NumberType]]],
    },
)
MarkerLayerOptionsType = TypedDict(
    "MarkerLayerOptionsType",
    {
        "cluster": NotRequired[bool],
        "clusterOption": NotRequired[MarkerClusterOptionType],
        "markerOption": NotRequired[MarkerDefaultsType],
    },
)
LayerSwitchItemType = TypedDict(
    "LayerSwitchItemType",
    {
        "layer": str,
        "name": NotRequired[str],
        "img": NotRequired[str],
    },
)
ControlOptionItemType = TypedDict(
    "ControlOptionItemType",
    {
        "value": str,
        "text": str,
        "img": NotRequired[str],
    },
)
ControlType = TypedDict(
    "ControlType",
    {
        "type": Literal[
            "zoom", "scale", "logo", "fullscreen", "geoLocate",
            "exportImage", "layerSwitch", "mouseLocation", "mapTheme", "swipe",
        ],
        "id": NotRequired[str],
        "name": NotRequired[str],
        "position": NotRequired[ControlPositionType],
        "className": NotRequired[str],
        "style": NotRequired[str],
        "btnText": NotRequired[str],
        "title": NotRequired[str],
        "vertical": NotRequired[bool],
        "zoomInText": NotRequired[str],
        "zoomInTitle": NotRequired[str],
        "zoomOutText": NotRequired[str],
        "zoomOutTitle": NotRequired[str],
        "showZoom": NotRequired[bool],
        "lockWidth": NotRequired[bool],
        "maxWidth": NotRequired[NumberType],
        "metric": NotRequired[bool],
        "imperial": NotRequired[bool],
        "updateWhenIdle": NotRequired[bool],
        "img": NotRequired[str],
        "href": NotRequired[typing.Optional[str]],
        "exitBtnText": NotRequired[str],
        "exitTitle": NotRequired[str],
        "transform": NotRequired[FunctionPropsType],
        "imageType": NotRequired[Literal["png", "jpeg"]],
        "popperPlacement": NotRequired[Literal[
            "top-start", "top", "top-end", "left-start", "left", "left-end",
            "bottom-start", "bottom", "bottom-end", "right-start", "right", "right-end",
        ]],
        "popperClassName": NotRequired[str],
        "popperTrigger": NotRequired[Literal["click", "hover"]],
        "layers": NotRequired[typing.Sequence[typing.Union[str, LayerSwitchItemType]]],
        "rightLayers": NotRequired[typing.Sequence[str]],
        "multiple": NotRequired[bool],
        "defaultValue": NotRequired[typing.Union[str, typing.Sequence[str]]],
        "options": NotRequired[typing.Sequence[ControlOptionItemType]],
        "ratio": NotRequired[NumberType],
        "orientation": NotRequired[Literal["vertical", "horizontal"]],
    },
)
LayerPopupFieldType = TypedDict(
    "LayerPopupFieldType",
    {
        "field": str,
        "formatField": NotRequired[typing.Union[str, FunctionPropsType]],
        "formatValue": NotRequired[typing.Union[str, FunctionPropsType]],
        "getValue": NotRequired[FunctionPropsType],
    },
)
LayerPopupItemType = TypedDict(
    "LayerPopupItemType",
    {
        "layer": str,
        "fields": NotRequired[typing.Sequence[typing.Union[str, LayerPopupFieldType]]],
        "title": NotRequired[typing.Union[str, FunctionPropsType]],
        "customContent": NotRequired[typing.Union[str, FunctionPropsType]],
    },
)
PopupType = TypedDict(
    "PopupType",
    {
        "id": str,
        "type": NotRequired[Literal["popup", "layerPopup"]],
        "visible": NotRequired[bool],
        "lngLat": NotRequired[typing.Sequence[NumberType]],
        "text": NotRequired[str],
        "html": NotRequired[str],
        "title": NotRequired[str],
        "closeButton": NotRequired[bool],
        "closeButtonOffsets": NotRequired[typing.Sequence[NumberType]],
        "closeOnClick": NotRequired[bool],
        "closeOnEsc": NotRequired[bool],
        "maxWidth": NotRequired[str],
        "anchor": NotRequired[Literal[
            "center", "top", "top-left", "top-right", "bottom",
            "bottom-left", "bottom-right", "left", "right",
        ]],
        "offsets": NotRequired[typing.Sequence[NumberType]],
        "stopPropagation": NotRequired[bool],
        "autoPan": NotRequired[bool],
        "autoClose": NotRequired[bool],
        "followCursor": NotRequired[bool],
        "className": NotRequired[str],
        "style": NotRequired[str],
        "items": NotRequired[typing.Sequence[LayerPopupItemType]],
        "trigger": NotRequired[Literal["hover", "click", "touchend", "touchstart"]],
    },
)
ExportDataType = TypedDict(
    "ExportDataType",
    {
        "controlId": str,
        "imageType": Literal["png", "jpeg"],
        "dataUrl": str,
        "timestamp": NumberType,
    },
)
FeatureType = TypedDict(
    "FeatureType",
    {"layerId": str, "featureId": int, "feature": typing.Any},
)
LngLatType = TypedDict("LngLatType", {"lng": NumberType, "lat": NumberType})
PointType = TypedDict("PointType", {"x": NumberType, "y": NumberType})
EventType = TypedDict(
    "EventType",
    {
        "targetType": Literal["layer", "marker"],
        "event": str,
        "layerId": NotRequired[str],
        "markerId": NotRequired[str],
        "featureId": NotRequired[int],
        "feature": NotRequired[typing.Any],
        "data": NotRequired[typing.Any],
        "lngLat": NotRequired[LngLatType],
        "point": NotRequired[PointType],
        "timestamp": NumberType,
    },
)
RelayoutType = TypedDict(
    "RelayoutType",
    {
        "event": Literal["loaded", "moveend", "viewState", "resize"],
        "center": typing.Sequence[NumberType],
        "zoom": NumberType,
        "pitch": NumberType,
        "rotation": NumberType,
        "bounds": typing.Sequence[typing.Sequence[NumberType]],
        "size": typing.Sequence[NumberType],
        "minZoom": NumberType,
        "maxZoom": NumberType,
        "mapType": str,
        "timestamp": NumberType,
    },
)
ErrorType = TypedDict(
    "ErrorType",
    {
        "phase": Literal["initialize", "scene", "layers", "markers", "components"],
        "name": str,
        "message": str,
        "timestamp": NumberType,
    },
)"""

G6_TYPES = """G6NodeType = TypedDict(
    "G6NodeType",
    {
        "id": str,
        "data": NotRequired[typing.Dict[str, typing.Any]],
        "style": NotRequired[typing.Dict[str, typing.Any]],
        "combo": NotRequired[str],
        "children": NotRequired[typing.Sequence[str]],
        "states": NotRequired[typing.Sequence[str]],
        "type": NotRequired[str],
    },
)
G6EdgeType = TypedDict(
    "G6EdgeType",
    {
        "id": NotRequired[str],
        "source": str,
        "target": str,
        "data": NotRequired[typing.Dict[str, typing.Any]],
        "style": NotRequired[typing.Dict[str, typing.Any]],
        "states": NotRequired[typing.Sequence[str]],
        "type": NotRequired[str],
    },
)
G6DataType = TypedDict(
    "G6DataType",
    {
        "nodes": NotRequired[typing.Sequence[G6NodeType]],
        "edges": NotRequired[typing.Sequence[G6EdgeType]],
        "combos": NotRequired[typing.Sequence[typing.Dict[str, typing.Any]]],
    },
)
G6EventType = TypedDict(
    "G6EventType",
    {
        "event": str,
        "elementType": Literal["node", "edge", "combo"],
        "id": str,
        "data": typing.Dict[str, typing.Any],
        "timestamp": NumberType,
    },
)
"""


custom_imports: dict[str, list[str]] = {
    "G6": [G6_TYPES],
    "L7": [_FUNCTION_PROPS_TYPE_IMPORTS, L7_TYPES],
    "X6": [X6_TYPES],
    "App": [_FUNCTION_PROPS_TYPE_IMPORTS, _MESSAGE_GLOBAL_CONFIG_TYPE_IMPORTS],
    "Message": [_FUNCTION_PROPS_TYPE_IMPORTS, _MESSAGE_CONFIG_TYPE_IMPORTS],
    "Icon": [_ICON_NAME_IMPORTS],
    "ColorPicker": [_COLOR_PICKER_TYPE_IMPORTS],
    "DatePicker": [_DATE_PICKER_TYPE_IMPORTS],
    "DateRangePicker": [_DATE_PICKER_TYPE_IMPORTS],
    "TimePicker": [_TIME_PICKER_TYPE_IMPORTS],
    "TimeRangePicker": [_TIME_PICKER_TYPE_IMPORTS],
    "Menu": [_MENU_TYPE_IMPORTS],
    "Table": [_TABLE_SORTER_RESULT_TYPE_IMPORTS],
    "Listy": [_FUNCTION_PROPS_TYPE_IMPORTS, _LISTY_TYPE_IMPORTS],
    "Masonry": [_MASONRY_TYPE_IMPORTS],
    "G2": [_G2_IMAGE_EXPORT_TYPE_IMPORTS],
    "Infographic": [_INFOGRAPHIC_CONFIG_TYPE_IMPORTS],
    "S2": [_S2_TYPE_IMPORTS],
    "SocketIO": [_SOCKET_IO_OPTIONS_TYPE_IMPORTS],
}

custom_props: dict[str, dict[str, TypeGenerator]] = {
    "L7": _with_style(
        {
            "map": _static_type("MapType"),
            "layers": _static_type("typing.Sequence[LayerType]"),
            "markers": _static_type("typing.Sequence[MarkerType]"),
            "markerLayer": _static_type("MarkerLayerOptionsType"),
            "popups": _static_type("typing.Sequence[PopupType]"),
            "controls": _static_type("typing.Sequence[typing.Union[str, ControlType]]"),
            "options": _static_type("SceneOptionsType"),
            "viewState": _static_type("ViewStateType"),
            "images": _static_type("typing.Mapping[str, str]"),
            "labels": _static_type("typing.Mapping[str, str]"),
            "clickData": _static_type("EventType"),
            "hoverData": _static_type("EventType"),
            "selectedData": _static_type("typing.Sequence[FeatureType]"),
            "relayoutData": _static_type("RelayoutType"),
            "errorData": _static_type("ErrorType"),
            "exportData": _static_type("ExportDataType"),
        }
    ),
    "X6": _with_style(
        {
            "data": _static_type("X6DataType"),
            "plugins": _static_type("X6PluginsType"),
            "options": mapping_prop,
            "clickData": _static_type("X6EventType"),
            "hoverData": _static_type("X6EventType"),
            "selectedData": _static_type("X6DataType"),
            "relayoutData": mapping_prop,
        }
    ),
    "G6": _with_style(
        {
            "data": _static_type("G6DataType"),
            "options": mapping_prop,
            "clickData": _static_type("G6EventType"),
            "hoverData": _static_type("G6EventType"),
            "selectedData": _static_type("G6DataType"),
            "relayoutData": _static_type("G6DataType"),
        }
    ),
    "*": _with_style({}),
    "Alert": _with_semantic_styles({"closable": bool_or_mapping_prop}),
    "App": _with_semantic_styles({"message": message_global_config_prop, "notification": mapping_prop}),
    "Avatar": _with_semantic_styles({"size": avatar_size_prop}),
    "AvatarGroup": _with_semantic_styles({"max": mapping_prop, "size": avatar_size_prop}),
    "BorderBeam": _with_semantic_styles({"color": string_or_mapping_sequence_prop}),
    "Button": _with_semantic_styles({}),
    "Card": _with_semantic_styles({"actions": component_sequence_prop}),
    "Icon": _with_style({"icon": icon_name_prop}),
    "FloatButton": _with_semantic_styles({"tooltip": react_node_or_mapping_prop}),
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
    "Breadcrumb": _with_semantic_styles({"itemRender": function_props, "items": generated_item_sequence_prop}),
    "Collapse": _with_semantic_styles(
        {
            "activeKey": string_or_key_sequence_prop,
            "expandIcon": react_node_or_function_props,
            "items": item_sequence_prop,
        }
    ),
    "Timeline": _with_semantic_styles({"items": item_sequence_prop}),
    "Tour": _with_semantic_styles({"steps": item_sequence_prop}),
    "Listy": _with_semantic_styles(
        {
            "items": _static_type("typing.Sequence[ListyItemType]"),
            "itemRender": _static_type("typing.Union[str, FunctionPropsType]"),
            "group": _static_type("ListyGroupType"),
            "scrollTo": _static_type("ListyScrollToType"),
        }
    ),
    "Dropdown": _with_semantic_styles({"arrow": bool_or_mapping_prop, "menu": mapping_prop}),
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
    "RadioButton": _with_style({"value": json_value_prop}),
    "RadioGroup": _with_style({"options": option_sequence_prop, "value": json_value_prop}),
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
            "selectAllLabels": _static_type(
                "typing.Sequence[typing.Union[ComponentType, str, NumberType, FunctionPropsType]]"
            ),
        }
    ),
    "TreeSelect": _with_semantic_styles(
        {
            "treeData": item_sequence_prop,
            "defaultValue": json_value_prop,
            "fieldNames": mapping_prop,
            "filterTreeNode": function_props_or_bool,
            "getPopupContainer": function_props,
            "loadData": function_props_or_bool,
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
    "Descriptions": _with_semantic_styles(
        {
            "column": number_or_breakpoint_mapping_prop,
            "items": item_sequence_prop,
        }
    ),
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
            "closable": bool_or_mapping_prop,
            "mask": bool_or_mapping_prop,
            "focusable": bool_or_mapping_prop,
            "getContainer": function_props_or_bool,
            "rootStyle": mapping_prop,
        }
    ),
    "Modal": _with_semantic_styles(
        {
            "footer": react_node_or_function_props,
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
    "G2": _with_style(
        {
            "options": mapping_prop,
            "config": mapping_prop,
            "export": _static_type("typing.Union[bool, G2ImageExportConfig]"),
        }
    ),
    "Lottie": _with_style({"src": lottie_src_prop}),
    "Infographic": _with_style(
        {
            "options": _static_type("typing.Union[str, typing.Dict[str, typing.Any]]"),
            "config": _static_type("typing.Union[InfographicConfigType, typing.Mapping[str, typing.Any]]"),
            "export": _static_type("typing.Union[bool, InfographicImageExportConfig]"),
        }
    ),
    "S2": _with_style(
        {
            "dataCfg": _static_type("typing.Union[S2DataConfigType, typing.Mapping[str, typing.Any]]"),
            "options": mapping_prop,
            "themeCfg": mapping_prop,
            "clickData": _static_type("S2CellInteractionType"),
            "doubleClickData": _static_type("S2CellInteractionType"),
            "hoverData": _static_type("S2CellInteractionType"),
            "selectedData": _static_type("S2SelectionDataType"),
            "sortData": _static_type("S2OperationDataType"),
            "filterData": _static_type("S2OperationDataType"),
        }
    ),
    "S2Export": _with_style({"dropdown": mapping_prop}),
    "SocketIO": _with_style(
        {
            "auth": mapping_prop,
            "options": _static_type("SocketIOOptionsType"),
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
            "handleStyle": mapping_prop,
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

for _component_name, _semantic_definitions in _SEMANTIC_DOM.items():
    _component_props = custom_props.setdefault(_component_name, _with_style({}))
    _component_props["classNames"] = semantic_class_names_prop
    _component_props["styles"] = semantic_styles_prop

    _component_imports = custom_imports.setdefault(_component_name, [])
    for _type_imports in (
        _STYLE_TYPE_IMPORTS,
        _FUNCTION_PROPS_TYPE_IMPORTS,
        _semantic_type_imports(_semantic_definitions),
    ):
        if _type_imports not in _component_imports:
            _component_imports.append(_type_imports)

for _component_name, _component_props in custom_props.items():
    if style_prop in _component_props.values():
        _component_imports = custom_imports.setdefault(_component_name, [])
        if _STYLE_TYPE_IMPORTS not in _component_imports:
            _component_imports.append(_STYLE_TYPE_IMPORTS)
    if any(
        generator in {function_props, function_props_or_bool, react_node_or_function_props}
        for generator in _component_props.values()
    ):
        _component_imports = custom_imports.setdefault(_component_name, [])
        if _FUNCTION_PROPS_TYPE_IMPORTS not in _component_imports:
            _component_imports.append(_FUNCTION_PROPS_TYPE_IMPORTS)
