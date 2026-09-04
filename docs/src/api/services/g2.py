"""Server-side OpenAI integration for the G2 documentation example."""

from __future__ import annotations

import json
import re
from typing import Any, cast

from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionMessageParam

from dash_antd_components.prompts import g2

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


def normalize_g2_options(value: Any, theme_context: str | None = None) -> Any:
    """Repair common invalid G2 properties in generated JSON."""
    if isinstance(value, list):
        return [normalize_g2_options(item, theme_context) for item in value]
    if not isinstance(value, dict):
        return value

    normalized = {}
    for key, item in value.items():
        if key.lower().endswith("formatter") and (not isinstance(item, str) or not is_d3_format(item)):
            continue
        if theme_context and key in THEME_TEXT_KEYS[theme_context]:
            continue
        child_context = key if key in THEME_TEXT_KEYS else theme_context
        normalized[key] = normalize_g2_options(item, child_context)

    return normalize_sequential_encoding(normalized)


async def generate_g2_options(user_prompt: str, client: AsyncOpenAI, settings: Settings) -> dict[str, Any]:
    """Generate G2 options with Chat Completions."""
    if not settings.openai_model:
        raise RuntimeError("OPENAI_MODEL is not configured")
    examples = search_g2_examples(user_prompt, settings.g2_retrieval_top_k)
    messages: list[ChatCompletionMessageParam] = [{"role": "system", "content": g2.system_prompt}]
    if examples:
        messages.append({"role": "system", "content": format_g2_retrieval_context(examples)})
    messages.append({"role": "user", "content": user_prompt})
    completion = await client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        response_format={"type": "json_object"},
        extra_body={"thinking": {"type": "disabled"}},
    )
    content = cast(str, completion.choices[0].message.content)
    return cast(dict[str, Any], normalize_g2_options(json.loads(content)))


__all__ = ["generate_g2_options", "is_d3_format", "normalize_g2_options"]
