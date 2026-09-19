"""URL resolution and locale-dependent page rendering."""

from __future__ import annotations

from typing import Any, Literal, TypedDict

from dash import Input, Output, ctx, no_update

from ...layouts.app.cache import render_overview, render_standalone_demo
from ...layouts.app.pages import _not_found
from ...layouts.registry import get_demo
from ...utils.catalog import PAGES_BY_KEY
from ...utils.i18n import normalize_locale
from ...utils.renderer import render_document


class Route(TypedDict):
    kind: Literal["overview", "component", "example", "not-found"]
    key: str | None


def resolve_route(pathname: str | None, hash_value: str | None) -> tuple[Route, str | None]:
    path = (pathname or "/").rstrip("/") or "/"
    if path == "/":
        return {"kind": "overview", "key": None}, None
    if "/examples/" in path:
        demo_id = path.rsplit("/", 1)[-1]
        if get_demo(demo_id) is not None:
            return {"kind": "example", "key": demo_id}, None
    if "/components/" in path:
        key = path.rsplit("/", 1)[-1]
        if key in PAGES_BY_KEY:
            return {"kind": "component", "key": key}, None
    if path.endswith("/components") and hash_value:
        legacy_key = hash_value.lstrip("#")
        demo = get_demo(legacy_key)
        page_key = demo.page if demo is not None else legacy_key
        if page_key in PAGES_BY_KEY:
            return {"kind": "component", "key": page_key}, f"/components/{page_key}"
    return {"kind": "not-found", "key": None}, None


def register_callbacks(app) -> None:
    @app.callback(
        Output("usage-route", "data"),
        Output("usage-location", "pathname"),
        Input("usage-location", "pathname"),
        Input("usage-location", "hash"),
    )
    def parse_route(pathname, hash_value):
        path = (pathname or "/").rstrip("/") or "/"
        if set(ctx.triggered_prop_ids) == {"usage-location.hash"} and "/components/" in path:
            return no_update, no_update
        route, canonical_path = resolve_route(pathname, hash_value)
        if canonical_path is None:
            return route, no_update
        return route, app.get_relative_path(canonical_path)

    @app.callback(
        Output("usage-content", "children"),
        Output("usage-content", "data-route-ready"),
        Input("usage-route", "data"),
        Input("usage-locale", "data"),
        running=[(Output("usage-top-progress", "spinning"), True, False)],
    )
    def render_route(route: Route | None, locale_value: Any):
        locale = normalize_locale(locale_value)
        route = route or {"kind": "overview", "key": None}
        key = route.get("key")
        if route["kind"] == "overview":
            return render_overview(app.get_relative_path, locale), "overview"
        if route["kind"] == "example" and isinstance(key, str):
            demo = get_demo(key)
            if demo is not None:
                return render_standalone_demo(key, app.get_relative_path, locale), key
        if route["kind"] == "component" and isinstance(key, str) and key in PAGES_BY_KEY:
            return render_document(key, app.get_relative_path, locale), key
        return _not_found(locale, app.get_relative_path), "not-found"

    app.clientside_callback(
        """function(route) {
            const standalone = Boolean(route && route.kind === 'example');
            document.documentElement.classList.toggle('usage-standalone', standalone);
            return [standalone, standalone];
        }""",
        Output("usage-sider", "hidden"),
        Output("usage-header", "hidden"),
        Input("usage-route", "data"),
    )
