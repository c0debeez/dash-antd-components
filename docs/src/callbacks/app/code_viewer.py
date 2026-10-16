"""Demo source-code modal callback."""

from __future__ import annotations

from functools import lru_cache
from pprint import pformat

from dash import ALL, Input, Output, State, ctx, no_update

from ...layouts.registry import get_demo
from ...layouts.spec import DemoSpec, focused_javascript_source
from ...utils.example_source import format_python_example
from ...utils.i18n import localize_component, normalize_locale, text


def selected_demo_source(
    demo: DemoSpec,
    locale: str,
    chart_type: str | None = None,
    sheet_mode: str | None = None,
    sheet_metric: str | None = None,
    sheet_theme: str | None = None,
    sheet_color: str | None = None,
    pdf_selection: list[str] | None = None,
) -> str:
    if demo.id == "chart-gallery":
        from ...layouts.extensions.chart.layout import CHART_EXAMPLES
        from ...layouts.spec import DemoSpec

        label, factory = CHART_EXAMPLES.get(chart_type or "radar", CHART_EXAMPLES["radar"])
        example = DemoSpec(
            demo.id, demo.page, label, demo.description, factory, python_preamble="import dash_antd_components as dac"
        )
        return example.python_source_for(locale)
    if demo.id == "sheet-dynamic":
        from ...layouts.extensions.sheet.layout import pivot_data

        values = ("sales",) if sheet_metric == "sales" else ("sales", "profit")
        data_cfg = localize_component(pivot_data(values), locale)
        return (
            "import dash_antd_components as dac\n\n"
            f"data_cfg = {pformat(data_cfg, width=100)}\n\n"
            'sheet = dac.Sheet(dataCfg=data_cfg, style={"height": 400})'
        )
    if demo.id == "sheet-theme":
        from ...callbacks.extensions.sheet import sheet_theme_update
        from ...layouts.extensions.sheet.layout import pivot_data

        name = sheet_theme if sheet_theme in {"default", "colorful", "gray", "dark", "custom"} else "default"
        theme_cfg, theme_color, _ = sheet_theme_update(name, sheet_color)
        data_cfg = localize_component(pivot_data(), locale)
        return (
            "import dash_antd_components as dac\n\n"
            f"data_cfg = {pformat(data_cfg, width=100)}\n\n"
            f"theme_cfg = {pformat(theme_cfg)}\n"
            f"theme_color = {theme_color!r}\n\n"
            "sheet = dac.Sheet(dataCfg=data_cfg, themeCfg=theme_cfg, themeColor=theme_color, "
            'options={"hierarchyType": "grid", "frozen": {"rowHeader": True}}, style={"height": 420})'
        )
    if demo.id == "sheet-population-analysis":
        from ...layouts.extensions.sheet.population import population_config

        mode = sheet_mode if sheet_mode in {"drill", "single", "indicator", "multiple"} else "drill"
        data_cfg, options, sheet_type, _, _ = population_config(mode)
        data_cfg = localize_component(data_cfg, locale)
        return (
            "import dash_antd_components as dac\n\n"
            f"data_cfg = {pformat(data_cfg, width=100)}\n\n"
            f"options = {pformat(options, width=100)}\n\n"
            f"sheet = dac.Sheet(dataCfg=data_cfg, options=options, sheetType={sheet_type!r})"
        )
    if demo.id == "pdf-generation":
        from ...layouts.extensions.pdf.source import gallery_source

        return gallery_source(locale, next(iter(pdf_selection or []), "playground-svg"))
    return demo.python_source_for(locale)


@lru_cache(maxsize=512)
def demo_code(
    demo_id: str,
    locale: str,
    chart_type: str | None,
    sheet_mode: str | None,
    sheet_metric: str | None,
    sheet_theme: str | None,
    sheet_color: str | None,
    pdf_selection: str | None,
) -> tuple[str, str]:
    demo = get_demo(demo_id)
    if demo is None:
        raise KeyError(demo_id)
    python_source = selected_demo_source(
        demo,
        locale,
        chart_type,
        sheet_mode,
        sheet_metric,
        sheet_theme,
        sheet_color,
        [pdf_selection] if pdf_selection else None,
    )
    if demo_id in {"sheet-dynamic", "sheet-theme", "sheet-population-analysis", "pdf-generation"}:
        python_source = format_python_example(python_source)
    javascript = demo.javascript_source_for(locale)
    if demo_id in {"chart-gallery", "sheet-dynamic", "sheet-theme", "sheet-population-analysis", "pdf-generation"}:
        javascript = focused_javascript_source(javascript, python_source)
    return python_source, javascript


def register_callbacks(app) -> None:
    @app.callback(
        Output("demo-code-modal", "open"),
        Output("demo-code-modal", "title"),
        Output("demo-code-highlight", "code"),
        Output("demo-js-highlight", "code"),
        Output("demo-js-section", "hidden"),
        inputs={
            "_clicks": Input({"type": "demo-more", "index": ALL}, "n_clicks"),
            "_cancel": Input("demo-code-modal", "n_cancel"),
            "active_keys": State({"type": "demo-more", "index": ALL}, "activeKey"),
            "dropdown_ids": State({"type": "demo-more", "index": ALL}, "id"),
            "locale_value": State("locale", "data"),
            "pdf_selection": State({"type": "pdf-generation-selection", "index": ALL}, "data"),
            "chart_type": State("chart-chart-type", "value", allow_optional=True),
            "sheet_mode": State("sheet-population-mode", "value", allow_optional=True),
            "sheet_metric": State("sheet-metric-control", "value", allow_optional=True),
            "sheet_theme": State("sheet-theme-control", "value", allow_optional=True),
            "sheet_color": State("sheet-theme-color", "completeValue", allow_optional=True),
        },
        prevent_initial_call=True,
    )
    def show_code(
        _clicks,
        _cancel,
        active_keys,
        dropdown_ids,
        locale_value,
        pdf_selection,
        chart_type,
        sheet_mode,
        sheet_metric,
        sheet_theme,
        sheet_color,
    ):
        locale = normalize_locale(locale_value)
        triggered = ctx.triggered_id
        if triggered == "demo-code-modal":
            return False, no_update, no_update, no_update, no_update
        if not isinstance(triggered, dict):
            return no_update, no_update, no_update, no_update, no_update
        demo_id = triggered.get("index")
        if not isinstance(demo_id, str):
            return no_update, no_update, no_update, no_update, no_update
        selected = next(
            (
                key
                for key, item in zip(active_keys or [], dropdown_ids or [], strict=False)
                if isinstance(item, dict) and item.get("index") == demo_id
            ),
            None,
        )
        demo = get_demo(demo_id)
        if selected != "code" or demo is None:
            return no_update, no_update, no_update, no_update, no_update
        python_source, javascript = demo_code(
            demo_id,
            locale,
            chart_type,
            sheet_mode,
            sheet_metric,
            sheet_theme,
            sheet_color,
            next(iter(pdf_selection or []), None),
        )
        return (
            True,
            f"{demo.title_for(locale)} · {text('code_title', locale)}",
            python_source,
            javascript,
            not bool(javascript),
        )
