"""Optional, dependency-free checks for the JSON-only G2 generation contract.

These checks are not a complete G2 schema or a substitute for rendering tests.
They never change data and do not infer business meaning from field names.
"""

from __future__ import annotations

import json
import re
from typing import Any

MARKS = frozenset(
    "interval line area point rect cell text image path polygon shape link connector vector "
    "lineX lineY rangeX rangeY range box boxplot density heatmap beeswarm treemap pack partition tree "
    "sankey chord wordCloud gauge liquid sunburst view facetRect facetCircle spaceFlex spaceLayer".split()
)
COORDINATES = {"cartesian", "polar", "theta", "parallel", "radial", "radar", "helix"}
RUNTIME_KEYS = {"container", "canvas", "renderer", "plugins", "lib", "createCanvas", "export", "responsive"}
FORMAT_PATTERN = re.compile(r"^(?:(?:.[<>=^])|[<>=^])?[+\-( ]?[$#]?0?\d*,?(?:\.\d+)?~?[bcdeEfFgGnoprsxX%]?$")


def check_formatters(value: Any, path: str, errors: list[str]) -> None:
    """Inspect presentation configuration only, never source data."""
    if isinstance(value, list):
        for index, item in enumerate(value):
            check_formatters(item, f"{path}[{index}]", errors)
    elif isinstance(value, dict):
        for key, item in value.items():
            location = f"{path}.{key}"
            if key == "function":
                errors.append(f"{location}: Function Props are not allowed in generated options")
            elif key.lower().endswith("formatter"):
                if not isinstance(item, str) or not item or not FORMAT_PATTERN.fullmatch(item):
                    errors.append(f"{location}: expected a D3 number format, without code or units")
            else:
                check_formatters(item, location, errors)


def check_bindings(node: dict, data: Any, path: str, errors: list[str]) -> None:
    # Only verify direct tabular bindings; transforms and hierarchy layouts can create fields.
    if node.get("transform") or not isinstance(data, list) or not data or not all(isinstance(r, dict) for r in data):
        return
    encode = node.get("encode", {})
    if not isinstance(encode, dict):
        return
    fields = set().union(*(row.keys() for row in data))
    for channel, binding in encode.items():
        field = binding.get("value") if isinstance(binding, dict) and binding.get("type") == "field" else None
        if channel in {"x", "y", "x1", "y1"} and isinstance(binding, str):
            field = binding
        if isinstance(field, str) and "." not in field and field not in fields:
            errors.append(f"{path}.encode.{channel}: missing field {field!r}")


def check_structure(node: dict, path: str, errors: list[str]) -> None:
    if not isinstance(node.get("type"), str) or node["type"] not in MARKS:
        errors.append(f"{path}.type: unsupported or missing mark")
    for key in sorted(RUNTIME_KEYS & node.keys()):
        errors.append(f"{path}.{key}: not part of generated options")
    for key in ("axes", "xAxis", "yAxis", "label"):
        if key in node:
            errors.append(f"{path}.{key}: use axis or labels from G2 v5")
    for key, expected in (
        ("encode", dict),
        ("scale", dict),
        ("coordinate", dict),
        ("transform", list),
        ("labels", list),
    ):
        if key in node and not isinstance(node[key], expected):
            errors.append(f"{path}.{key}: expected {expected.__name__}")
    encode = node.get("encode")
    if isinstance(encode, dict) and "sequential" in encode:
        errors.append(f"{path}.encode.sequential: use encode.color and scale.color.type")
    if "padding" in node and not (node["padding"] == "auto" or type(node["padding"]) in (int, float)):
        errors.append(f"{path}.padding: expected a number or auto")


def check_coordinate(coordinate: Any, path: str, errors: list[str]) -> None:
    if isinstance(coordinate, dict):
        kind = coordinate.get("type", "cartesian")
        if not isinstance(kind, str) or kind not in COORDINATES:
            errors.append(f"{path}.coordinate.type: unsupported coordinate")
        transforms = coordinate.get("transform", [])
        if not isinstance(transforms, list) or any(
            not isinstance(t, dict) or t.get("type") not in ("transpose", "fisheye") for t in transforms
        ):
            errors.append(f"{path}.coordinate.transform: expected transpose or fisheye transforms")


def check_stack_scale(node: dict, path: str, errors: list[str]) -> None:
    transforms = node.get("transform", [])
    if isinstance(transforms, list):
        for index, transform in enumerate(transforms):
            if isinstance(transform, dict) and transform.get("type") == "stackY" and "normalize" in transform:
                errors.append(f"{path}.transform[{index}].normalize: use a separate normalizeY transform after stackY")
    scale = node.get("scale", {})
    if isinstance(scale, dict):
        for channel, config in scale.items():
            if isinstance(config, dict) and "formatter" in config:
                errors.append(f"{path}.scale.{channel}.formatter: use axis.{channel}.labelFormatter")
    legend = node.get("legend", {})
    if isinstance(legend, dict) and isinstance(legend.get("color"), dict) and "items" in legend["color"]:
        errors.append(f"{path}.legend.color.items: derive legend entries from color encoding and scale.color")


def check_raw_percentage(item: dict, data: Any, path: str, errors: list[str]) -> None:
    field, formatter = item.get("field"), item.get("valueFormatter")
    if not isinstance(field, str) or not isinstance(formatter, str) or not formatter.endswith("%"):
        return
    if isinstance(data, list) and any(
        isinstance(row, dict) and type(row.get(field)) in (int, float) and abs(row[field]) > 1 for row in data
    ):
        errors.append(f"{path}.field: raw data is not normalized; use y0 or a preformatted display field")


def check_tooltip_binding(
    item: dict,
    location: str,
    errors: list[str],
    fields: set[str] | None,
    channels: set[str],
    kinds: set[str],
    has_children: bool,
    data: Any,
) -> None:
    channel, field = item.get("channel"), item.get("field")
    if channel is None and field is None and "value" not in item:
        errors.append(f"{location}: provide field, channel, or value")
    if channel is not None and field is not None:
        errors.append(f"{location}: use either field or channel, not both")
    if "formatter" in item:
        errors.append(f"{location}.formatter: use valueFormatter")
    if channel is not None and (not isinstance(channel, str) or (channel not in channels and not has_children)):
        errors.append(f"{location}.channel: use an encoded channel or field for a raw data column")
    if isinstance(field, str) and fields is not None and field not in fields:
        errors.append(f"{location}.field: missing raw field {field!r}")
    if channel == "y" and {"stackY", "normalizeY"} <= kinds:
        errors.append(f"{location}.channel: y is a stacked boundary; use y0 for an individual normalized share")
    if "normalizeY" in kinds:
        check_raw_percentage(item, data, location, errors)


def check_tooltip(node: dict, data: Any, path: str, errors: list[str], encode: dict, transforms: list) -> None:
    tooltip = node.get("tooltip")
    if not isinstance(tooltip, dict):
        return
    items = tooltip.get("items", [])
    if not isinstance(items, list):
        errors.append(f"{path}.tooltip.items: expected an array")
        return
    kinds = {t["type"] for t in transforms if isinstance(t, dict) and isinstance(t.get("type"), str)}
    channels = set(encode)
    if "stackY" in kinds:
        channels.update(("y0", "y1"))
    fields = (
        set().union(*(row.keys() for row in data))
        if isinstance(data, list) and data and all(isinstance(row, dict) for row in data)
        else None
    )
    for index, item in enumerate(items):
        location = f"{path}.tooltip.items[{index}]"
        if isinstance(item, str):
            if fields is not None and item not in fields and item not in channels:
                errors.append(f"{location}: missing field {item!r}")
        elif isinstance(item, dict):
            check_tooltip_binding(item, location, errors, fields, channels, kinds, bool(node.get("children")), data)
        else:
            errors.append(f"{location}: expected a field name or an item object")


def check_node(
    node: Any,
    path: str,
    inherited_data: Any,
    errors: list[str],
    inherited_encode: dict[str, Any] | None = None,
    inherited_transforms: list[Any] | None = None,
) -> None:
    if not isinstance(node, dict):
        errors.append(f"{path}: expected an options object")
        return
    check_structure(node, path, errors)
    check_coordinate(node.get("coordinate", {}), path, errors)
    check_stack_scale(node, path, errors)
    for key in ("axis", "legend", "labels", "tooltip", "style", "encode", "interaction", "transform"):
        check_formatters(node.get(key), f"{path}.{key}", errors)
    data = node.get("data", inherited_data)
    node_encode = node.get("encode")
    encode = {**(inherited_encode or {}), **(node_encode if isinstance(node_encode, dict) else {})}
    transforms = node.get("transform", inherited_transforms or [])
    resolved_transforms = transforms if isinstance(transforms, list) else []
    check_tooltip(node, data, path, errors, encode, resolved_transforms)
    if not transforms and node.get("type") not in (
        "treemap",
        "pack",
        "partition",
        "tree",
        "sunburst",
        "sankey",
        "chord",
    ):
        check_bindings(node, data, path, errors)
    children = node.get("children", [])
    if not isinstance(children, list):
        errors.append(f"{path}.children: expected an array")
        return
    for index, child in enumerate(children):
        check_node(child, f"{path}.children[{index}]", data, errors, encode, resolved_transforms)


def validate_options(options: Any) -> list[str]:
    """Return actionable structural errors without modifying the options."""
    try:
        json.dumps(options, allow_nan=False)
    except (TypeError, ValueError, OverflowError, RecursionError):
        return ["options: expected JSON-serializable values and finite numbers"]
    errors: list[str] = []
    check_node(options, "options", None, errors)
    return errors


__all__ = ["validate_options"]
