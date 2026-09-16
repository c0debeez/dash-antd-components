"""Callbacks for the L7 documentation examples."""

from __future__ import annotations

import json

from dash import Input, Output, State, ctx, no_update

from ...layouts.extensions.l7.layout import (
    BASE_LAYER_CASES,
    BASE_LAYER_VIEW_STATES,
    BASE_MAP_LAYER,
    BOSWASH_BOUNDS,
    CHINESE_MAP,
    CITY_LAYER,
    ENGLISH_BASE_LAYER_CASES,
    ENGLISH_BASE_LAYER_VIEW_STATES,
    ENGLISH_MAP,
    MAP_CONFIG_SNIPPETS,
    NYC_CITY_LAYER,
    build_l7_map_preview,
    map_token_input_state,
)
from ...utils.i18n import localize_component, normalize_locale


def l7_map_content(locale):
    if normalize_locale(locale) == "en-us":
        return ENGLISH_MAP, [NYC_CITY_LAYER]
    return CHINESE_MAP, [BASE_MAP_LAYER, CITY_LAYER]


def l7_map_code(value: str | None) -> str:
    return MAP_CONFIG_SNIPPETS.get(value or "map", MAP_CONFIG_SNIPPETS["map"])


def l7_view_state(triggered_id: str | None, locale="zh-cn"):
    if normalize_locale(locale) == "en-us":
        if triggered_id == "l7-focus-hangzhou":
            return {"center": [-74.006, 40.7128], "zoom": 11}
        return {"bounds": BOSWASH_BOUNDS, "fitBoundsOptions": {"padding": 32}}
    if triggered_id == "l7-focus-hangzhou":
        return {"center": [120.2108, 30.246], "zoom": 11}
    return {"bounds": [[118.3, 29.6], [122.2, 32.5]], "fitBoundsOptions": {"padding": 32}}


def l7_event_json(prop: str, click_data, hover_data, relayout_data) -> str:
    values = {"clickData": click_data, "hoverData": hover_data, "relayoutData": relayout_data}
    return json.dumps({prop: values[prop]}, ensure_ascii=False, indent=2, default=str)


def l7_base_layers(value: str | None, locale):
    selected = value or "point"
    normalized_locale = normalize_locale(locale)
    if normalized_locale == "en-us":
        layer = localize_component(ENGLISH_BASE_LAYER_CASES[selected], normalized_locale)
        return ENGLISH_MAP, [layer], ENGLISH_BASE_LAYER_VIEW_STATES[selected]
    layer = localize_component(BASE_LAYER_CASES[selected], normalized_locale)
    return CHINESE_MAP, [BASE_MAP_LAYER, layer], BASE_LAYER_VIEW_STATES[selected]


def register_callbacks(app):
    @app.callback(
        Output("l7-map-config-code", "code"),
        Output("l7-map-config-preview", "children"),
        Output("l7-map-config-token", "disabled"),
        Output("l7-map-config-token", "placeholder"),
        Output("l7-map-config-token", "value"),
        Input("l7-map-config-selector", "value"),
        Input("l7-map-config-token", "value"),
        Input("usage-locale", "data"),
    )
    def update_l7_map_preview(value, token, locale):
        reset_token = ctx.triggered_id == "l7-map-config-selector"
        preview_token = "" if reset_token else token
        disabled, placeholder = map_token_input_state(value, normalize_locale(locale))
        preview = build_l7_map_preview(value, preview_token, normalize_locale(locale))
        return l7_map_code(value), preview, disabled, placeholder, "" if reset_token else no_update

    @app.callback(
        Output("l7-base-layer-map", "map"),
        Output("l7-base-layer-map", "layers"),
        Output("l7-base-layer-map", "viewState"),
        Input("l7-base-layer-control", "value"),
        Input("usage-locale", "data"),
    )
    def update_l7_base_layer(value, locale):
        return l7_base_layers(value, locale)

    @app.callback(
        Output("l7-scene-control", "map"),
        Output("l7-scene-control", "layers"),
        Output("l7-events-map", "map"),
        Output("l7-events-map", "layers"),
        Input("usage-locale", "data"),
    )
    def update_l7_map_locale(locale):
        map_config, layers = l7_map_content(locale)
        return map_config, layers, map_config, layers

    @app.callback(
        Output("l7-scene-control", "viewState"),
        Input("l7-focus-hangzhou", "n_clicks"),
        Input("l7-focus-region", "n_clicks"),
        State("usage-locale", "data"),
        prevent_initial_call=True,
    )
    def update_l7_view(_, __, locale):
        return l7_view_state(ctx.triggered_id, locale)

    @app.callback(
        Output("l7-events-output", "code"),
        Input("l7-events-map", "clickData"),
        Input("l7-events-map", "hoverData"),
        Input("l7-events-map", "relayoutData"),
    )
    def show_l7_event(click_data, hover_data, relayout_data):
        prop = ctx.triggered[0]["prop_id"].rsplit(".", 1)[-1] if ctx.triggered else "relayoutData"
        return l7_event_json(prop, click_data, hover_data, relayout_data)
