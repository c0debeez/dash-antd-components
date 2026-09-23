"""Process-local caches for static documentation layout trees."""

from __future__ import annotations

import json
from functools import lru_cache

import orjson
from dash import html
from plotly.utils import PlotlyJSONEncoder

from ...utils.renderer import demo_card
from ..registry import get_demo
from .overview import overview


def relative_path(prefix: str, path: str) -> str:
    return f"{prefix.rstrip('/')}{path}"


def serialize(component) -> bytes:
    return json.dumps(component, cls=PlotlyJSONEncoder, separators=(",", ":")).encode()


@lru_cache(maxsize=None)
def overview_json(locale: str, prefix: str) -> bytes:
    return serialize(overview(locale, lambda path: relative_path(prefix, path)))


@lru_cache(maxsize=None)
def standalone_demo_json(demo_id: str, locale: str, prefix: str) -> bytes:
    demo = get_demo(demo_id)
    if demo is None:
        raise KeyError(demo_id)
    return serialize(
        html.Div(
            demo_card(demo, lambda path: relative_path(prefix, path), locale, standalone=True),
            className="mx-auto w-full max-w-5xl p-6",
        )
    )


def render_overview(get_relative_path, locale: str):
    return orjson.loads(overview_json(locale, get_relative_path("/")))


def render_standalone_demo(demo_id: str, get_relative_path, locale: str):
    return orjson.loads(standalone_demo_json(demo_id, locale, get_relative_path("/")))


def clear_app_layout_caches() -> None:
    overview_json.cache_clear()
    standalone_demo_json.cache_clear()
