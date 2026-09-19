"""Server-side OpenAI integration for the G2 documentation example."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import AsyncIterator
from copy import deepcopy
from typing import Any, cast

from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionMessageParam

from dash_antd_components.prompts import chart
from dash_antd_components.validators.chart import validate_options

from ...config import Settings
from .chart_retrieval import format_chart_retrieval_context, search_chart_examples
from .llm import LLM_ERROR_EVENT, openai_error_message
from .sse import sse_event

LOGGER = logging.getLogger(__name__)
D3_FORMAT_PATTERN = re.compile(r"^(?:(?:.[<>=^])|[<>=^])?[+\-( ]?[$#]?0?\d*,?(?:\.\d+)?~?[a-zA-Z%]?$")
THEME_TEXT_KEYS = {
    "axis": {"labelFill", "labelStroke", "titleFill", "titleStroke"},
    "labels": {"color", "connectorStroke", "fill", "stroke"},
    "legend": {
        "handleLabelFill",
        "itemLabelFill",
        "itemValueFill",
        "labelFill",
        "navButtonFill",
        "navPageNumFill",
        "titleFill",
    },
    "title": {"fill", "stroke", "subtitleFill", "titleFill"},
}


def is_d3_format(value: str) -> bool:
    """Return whether a string is a JSON-safe D3 number format."""
    return bool(value) and bool(D3_FORMAT_PATTERN.fullmatch(value))


def normalize_sequential_encoding(options: dict[str, Any]) -> dict[str, Any]:
    """Move a generated sequential field to G2's color scale syntax."""
    encode = options.get("encode")
    if not isinstance(encode, dict) or "sequential" not in encode:
        return options

    sequential_field = encode.pop("sequential")
    if "color" not in encode and isinstance(sequential_field, str) and sequential_field:
        encode["color"] = sequential_field

    if "color" not in encode:
        return options

    scale = options.get("scale")
    if not isinstance(scale, dict):
        scale = {}

    color_scale = scale.get("color")
    if color_scale is None:
        scale["color"] = {"type": "sequential"}
    elif isinstance(color_scale, dict):
        color_scale.setdefault("type", "sequential")
    options["scale"] = scale
    return options


def normalize_treemap_labels(options: dict[str, Any]) -> None:
    """Remove generated labels that override Treemap's hierarchy-aware defaults."""
    style = options.get("style")
    if isinstance(style, dict):
        style.pop("labelFormatter", None)
        if style.get("labelText") in {"name", "label"}:
            style.pop("labelText")
        if not style:
            options.pop("style")

    labels = options.get("labels")
    if isinstance(labels, list):
        filtered_labels = [label for label in labels if not isinstance(label, dict) or label.get("text") not in {"name", "label"}]
        if filtered_labels:
            options["labels"] = filtered_labels
        else:
            options.pop("labels")


def normalize_treemap_color(options: dict[str, Any]) -> None:
    """Restore Treemap's default branch coloring for object hierarchies."""
    data = options.get("data")
    encode = options.get("encode")
    hierarchical_data = isinstance(data, dict) and isinstance(data.get("value"), dict)
    if hierarchical_data and isinstance(encode, dict) and encode.get("color") in {"name", "label"}:
        encode.pop("color")
        scale = options.get("scale")
        if isinstance(scale, dict):
            scale.pop("color", None)
            if not scale:
                options.pop("scale")
        legend = options.get("legend")
        if isinstance(legend, dict):
            legend.pop("color", None)
            if not legend:
                options.pop("legend")


def normalize_treemap_tooltip(options: dict[str, Any]) -> None:
    """Use Treemap's path title and G2's supported tooltip formatter key."""
    tooltip = options.get("tooltip")
    if isinstance(tooltip, dict):
        if tooltip.get("title") in {"name", "label"}:
            tooltip.pop("title")
        items = tooltip.get("items")
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict) and "formatter" in item and "valueFormatter" not in item:
                    item["valueFormatter"] = item.pop("formatter")


def normalize_treemap_options(options: dict[str, Any]) -> dict[str, Any]:
    """Keep JSON-only treemaps on G2's built-in hierarchy labels and colors."""
    if options.get("type") != "treemap":
        return options
    normalize_treemap_labels(options)
    normalize_treemap_color(options)
    normalize_treemap_tooltip(options)
    return options


def is_radar_options(options: dict[str, Any]) -> bool:
    """Identify radar layouts from G2 structure without inspecting business data."""
    coordinate = options.get("coordinate")
    if not isinstance(coordinate, dict) or coordinate.get("type") not in {"polar", "radar"}:
        return False

    mark_types = {options.get("type")}
    children = options.get("children")
    if isinstance(children, list):
        mark_types.update(child.get("type") for child in children if isinstance(child, dict))
    return bool(mark_types & {"area", "line"}) and "interval" not in mark_types


def normalize_radar_axis(options: dict[str, Any]) -> None:
    """Hide redundant titles and keep radial ticks above radar marks."""
    axis = options.get("axis")
    if axis is False:
        return
    if not isinstance(axis, dict):
        axis = {}
        options["axis"] = axis

    for channel, defaults in (
        ("x", {"title": False, "tick": False, "grid": True}),
        ("y", {"title": False, "zIndex": 1}),
    ):
        channel_axis = axis.get(channel)
        if channel_axis is False:
            continue
        if not isinstance(channel_axis, dict):
            channel_axis = {}
            axis[channel] = channel_axis
        channel_axis["title"] = False
        for key, value in defaults.items():
            channel_axis.setdefault(key, value)

    y_axis = axis.get("y")
    if isinstance(y_axis, dict):
        z_index = y_axis.get("zIndex")
        y_axis["zIndex"] = max(z_index, 1) if isinstance(z_index, (int, float)) else 1


def normalize_radar_options(options: dict[str, Any]) -> dict[str, Any]:
    """Apply theme-neutral layout safeguards to structurally identified radar charts."""
    if not is_radar_options(options):
        return options

    coordinate = options["coordinate"]
    outer_radius = coordinate.get("outerRadius")
    if type(outer_radius) not in (int, float) or not 0 < outer_radius <= 0.8:
        coordinate["outerRadius"] = 0.8

    scale = options.get("scale")
    if not isinstance(scale, dict):
        scale = {}
        options["scale"] = scale
    x_scale = scale.get("x")
    if not isinstance(x_scale, dict):
        x_scale = {}
        scale["x"] = x_scale
    x_scale.setdefault("padding", 0.5)
    x_scale.setdefault("align", 0)
    normalize_radar_axis(options)
    return options


def normalize_chart_options(value: Any, theme_context: str | None = None) -> Any:
    """Repair common invalid G2 properties in generated JSON."""
    if isinstance(value, list):
        return [normalize_chart_options(item, theme_context) for item in value]
    if not isinstance(value, dict):
        return value

    normalized = {}
    for key, item in value.items():
        if key == "data":
            normalized[key] = deepcopy(item)
            continue
        if key.lower().endswith("formatter") and (not isinstance(item, str) or not is_d3_format(item)):
            continue
        if theme_context and key in THEME_TEXT_KEYS[theme_context]:
            continue
        child_context = key if key in THEME_TEXT_KEYS else theme_context
        normalized[key] = normalize_chart_options(item, child_context)

    return normalize_radar_options(normalize_treemap_options(normalize_sequential_encoding(normalized)))


async def generate_chart_options(user_prompt: str, client: AsyncOpenAI, settings: Settings) -> dict[str, Any]:
    """Generate G2 options with Chat Completions."""
    if not settings.openai_model:
        raise RuntimeError("OPENAI_MODEL is not configured")
    examples = search_chart_examples(user_prompt, settings.chart_retrieval_top_k)
    messages: list[ChatCompletionMessageParam] = [{"role": "system", "content": chart.system_prompt}]
    context = format_chart_retrieval_context(examples)
    if context:
        messages.append({"role": "system", "content": context})
    messages.append({"role": "user", "content": user_prompt})
    for attempt in range(2):
        completion = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            response_format={"type": "json_object"},
            extra_body={"thinking": {"type": "disabled"}},
        )
        choice = completion.choices[0]
        if getattr(choice.message, "refusal", None):
            raise ValueError("The model declined chart generation")
        content = choice.message.content or ""
        try:
            if getattr(choice, "finish_reason", "stop") != "stop":
                raise ValueError("The response was incomplete; return complete, compact options")
            options = normalize_chart_options(json.loads(content))
            errors = validate_options(options)
            if errors:
                raise ValueError("; ".join(errors[:8]))
            return cast(dict[str, Any], options)
        except ValueError as error:
            if attempt:
                raise ValueError("Generated G2 options failed validation after one repair") from error
            messages.extend(
                [
                    {"role": "assistant", "content": content},
                    {
                        "role": "user",
                        "content": (
                            f"Correct these validation errors: {error}. "
                            "Preserve the original user's data, language and requirements. "
                            "Return one complete JSON options object, not a patch."
                        ),
                    },
                ]
            )
    raise AssertionError("Unreachable")


async def generate_chart_events(
    user_prompt: str,
    client: AsyncOpenAI | None,
    settings: Settings,
) -> AsyncIterator[str]:
    """Generate validated G2 options as a POST EventSource response."""
    try:
        if client is None:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        if not settings.openai_model:
            raise RuntimeError("OPENAI_MODEL is not configured")
        if settings.openai_model.startswith("="):
            raise ValueError("OPENAI_MODEL 配置无效：模型名称不能以 '=' 开头。")
        options = await generate_chart_options(user_prompt, client, settings)
        yield sse_event(0, json.dumps(options, ensure_ascii=False, separators=(",", ":")))
    except Exception as error:
        LOGGER.exception("OpenAI G2 generation failed")
        yield sse_event(0, openai_error_message(error, settings), event=LLM_ERROR_EVENT)


__all__ = [
    "generate_chart_events",
    "generate_chart_options",
    "is_d3_format",
    "normalize_chart_options",
    "normalize_treemap_options",
]
