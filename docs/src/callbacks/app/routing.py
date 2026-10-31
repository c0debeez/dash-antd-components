"""URL resolution and locale-dependent page rendering."""

from __future__ import annotations

from typing import Any, Literal, NotRequired, TypedDict

from dash import ClientsideFunction, Input, Output, State, no_update

from ...extensions.init_logging import log_page_navigation
from ...layouts.app.cache import render_overview, render_standalone_demo
from ...layouts.app.pages import not_found
from ...layouts.openapi import openapi_page
from ...layouts.registry import get_demo
from ...utils.catalog import PAGES_BY_KEY
from ...utils.document_urls import split_document_path
from ...utils.i18n import normalize_locale
from ...utils.renderer import render_document


class Route(TypedDict):
    kind: Literal["overview", "component", "example", "openapi", "not-found"]
    key: str | None
    initial_path: NotRequired[str]
    pathname: NotRequired[str]
    locale: NotRequired[str]


def resolve_route(pathname: str | None, hash_value: str | None, *, api_docs_enabled: bool = False) -> tuple[Route, str | None]:
    path = (pathname or "/").rstrip("/") or "/"
    _, path = split_document_path(path)
    path = path.rstrip("/") or "/"
    if path == "/":
        return {"kind": "overview", "key": None}, None
    if path == "/docs" and api_docs_enabled:
        return {"kind": "openapi", "key": "openapi"}, None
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
    return {"kind": "not-found", "key": None, "pathname": path}, None


def route_identity(route: Route) -> str | None:
    if route["kind"] == "overview":
        return "overview"
    if route["kind"] == "not-found":
        return f"not-found:{route.get('pathname', '')}"
    return route.get("key")


def permitted_route(route: Route | None, api_docs_enabled: bool, docs_path: str) -> Route:
    route = route or {"kind": "overview", "key": None}
    if route["kind"] == "openapi" and not api_docs_enabled:
        return {"kind": "not-found", "key": None, "pathname": docs_path}
    return route


def register_callbacks(app, *, api_docs_enabled: bool = False) -> None:
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="syncSEO"),
        Output("content", "data-seo-route"),
        Input("route", "data"),
        Input("locale", "data"),
        State("navigation-index", "data"),
    )
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="parseRoute"),
        Output("route", "data"),
        Output("location", "pathname"),
        Input("location", "pathname"),
        Input("location", "hash"),
        State("navigation-index", "data"),
        State("route", "data"),
        State("preferences", "data"),
    )

    @app.callback(
        Output("content", "children"),
        Output("content", "data-route-ready"),
        Output("content", "data-rendered-locale"),
        Input("route", "data"),
        Input("locale", "data"),
        State("content", "data-route-ready"),
        State("content", "data-rendered-locale"),
        running=[
            (Output("loading-bar", "spinning"), True, False),
            (Output("document-placeholder", "hidden"), False, True),
            (Output("content", "hidden"), True, False),
        ],
    )
    def render_route(
        route: Route | None,
        locale_value: Any,
        ready: str | None,
        rendered_locale: str | None,
    ):
        route = permitted_route(route, api_docs_enabled, app.get_relative_path("/docs"))
        locale = normalize_locale(route.get("locale", locale_value))
        key = route.get("key")
        route_id = route_identity(route)
        if ready != "false" and ready == route_id and rendered_locale == locale:
            return no_update, no_update, no_update

        def complete(content, rendered_key, status=200):
            if ready != route_id:
                log_page_navigation(status)
            return content, rendered_key, locale

        if route["kind"] == "openapi":
            return complete(openapi_page(app.get_relative_path, locale), "openapi")
        if route["kind"] == "overview":
            content = no_update if ready == "false" and locale == "zh-cn" else render_overview(app.get_relative_path, locale)
            return complete(content, "overview")
        if route["kind"] == "example" and isinstance(key, str):
            demo = get_demo(key)
            if demo is not None:
                return complete(render_standalone_demo(key, app.get_relative_path, locale), key)
        if route["kind"] == "component" and isinstance(key, str) and key in PAGES_BY_KEY:
            return complete(render_document(key, app.get_relative_path, locale), key)
        return complete(not_found(locale, app.get_relative_path), route_id, 404)

    app.clientside_callback(
        """function(route) {
            const standalone = Boolean(route && route.kind === 'example');
            document.documentElement.classList.toggle('usage-standalone', standalone);
            return [standalone || Boolean(route && route.kind === 'openapi'), standalone];
        }""",
        Output("sider", "hidden"),
        Output("header", "hidden"),
        Input("route", "data"),
    )
