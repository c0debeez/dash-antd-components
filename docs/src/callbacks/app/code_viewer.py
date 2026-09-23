"""Demo source-code modal callback."""

from __future__ import annotations

from typing import Any, cast

from dash import ALL, Input, Output, State, ctx, no_update

from ...layouts.registry import get_demo
from ...utils.i18n import normalize_locale, text


def register_callbacks(app) -> None:
    @app.callback(
        Output("demo-code-modal", "open"),
        Output("demo-code-modal", "title"),
        Output("demo-code-prism", "code"),
        Output("demo-js-prism", "code"),
        Output("demo-js-section", "hidden"),
        Output({"type": "demo-more", "index": ALL}, "selectedKeys"),
        inputs={
            "_selected_keys": Input({"type": "demo-more", "index": ALL}, "selectedKeys"),
            "_cancel": Input("demo-code-modal", "n_cancel"),
            "locale_value": State("locale", "data"),
            "pdf_selection": State({"type": "pdf-generation-selection", "index": ALL}, "data"),
        },
        prevent_initial_call=True,
    )
    def show_code(_selected_keys, _cancel, locale_value, pdf_selection):
        locale = normalize_locale(locale_value)
        triggered = ctx.triggered_id
        unchanged_dropdowns = [no_update for _ in _selected_keys]
        if triggered == "demo-code-modal":
            return False, no_update, no_update, no_update, no_update, [[] for _ in _selected_keys]
        if not isinstance(triggered, dict):
            return no_update, no_update, no_update, no_update, no_update, unchanged_dropdowns
        demo_id = triggered.get("index")
        if not isinstance(demo_id, str):
            return no_update, no_update, no_update, no_update, no_update, unchanged_dropdowns
        triggered_props = cast(list[dict[str, Any]], ctx.triggered)
        selected = triggered_props[0].get("value") or []
        demo = get_demo(demo_id)
        if "code" not in selected or demo is None:
            return no_update, no_update, no_update, no_update, no_update, unchanged_dropdowns
        python_source = demo.python_source_for(locale)
        if demo_id == "pdf-generation":
            from ...layouts.extensions.pdf.source import gallery_source

            python_source = gallery_source(locale, next(iter(pdf_selection), "playground-svg"))
        javascript = demo.javascript_source_for(locale)
        return (
            True,
            f"{demo.title_for(locale)} · {text('code_title', locale)}",
            python_source,
            javascript,
            not bool(javascript),
            [[] for _ in _selected_keys],
        )
