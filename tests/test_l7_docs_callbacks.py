import json

from dash import Dash

import dash_antd_components as dac
from docs.src.callbacks.extensions.l7 import (
    l7_base_layers,
    l7_event_json,
    l7_map_code,
    l7_map_content,
    l7_view_state,
    register_callbacks,
)
from docs.src.layouts.extensions.l7.layout import (
    base_layers,
    build_l7_map_preview,
    configured_map,
    events,
    map_token_input_state,
    scene_control,
)


def test_l7_documentation_callbacks_are_registered():
    app = Dash(__name__, suppress_callback_exceptions=True)
    register_callbacks(app)

    assert "l7-scene-control.viewState" in app.callback_map
    assert "l7-events-output.code" in app.callback_map
    assert any(
        "l7-map-config-code.code" in callback_id and "l7-map-config-preview.children" in callback_id
        for callback_id in app.callback_map
    )
    assert any(
        "l7-base-layer-map.map" in callback_id
        and "l7-base-layer-map.layers" in callback_id
        and "l7-base-layer-map.viewState" in callback_id
        for callback_id in app.callback_map
    )
    assert any("l7-scene-control.map" in callback_id and "l7-events-map.map" in callback_id for callback_id in app.callback_map)


def test_l7_view_state_targets_button_actions():
    assert l7_view_state("l7-focus-hangzhou") == {"center": [120.2108, 30.246], "zoom": 11}
    assert l7_view_state("l7-focus-region") == {
        "bounds": [[118.3, 29.6], [122.2, 32.5]],
        "fitBoundsOptions": {"padding": 32},
    }
    assert l7_view_state("l7-focus-hangzhou", "en-us") == {"center": [-74.006, 40.7128], "zoom": 11}
    assert l7_view_state("l7-focus-region", "en-us") == {
        "bounds": [[-77.5, 38.5], [-70.5, 42.8]],
        "fitBoundsOptions": {"padding": 32},
    }


def test_l7_english_mode_uses_maplibre_and_new_york_data():
    map_config, layers = l7_map_content("en-us")

    assert map_config == {
        "type": "MapLibre",
        "style": "https://tiles.openfreemap.org/styles/liberty",
        "center": [-74.006, 40.7128],
        "zoom": 9,
        "minZoom": 3.5,
        "maxZoom": 18,
        "maxBounds": [[-125.0, 24.0], [-66.5, 49.5]],
        "renderWorldCopies": False,
    }
    assert len(layers) == 1
    assert layers[0]["id"] == "new-york-boroughs"
    assert {item["name"] for item in layers[0]["source"]["data"]} == {"Manhattan", "Brooklyn", "Queens"}


def test_l7_configured_map_switches_code_and_renders_a_preview():
    demo = configured_map()
    selector, token_input, preview, code = demo.children

    assert isinstance(selector, dac.RadioGroup)
    assert selector.value == "map"
    assert selector.optionType == "button"
    assert selector.buttonStyle == "solid"
    assert not hasattr(selector, "block")
    assert selector.style["overflowX"] == "auto"
    assert selector.style["whiteSpace"] == "nowrap"
    assert all(option["style"]["whiteSpace"] == "nowrap" for option in selector.options)
    assert [option["value"] for option in selector.options] == [
        "map",
        "gaode",
        "baidu",
        "tencent",
        "mapbox",
        "maplibre",
        "leaflet",
        "tianditu",
    ]
    assert isinstance(token_input, dac.PasswordInput)
    assert token_input.disabled is True
    assert isinstance(preview.children, dac.L7)
    assert preview.children.map["type"] == "Map"
    assert isinstance(code, dac.Prism)
    assert code.code == l7_map_code("map")

    expected_types = {
        "map": "Map",
        "gaode": "Gaode",
        "baidu": "Baidu",
        "tencent": "Tencent",
        "mapbox": "Mapbox",
        "maplibre": "MapLibre",
        "leaflet": "Leaflet",
        "tianditu": "Tianditu",
    }
    for value, map_type in expected_types.items():
        snippet = l7_map_code(value)
        assert f'"type": "{map_type}"' in snippet
        compile(snippet, f"<{value}>", "exec")
    assert l7_map_code("unknown") == l7_map_code("map")


def test_l7_map_preview_requires_tokens_only_for_hosted_map_providers():
    for value in ("map",):
        disabled, placeholder = map_token_input_state(value)
        assert disabled is True
        assert "无需" in placeholder
        assert isinstance(build_l7_map_preview(value), dac.L7)
        assert "token" not in build_l7_map_preview(value, "unused").map

    for value in ("gaode", "baidu", "tencent", "mapbox", "maplibre", "leaflet", "tianditu"):
        disabled, placeholder = map_token_input_state(value)
        assert disabled is False
        assert "Token" in placeholder
        assert isinstance(build_l7_map_preview(value), dac.Flex)

        preview = build_l7_map_preview(value, " preview-token ")
        assert isinstance(preview, dac.L7)
        if value == "maplibre":
            assert preview.map["style"].endswith("?key=preview-token")
            assert "token" not in preview.map
        elif value == "leaflet":
            assert preview.map["style"].endswith("&tk=preview-token")
            assert preview.map["tileOptions"]["subdomains"] == ["0", "1", "2", "3", "4", "5", "6", "7"]
            assert "token" not in preview.map
        else:
            assert preview.map["token"].startswith("preview")
            assert preview.map["token"].endswith("token")


def test_l7_event_output_keeps_the_triggered_property():
    result = l7_event_json("clickData", {"feature": {"name": "杭州"}}, None, None)

    assert json.loads(result) == {"clickData": {"feature": {"name": "杭州"}}}


def test_l7_event_output_is_not_height_limited():
    output = events().children[1]

    assert "max-h-" not in (output.className or "")


def test_l7_examples_use_radio_and_hide_the_scene_logo():
    layer_demo = base_layers()

    assert isinstance(layer_demo.children[0], dac.RadioGroup)
    assert layer_demo.children[0].optionType == "button"
    maps = [scene_control().children[1], events().children[0], layer_demo.children[1]]
    assert all(component.options["logoVisible"] is False for component in maps)


def test_l7_base_layer_switcher_supports_each_documented_layer():
    expected_types = {
        "point": "point",
        "line": "line",
        "polygon": "polygon",
        "heatmap": "heatmap",
        "text": "point",
        "image": "image",
        "raster": "raster",
        "rasterTile": "raster",
    }

    for value, layer_type in expected_types.items():
        map_config, layers, view_state = l7_base_layers(value, "zh-cn")
        assert map_config["type"] == "Map"
        assert layers[0]["id"] == "base-map"
        assert layers[1]["type"] == layer_type
        if value != "rasterTile":
            assert layers[1]["options"]["autoFit"] is True
        assert view_state

    polygon = l7_base_layers("polygon", "zh-cn")[1][1]
    assert polygon["source"]["options"]["parser"] == {"type": "geojson"}
    assert polygon["color"] == {
        "field": "adcode",
        "values": ["#0f9960", "#33a02c", "#477eb8"],
    }
    assert polygon["active"] is True
    assert polygon["style"] == {"opacity": 0.6}

    text_layer = l7_base_layers("text", "zh-cn")[1][1]
    assert text_layer["type"] == "point"
    assert text_layer["source"]["options"]["parser"] == {"type": "json", "x": "j", "y": "w"}
    assert text_layer["shape"] == {"field": "text", "values": "text"}
    assert text_layer["size"] == 18
    assert text_layer["color"]["field"] == "t"
    assert text_layer["color"]["values"] == [
        "#ffba08",
        "#faa307",
        "#f48c06",
        "#e85d04",
        "#dc2f02",
        "#d00000",
        "#9d0208",
        "#6a040f",
        "#370617",
        "#03071e",
    ]
    assert text_layer["style"] == {
        "opacity": 1,
        "fontSize": 18,
        "stroke": "#fff",
        "strokeWidth": 2,
        "textAllowOverlap": False,
        "padding": [10, 10],
    }

    image = l7_base_layers("image", "zh-cn")[1][1]
    assert image["source"]["options"]["parser"] == {
        "type": "image",
        "extent": [121.168, 30.2828, 121.384, 30.4219],
    }
    assert image["style"] == {"opacity": 0.8}

    raster = l7_base_layers("raster", "zh-cn")[1][1]
    assert raster["source"]["options"]["parser"] == {
        "type": "raster",
        "width": 4,
        "height": 4,
        "min": 0,
        "max": 80,
        "extent": [118.2, 29.0, 122.5, 33.0],
    }
    assert raster["style"] == {
        "opacity": 0.8,
        "domain": [0, 2000],
        "rampColors": {
            "colors": ["#206C7C", "#2EA9A1", "#91EABC", "#FFF598", "#F7B74A", "#FF4818"],
            "positions": [0, 0.2, 0.4, 0.6, 0.8, 1],
        },
    }

    raster_tile = l7_base_layers("rasterTile", "zh-cn")[1][1]
    assert raster_tile == {
        "id": "base-layer-raster-tile",
        "type": "raster",
        "source": {
            "data": "https://webst0{1-4}.is.autonavi.com/appmaptile?style=6&x={x}&y={y}&z={z}",
            "options": {"parser": {"type": "rasterTile", "tileSize": 256, "zoomOffset": 0}},
        },
        "visible": True,
        "style": {},
    }


def test_l7_english_base_layers_stay_in_new_york():
    for value in ("point", "line", "polygon", "heatmap", "text", "image", "raster", "rasterTile"):
        map_config, layers, view_state = l7_base_layers(value, "en-us")
        assert map_config["type"] == "MapLibre"
        assert map_config["maxBounds"] == [[-125.0, 24.0], [-66.5, 49.5]]
        assert len(layers) == 1
        assert view_state

    point = l7_base_layers("point", "en-us")[1][0]
    assert {item["name"] for item in point["source"]["data"]} == {
        "Manhattan",
        "Brooklyn",
        "Queens",
        "Staten Island",
    }
    polygon = l7_base_layers("polygon", "en-us")[1][0]
    assert polygon["source"]["data"]["type"] == "FeatureCollection"
    assert {feature["properties"]["name"] for feature in polygon["source"]["data"]["features"]} == {
        "Manhattan",
        "Brooklyn",
        "Queens",
    }
