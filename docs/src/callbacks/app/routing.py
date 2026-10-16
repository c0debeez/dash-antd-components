"""URL resolution and locale-dependent page rendering."""

from __future__ import annotations

from typing import Any, Literal, TypedDict

from dash import ClientsideFunction, Input, Output, State, no_update

import dash_antd_components as dac

from ...layouts.app.cache import render_overview, render_standalone_demo
from ...layouts.app.pages import not_found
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
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="parseRoute"),
        Output("route", "data"),
        Output("location", "pathname"),
        Input("location", "pathname"),
        Input("location", "hash"),
        State("navigation-index", "data"),
        State("route", "data"),
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="loadPdfOfficialExamples"),
        Output("pdf-official-script-status", "data"),
        Input("route", "data"),
        State("navigation-index", "data"),
    )

    @app.callback(
        Output("content", "children"),
        Output("content", "data-route-ready"),
        Output("content", "data-rendered-locale"),
        Input("route", "data"),
        Input("locale", "data"),
        Input("pdf-official-script-status", "data"),
        State("content", "data-route-ready"),
        State("content", "data-rendered-locale"),
        running=[
            (Output("top-progress", "spinning"), True, False),
            (Output("document-placeholder", "hidden"), False, True),
            (Output("content", "hidden"), True, False),
        ],
    )
    def render_route(
        route: Route | None,
        locale_value: Any,
        pdf_script_status: str | None,
        ready: str | None,
        rendered_locale: str | None,
    ):
        locale = normalize_locale(locale_value)
        route = route or {"kind": "overview", "key": None}
        key = route.get("key")
        route_id = "overview" if route["kind"] == "overview" else key
        needs_pdf_script = (route["kind"] == "component" and key == "pdf-examples") or (
            route["kind"] == "example" and key == "pdf-generation"
        )
        if needs_pdf_script and pdf_script_status != "ready":
            if pdf_script_status == "error":
                message = (
                    "Failed to load PDF examples. Refresh the page to retry."
                    if locale == "en-us"
                    else "PDF 示例脚本加载失败，请刷新页面重试。"
                )
                return dac.Alert(title=message, type="error", showIcon=True), "pdf-error", locale
            return dac.Skeleton(active=True, paragraph={"rows": 6}), "pdf-loading", locale
        if ready != "false" and ready == route_id and rendered_locale == locale:
            return no_update, no_update, no_update
        if route["kind"] == "overview":
            if ready == "false" and locale == "zh-cn":
                return no_update, "overview", locale
            return render_overview(app.get_relative_path, locale), "overview", locale
        if route["kind"] == "example" and isinstance(key, str):
            demo = get_demo(key)
            if demo is not None:
                return render_standalone_demo(key, app.get_relative_path, locale), key, locale
        if route["kind"] == "component" and isinstance(key, str) and key in PAGES_BY_KEY:
            return render_document(key, app.get_relative_path, locale), key, locale
        return not_found(locale, app.get_relative_path), "not-found", locale

    app.clientside_callback(
        """function(route) {
            const standalone = Boolean(route && route.kind === 'example');
            document.documentElement.classList.toggle('usage-standalone', standalone);
            return [standalone, standalone];
        }""",
        Output("sider", "hidden"),
        Output("header", "hidden"),
        Input("route", "data"),
    )
