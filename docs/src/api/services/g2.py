"""Server-side OpenAI integration for the G2 documentation example."""

from __future__ import annotations

import json
import re
from copy import deepcopy
from typing import Any, cast

from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionMessageParam

from dash_antd_components.prompts import g2
from dash_antd_components.prompts.g2_validation import validate_g2_options

from ...config import Settings
from .g2_retrieval import format_g2_retrieval_context, search_g2_examples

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


def normalize_g2_options(value: Any, theme_context: str | None = None) -> Any:
    """Repair common invalid G2 properties in generated JSON."""
    if isinstance(value, list):
        return [normalize_g2_options(item, theme_context) for item in value]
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
        normalized[key] = normalize_g2_options(item, child_context)

    return normalize_treemap_options(normalize_sequential_encoding(normalized))


async def generate_g2_options(user_prompt: str, client: AsyncOpenAI, settings: Settings) -> dict[str, Any]:
    """Generate G2 options with Chat Completions."""
    if not settings.openai_model:
        raise RuntimeError("OPENAI_MODEL is not configured")
    examples = search_g2_examples(user_prompt, settings.g2_retrieval_top_k)
    messages: list[ChatCompletionMessageParam] = [{"role": "system", "content": g2.system_prompt}]
    context = format_g2_retrieval_context(examples)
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
            options = json.loads(content)
            errors = validate_g2_options(options)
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


__all__ = ["generate_g2_options", "is_d3_format", "normalize_g2_options", "normalize_treemap_options"]
