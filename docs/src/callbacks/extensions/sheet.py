"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx

from ...layouts.extensions.sheet.population import population_config
from ...utils.i18n import localize_component, normalize_locale

SALES_DATA = [
    {"province": "浙江", "city": "杭州", "category": "家具", "type": "桌子", "sales": 7789, "profit": 2367},
    {"province": "浙江", "city": "杭州", "category": "办公用品", "type": "纸张", "sales": 3877, "profit": 1120},
    {"province": "浙江", "city": "宁波", "category": "家具", "type": "椅子", "sales": 8244, "profit": 2590},
    {"province": "浙江", "city": "宁波", "category": "办公用品", "type": "笔", "sales": 2988, "profit": 690},
    {"province": "四川", "city": "成都", "category": "家具", "type": "桌子", "sales": 6250, "profit": 1730},
    {"province": "四川", "city": "成都", "category": "办公用品", "type": "纸张", "sales": 4521, "profit": 1300},
    {"province": "四川", "city": "绵阳", "category": "家具", "type": "椅子", "sales": 5420, "profit": 1488},
    {"province": "四川", "city": "绵阳", "category": "办公用品", "type": "笔", "sales": 2190, "profit": 510},
]

META = [
    {"field": "province", "name": "省份"},
    {"field": "city", "name": "城市"},
    {"field": "category", "name": "品类"},
    {"field": "type", "name": "子类别"},
    {"field": "sales", "name": "销售额"},
    {"field": "profit", "name": "利润"},
]


def pivot_data(values=("sales", "profit"), locale="zh-cn"):
    return localize_component(
        {
            "fields": {
                "rows": ["province", "city"],
                "columns": ["category", "type"],
                "values": list(values),
                "valueInCols": True,
            },
            "meta": META,
            "data": SALES_DATA,
        },
        normalize_locale(locale),
    )


def linked_chart_options(data, locale="zh-cn"):
    chart_data = [
        {
            "label": f"{item['city']} · {item['type']}",
            "metric": metric,
            "value": item[field],
        }
        for item in data
        for metric, field in (("销售额", "sales"), ("利润", "profit"))
    ]
    return localize_component(
        {
            "type": "interval",
            "data": chart_data,
            "encode": {"x": "label", "y": "value", "color": "metric"},
            "transform": [{"type": "dodgeX"}],
            "scale": {"y": {"domainMin": 0}},
            "axis": {"x": {"title": None}, "y": {"title": "金额"}},
            "legend": {"color": {"position": "top"}},
        },
        normalize_locale(locale),
    )


def linked_sales(cell_data, locale="zh-cn"):
    localized_data = localize_component(SALES_DATA, normalize_locale(locale))
    query = linked_query(cell_data)
    linked_data = [item for item in localized_data if all(item.get(key) == value for key, value in query.items())]
    fallback_title = localize_component("全部地区", normalize_locale(locale))
    return linked_data or localized_data, " / ".join(str(value) for value in query.values()) or fallback_title


def linked_query(cell_data):
    return {
        key: value
        for group in (
            (cell_data or {}).get("rowQuery") or {},
            (cell_data or {}).get("colQuery") or {},
        )
        for key, value in group.items()
        if key in {"province", "city", "category", "type"}
    }


def linked_sales_update(selected_data, locale="zh-cn"):
    cells = (selected_data or {}).get("cells") or []
    linked_data, title = linked_sales(cells[0] if cells else None, locale)
    return linked_chart_options(linked_data, locale), title


def sheet_theme_update(theme_name, theme_color):
    if theme_name == "custom":
        return {"name": "colorful"}, theme_color or "#1677ff", False
    return {"name": theme_name or "default"}, None, True


def population_analysis_update(mode, event_data, state, locale, triggered_id):
    mode = mode or "drill"
    state = state or {}
    drilled = bool(state.get("drilled"))
    merged = bool(state.get("merged"))
    revision = state.get("revision", 0)
    revision = revision if isinstance(revision, int) else 0
    detail = (event_data or {}).get("detail") or {}
    if triggered_id == "sheet-population-mode":
        drilled = False
        merged = False
        revision += 1
    elif mode != "drill":
        drilled = False
        merged = False
    elif triggered_id == "sheet-population-reset":
        drilled = False
        merged = False
        revision += 1
    elif (
        triggered_id == "sheet-population-sheet"
        and (event_data or {}).get("name") == "tooltip:action"
        and detail.get("action") == "drillDown"
    ):
        drilled = True
        merged = False
        revision += 1
    elif (
        triggered_id == "sheet-population-sheet"
        and (event_data or {}).get("name") == "tooltip:action"
        and detail.get("action") == "merge"
    ):
        merged = True

    data_cfg, options, sheet_type, title, context = population_config(mode, drilled, merged)
    normalized_locale = normalize_locale(locale)
    can_reset = mode == "drill" and (drilled or merged)
    return (
        localize_component(data_cfg, normalized_locale),
        localize_component(options, normalized_locale),
        sheet_type,
        localize_component(title, normalized_locale),
        localize_component(context, normalized_locale),
        not can_reset,
        f"sheet-population-{revision}",
        {"drilled": drilled, "merged": merged, "revision": revision},
    )


def register_callbacks(app):
    @app.callback(
        Output("sheet-dynamic", "dataCfg"),
        Input("sheet-metric-control", "value"),
        State("locale", "data"),
    )
    def update_metric(value, locale):
        return pivot_data(("sales",) if value == "sales" else ("sales", "profit"), locale)

    @app.callback(
        Output("sheet-switcher-sheet", "dataCfg"),
        Output("sheet-switcher-control", "rows"),
        Output("sheet-switcher-control", "columns"),
        Output("sheet-switcher-control", "values"),
        Input("sheet-switcher-control", "result"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def update_s2_fields(result, locale):
        hidden_values = {item["id"] for item in result["values"]["hideItems"]}
        fields = {
            "rows": [item["id"] for item in result["rows"]["items"]],
            "columns": [item["id"] for item in result["columns"]["items"]],
            "values": [item["id"] for item in result["values"]["items"] if item["id"] not in hidden_values],
        }
        switcher_fields = {
            "rows": {"items": result["rows"]["items"]},
            "columns": {"items": result["columns"]["items"]},
            "values": {"selectable": True, "items": result["values"]["items"]},
        }
        data_cfg = pivot_data(tuple(fields["values"]), locale)
        data_cfg["fields"] = fields
        return (
            data_cfg,
            switcher_fields["rows"],
            switcher_fields["columns"],
            switcher_fields["values"],
        )

    @app.callback(
        Output("sheet-theme-preview", "themeCfg"),
        Output("sheet-theme-preview", "themeColor"),
        Output("sheet-theme-color", "disabled"),
        Input("sheet-theme-control", "value"),
        Input("sheet-theme-color", "completeValue"),
    )
    def update_s2_theme(theme_name, theme_color):
        return sheet_theme_update(theme_name, theme_color)

    @app.callback(
        Output("sheet-linked-chart", "options"),
        Output("sheet-linked-title", "children"),
        Input("sheet-events", "selectionState"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def link_sales_data(selected_data, locale):
        return linked_sales_update(selected_data, locale)

    @app.callback(
        Output("sheet-population-sheet", "dataCfg"),
        Output("sheet-population-sheet", "options"),
        Output("sheet-population-sheet", "sheetType"),
        Output("sheet-population-title", "children"),
        Output("sheet-population-context", "children"),
        Output("sheet-population-reset", "disabled"),
        Output("sheet-population-sheet", "key"),
        Output("sheet-population-state", "data"),
        Input("sheet-population-mode", "value"),
        Input("sheet-population-sheet", "eventData"),
        Input("sheet-population-reset", "n_clicks"),
        Input("locale", "data"),
        State("sheet-population-state", "data"),
    )
    def update_population_analysis(mode, event_data, _reset, locale, state):
        return population_analysis_update(mode, event_data, state, locale, ctx.triggered_id)
