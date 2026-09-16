import inspect
import json
import typing
from pathlib import Path

import dash_antd_components as dac


def test_l7_public_contract_and_lazy_resource():
    layer = {
        "id": "cities",
        "type": "point",
        "source": {
            "data": [{"lng": 0, "lat": 0, "value": 1}],
            "options": {
                "parser": {"type": "json", "x": "lng", "y": "lat"},
                "transforms": [{"type": "hexagon", "size": 1000, "field": "value", "method": "sum"}],
                "cluster": True,
                "clusterOptions": {"radius": 40, "minZoom": 0, "maxZoom": 16},
            },
        },
        "options": {
            "zIndex": 2,
            "minZoom": 1,
            "maxZoom": 18,
            "autoFit": False,
            "pickingBuffer": 4,
            "blend": "normal",
            "enablePropagation": False,
            "enableRelativeCoordinates": True,
            "maskLayers": [],
            "enableMask": True,
            "maskInside": True,
            "maskOperation": "and",
        },
        "shape": "circle",
        "size": 20,
        "texture": "icon",
        "style": {
            "opacity": 0.8,
            "stroke": "#fff",
            "strokeWidth": 1,
            "unit": "pixel",
            "offsets": [0, 0],
            "rotation": 0,
            "lightEnable": True,
        },
    }
    line_layer = {
        "id": "routes",
        "type": "line",
        "source": {
            "data": [{"lng": 0, "lat": 0, "lng1": 1, "lat1": 1, "value": 10}],
            "options": {"parser": {"type": "json", "x": "lng", "y": "lat", "x1": "lng1", "y1": "lat1"}},
        },
        "shape": "arc",
        "size": 2,
        "texture": "icon",
        "style": {
            "opacity": 0.8,
            "lineTexture": True,
            "iconStep": 30,
            "textureBlend": "replace",
            "thetaOffset": 0.35,
            "lineType": "dash",
            "dashArray": [5, 5],
        },
        "animate": {"enable": True, "duration": 2, "interval": 0.2, "trailLength": 0.6},
    }
    polygon_layer = {
        "id": "districts",
        "type": "polygon",
        "source": {
            "data": {
                "type": "FeatureCollection",
                "features": [],
            },
        },
        "shape": "extrude",
        "color": "#1677ff",
        "size": {"field": "height", "values": [10, 100]},
        "style": {
            "opacity": 0.85,
            "topsurface": True,
            "sidesurface": True,
            "heightfixed": False,
            "raisingHeight": 10,
            "sourceColor": "#10239e",
            "targetColor": "#69c0ff",
            "pickLight": True,
        },
    }
    image_layer = {
        "id": "overlay",
        "type": "image",
        "source": {
            "data": "data:image/png;base64,iVBORw0KGgo=",
            "options": {
                "parser": {
                    "type": "image",
                    "coordinates": [[0, 1], [1, 1], [1, 0], [0, 0]],
                    "requestParameters": {"credentials": "omit"},
                },
            },
        },
        "style": {
            "opacity": 0.85,
            "brightness": 1.1,
            "contrast": 1.05,
            "saturation": 0.9,
            "gamma": 1,
        },
    }
    raster_layer = {
        "id": "elevation",
        "type": "raster",
        "source": {
            "data": [0, 10, 20, 30],
            "options": {
                "parser": {
                    "type": "raster",
                    "width": 2,
                    "height": 2,
                    "extent": [0, 0, 1, 1],
                    "min": 0,
                    "max": 30,
                },
            },
        },
        "style": {
            "opacity": 0.9,
            "domain": [0, 30],
            "noDataValue": -9999,
            "clampLow": True,
            "clampHigh": True,
            "rampColors": {
                "type": "linear",
                "positions": [0, 0.5, 1],
                "colors": ["#006837", "#78c679", "#ffffcc"],
            },
        },
    }
    tile_debug_layer = {
        "id": "tile-debug",
        "type": "tileDebug",
        "options": {"zIndex": 10000},
        "visible": True,
    }
    geometry_layer = {
        "id": "particles",
        "type": "geometry",
        "shape": "sprite",
        "size": 10,
        "style": {
            "center": [120, 30],
            "spriteCount": 120,
            "spriteRadius": 10,
            "spriteTop": 300,
            "spriteUpdate": 10,
            "spriteScale": 0.6,
            "spriteAnimate": "down",
        },
    }
    canvas_layer = {
        "id": "canvas-overlay",
        "type": "canvas",
        "options": {
            "contextType": "canvas2d",
            "trigger": "end",
            "getContext": {"function": "l7.getCanvasContext"},
        },
        "draw": {"function": "l7.drawCanvas", "options": {"color": "#1677ff"}},
    }
    city_building_layer = {
        "id": "buildings",
        "type": "cityBuilding",
        "source": {"data": {"type": "FeatureCollection", "features": []}},
        "size": {"field": "height", "values": {"function": "l7.buildingHeight"}},
        "color": "#1a6fb5",
        "animate": True,
        "style": {
            "opacity": 0.9,
            "baseColor": "rgb(16,16,16)",
            "brightColor": "rgb(255,176,38)",
            "windowColor": "rgb(30,60,89)",
            "sweep": {
                "enable": True,
                "sweepRadius": 1,
                "sweepColor": "#ffffff",
                "sweepSpeed": 0.4,
            },
        },
        "light": 18,
    }
    markers = [{"id": "origin", "lngLat": [0, 0]}]
    marker_layer = {
        "cluster": True,
        "clusterOption": {"radius": 80},
        "markerOption": {"color": "#1677ff"},
    }
    popups = [
        {"id": "origin-popup", "lngLat": [0, 0], "text": "Origin"},
        {
            "id": "city-popup",
            "type": "layerPopup",
            "items": [{"layer": "cities", "fields": ["value"]}],
            "trigger": "click",
        },
    ]
    controls = [
        "zoom",
        {"id": "metric-scale", "type": "scale", "position": "bottomleft", "metric": True},
        {"id": "layers", "type": "layerSwitch", "layers": ["cities"], "multiple": True},
        {"id": "export", "type": "exportImage", "imageType": "png"},
    ]
    map_config = {
        "type": "Mapbox",
        "center": [0, 0],
        "bounds": [[-10, -5], [10, 5]],
        "fitBoundsOptions": {"padding": 20},
        "accessToken": "public-token",
        "attributionControl": False,
        "cooperativeGestures": True,
    }
    options = {"logoPosition": "bottomright", "stencil": True, "renderer": "device"}
    view_state = {"center": [1, 2], "zoom": 4, "pitch": 15, "rotation": 10}
    component = dac.L7(
        map=map_config,
        layers=[
            layer,
            line_layer,
            polygon_layer,
            image_layer,
            raster_layer,
            tile_debug_layer,
            geometry_layer,
            canvas_layer,
            city_building_layer,
        ],
        markers=markers,
        markerLayer=marker_layer,
        popups=popups,
        controls=controls,
        options=options,
        viewState=view_state,
        images={"icon": "/assets/icon.png"},
    )
    props = json.loads(json.dumps(component.to_plotly_json()))["props"]
    assert props["layers"] == [
        layer,
        line_layer,
        polygon_layer,
        image_layer,
        raster_layer,
        tile_debug_layer,
        geometry_layer,
        canvas_layer,
        city_building_layer,
    ]
    assert props["map"] == map_config
    assert props["markers"] == markers
    assert props["markerLayer"] == marker_layer
    assert props["popups"] == popups
    assert props["controls"] == controls
    assert props["options"] == options
    assert props["viewState"] == view_state
    assert "ready" not in component._prop_names
    assert "errorData" in component._prop_names
    assert "exportData" in component._prop_names
    assert "viewState" in component._prop_names
    assert any(resource.get("relative_package_path") == "async-l7.js" and resource.get("async") for resource in dac._js_dist)
    assert (Path(dac.__file__).parent / "async-l7.js").is_file()
    for adapter in ("baidu", "earth", "gaode", "google", "leaflet", "mapbox", "maplibre", "tencent", "tianditu"):
        resource = f"async-l7-{adapter}.js"
        assert any(item.get("relative_package_path") == resource and item.get("async") for item in dac._js_dist)
        assert (Path(dac.__file__).parent / resource).is_file()


def test_l7_nested_python_types():
    from dash_antd_components.L7 import (
        ActiveOptionsType,
        AnimateOptionsType,
        CanvasLayerOptionsType,
        CanvasLayerType,
        CityBuildingLayerType,
        CityBuildingStyleType,
        CityBuildingSweepType,
        ClusterOptionsType,
        ControlType,
        ErrorType,
        ExportDataType,
        GeoJSONVTOptionsType,
        GeometryLayerType,
        GeometryShapeType,
        GeometryStyleType,
        ImageLayerType,
        ImageParserType,
        ImageSourceOptionsType,
        ImageSourceType,
        ImageStyleType,
        LayerOptionsType,
        LayerType,
        LineLayerType,
        LineShapeType,
        LineStyleType,
        LineSymbolType,
        MapType,
        MarkerLayerOptionsType,
        MarkerType,
        ParserType,
        PointAnchorType,
        PointLayerType,
        PointShapeType,
        PointStyleType,
        PolygonLayerType,
        PolygonOpacityLinearType,
        PolygonShapeType,
        PolygonStyleType,
        PopupType,
        RasterLayerType,
        RasterParserType,
        RasterSourceOptionsType,
        RasterSourceType,
        RasterStyleType,
        RelayoutType,
        ScaleConfigType,
        SceneOptionsType,
        SourceOptionsType,
        SourceType,
        TileBandType,
        TileDebugLayerType,
        TileRequestParametersType,
        ViewStateType,
        WMTSOptionsType,
    )

    assert MapType in typing.get_args(inspect.signature(dac.L7.__init__).parameters["map"].annotation)
    map_fields = typing.get_type_hints(MapType).keys()
    assert {
        "bounds",
        "fitBoundsOptions",
        "accessToken",
        "plugin",
        "libraries",
        "mapSize",
        "attributionControl",
        "cooperativeGestures",
        "touchPitch",
        "viewMode",
        "tileOptions",
    } <= map_fields
    assert {"mapInstance", "container", "id"}.isdisjoint(map_fields)
    layers_annotation = inspect.signature(dac.L7.__init__).parameters["layers"].annotation
    layers_sequence = next(item for item in typing.get_args(layers_annotation) if item is not type(None))
    assert typing.get_args(layers_sequence) == (LayerType,)
    layer_types = set(typing.get_args(LayerType))
    assert {
        PointLayerType,
        LineLayerType,
        PolygonLayerType,
        ImageLayerType,
        RasterLayerType,
        TileDebugLayerType,
        GeometryLayerType,
        CanvasLayerType,
        CityBuildingLayerType,
    } <= layer_types
    assert {"id", "type", "source", "color", "size", "rotate", "texture", "style"} <= typing.get_type_hints(
        PointLayerType
    ).keys()
    assert typing.get_type_hints(PointLayerType)["shape"] == PointShapeType
    assert {
        "opacity",
        "stroke",
        "strokeWidth",
        "strokeOpacity",
        "blur",
        "offsets",
        "rotation",
        "unit",
        "raisingHeight",
        "heightfixed",
        "depth",
        "lightEnable",
        "billboard",
        "anchor",
        "textOffset",
        "textAnchor",
        "opacityLinear",
        "speed",
    } <= typing.get_type_hints(PointStyleType).keys()
    assert set(typing.get_args(PointAnchorType)) == {
        "center",
        "top",
        "top-right",
        "right",
        "bottom-right",
        "bottom",
        "bottom-left",
        "left",
        "top-left",
        "bottom-center",
    }
    assert typing.get_type_hints(LineLayerType)["shape"] == LineShapeType
    assert {
        "opacity",
        "lineType",
        "dashArray",
        "segmentNumber",
        "forward",
        "lineTexture",
        "iconStep",
        "iconStepCount",
        "textureBlend",
        "linearDir",
        "sourceColor",
        "targetColor",
        "thetaOffset",
        "globalArcHeight",
        "vertexHeightScale",
        "borderWidth",
        "borderColor",
        "strokeWidth",
        "stroke",
        "strokeOpacity",
        "blur",
        "symbol",
        "rampColors",
        "gapWidth",
        "offsets",
        "raisingHeight",
        "heightfixed",
        "depth",
        "relativeOrigin",
        "coord",
        "featureId",
        "sourceLayer",
        "enablePicking",
        "workerEnabled",
    } <= typing.get_type_hints(LineStyleType).keys()
    assert {"source", "target"} == typing.get_type_hints(LineSymbolType).keys()
    assert typing.get_type_hints(PolygonLayerType)["shape"] == PolygonShapeType
    assert {
        "opacity",
        "stroke",
        "strokeWidth",
        "strokeOpacity",
        "depth",
        "raisingHeight",
        "heightfixed",
        "relativeOrigin",
        "coord",
        "opacityLinear",
        "topsurface",
        "sidesurface",
        "mapTexture",
        "sourceColor",
        "targetColor",
        "pickLight",
        "extrusionBase",
        "waterTexture",
        "speed",
        "watercolor",
        "watercolor2",
        "featureId",
        "sourceLayer",
    } <= typing.get_type_hints(PolygonStyleType).keys()
    assert {"enable", "dir"} == typing.get_type_hints(PolygonOpacityLinearType).keys()
    assert typing.get_type_hints(ImageLayerType)["source"] == ImageSourceType
    assert {"data", "options"} == typing.get_type_hints(ImageSourceType).keys()
    assert {"parser", "autoRender"} == typing.get_type_hints(ImageSourceOptionsType).keys()
    assert {"type", "extent", "coordinates", "requestParameters"} == typing.get_type_hints(ImageParserType).keys()
    assert {"opacity", "brightness", "contrast", "saturation", "gamma"} == typing.get_type_hints(ImageStyleType).keys()
    assert "shape" not in typing.get_type_hints(RasterLayerType)
    assert typing.get_type_hints(RasterLayerType)["source"] == RasterSourceType
    assert {"data", "options"} == typing.get_type_hints(RasterSourceType).keys()
    assert {"parser", "autoRender"} == typing.get_type_hints(RasterSourceOptionsType).keys()
    assert {
        "type",
        "extent",
        "coordinates",
        "width",
        "height",
        "min",
        "max",
        "bands",
        "countCut",
        "RMinMax",
        "GMinMax",
        "BMinMax",
        "tileSize",
        "minZoom",
        "maxZoom",
        "zoomOffset",
        "dataType",
        "updateStrategy",
        "warp",
        "requestParameters",
        "format",
        "operation",
        "getCustomData",
        "getURLFromTemplate",
        "transformResponse",
    } == typing.get_type_hints(RasterParserType).keys()
    assert {"id", "type", "options", "style", "visible"} == typing.get_type_hints(TileDebugLayerType).keys()
    geometry_fields = typing.get_type_hints(GeometryLayerType)
    assert geometry_fields["shape"] == GeometryShapeType
    assert {
        "id",
        "type",
        "source",
        "options",
        "shape",
        "color",
        "size",
        "rotate",
        "filter",
        "scale",
        "style",
        "visible",
    } <= geometry_fields.keys()
    assert set(typing.get_args(GeometryShapeType)) == {"plane", "sprite", "billboard"}
    assert {
        "opacity",
        "mapTexture",
        "terrainTexture",
        "center",
        "width",
        "height",
        "widthSegments",
        "heightSegments",
        "terrainClipHeight",
        "rgb2height",
        "canvasWidth",
        "canvasHeight",
        "drawCanvas",
        "spriteAnimate",
        "spriteRadius",
        "spriteCount",
        "spriteSpeed",
        "spriteTop",
        "spriteBottom",
        "spriteUpdate",
        "spriteScale",
    } == typing.get_type_hints(GeometryStyleType).keys()
    assert {"zIndex", "contextType", "getContext", "trigger"} == typing.get_type_hints(CanvasLayerOptionsType).keys()
    assert {"id", "type", "options", "draw", "visible"} == typing.get_type_hints(CanvasLayerType).keys()
    assert {"enable", "sweepRadius", "sweepColor", "sweepSpeed", "sweepCenter"} == typing.get_type_hints(
        CityBuildingSweepType
    ).keys()
    assert {"opacity", "baseColor", "brightColor", "windowColor", "time", "sweep"} == typing.get_type_hints(
        CityBuildingStyleType
    ).keys()
    assert {"source", "size", "color", "animate", "style", "light"} <= typing.get_type_hints(CityBuildingLayerType).keys()
    assert {"url", "bands"} == typing.get_type_hints(TileBandType).keys()
    assert {"headers", "method", "body", "type", "credentials", "collectResourceTiming"} == typing.get_type_hints(
        TileRequestParametersType
    ).keys()
    assert {
        "opacity",
        "domain",
        "noDataValue",
        "clampLow",
        "clampHigh",
        "rampColors",
        "channelRMax",
        "channelGMax",
        "channelBMax",
        "rScaler",
        "gScaler",
        "bScaler",
        "offset",
    } == typing.get_type_hints(RasterStyleType).keys()
    assert {
        "visible",
        "zIndex",
        "minZoom",
        "maxZoom",
        "autoFit",
        "fitBoundsOptions",
        "pickingBuffer",
        "blend",
        "enablePropagation",
        "enableRelativeCoordinates",
        "maskLayers",
        "enableMask",
        "maskInside",
        "maskOperation",
    } <= typing.get_type_hints(LayerOptionsType).keys()
    assert {"type", "neutral", "field", "domain", "range", "unknown", "ticks", "nice", "clamp", "format"} == (
        typing.get_type_hints(ScaleConfigType).keys()
    )
    assert {"enable", "type", "interval", "duration", "trailLength", "repeat", "speed", "rings"} == (
        typing.get_type_hints(AnimateOptionsType).keys()
    )
    assert {"color", "mix"} == typing.get_type_hints(ActiveOptionsType).keys()
    signature = inspect.signature(dac.L7.__init__).parameters
    assert "MarkerType" in str(signature["markers"].annotation)
    assert "MarkerLayerOptionsType" in str(signature["markerLayer"].annotation)
    assert "PopupType" in str(signature["popups"].annotation)
    assert "ControlType" in str(signature["controls"].annotation)
    assert "ExportDataType" in str(signature["exportData"].annotation)
    assert "SceneOptionsType" in str(signature["options"].annotation)
    assert "ViewStateType" in str(signature["viewState"].annotation)
    assert "RelayoutType" in str(signature["relayoutData"].annotation)
    assert "ErrorType" in str(signature["errorData"].annotation)
    assert {"id", "lngLat", "anchor", "draggable", "className", "style", "data"} <= typing.get_type_hints(MarkerType).keys()
    assert {"cluster", "clusterOption", "markerOption"} == typing.get_type_hints(MarkerLayerOptionsType).keys()
    assert {"id", "type", "position", "layers", "imageType"} <= typing.get_type_hints(ControlType).keys()
    assert {"id", "type", "lngLat", "items", "trigger"} <= typing.get_type_hints(PopupType).keys()
    assert {"controlId", "imageType", "dataUrl", "timestamp"} == typing.get_type_hints(ExportDataType).keys()
    assert {"logoPosition", "logoVisible", "antialias", "stencil", "preserveDrawingBuffer"} <= typing.get_type_hints(
        SceneOptionsType
    ).keys()
    assert {"center", "zoom", "pitch", "rotation", "bounds"} <= typing.get_type_hints(ViewStateType).keys()
    source_fields = typing.get_type_hints(SourceOptionsType)
    assert {"parser", "transforms", "cluster", "clusterOptions", "autoRender"} == source_fields.keys()
    assert {"data", "options"} == typing.get_type_hints(SourceType).keys()
    assert {
        "type",
        "x",
        "y",
        "coordinates",
        "tileSize",
        "extent",
        "dataType",
        "wmtsOptions",
        "geojsonvtOptions",
        "getCustomData",
        "warp",
    } <= typing.get_type_hints(ParserType).keys()
    assert {"radius", "minZoom", "maxZoom", "field", "method"} <= typing.get_type_hints(ClusterOptionsType).keys()
    assert {"layer", "tileMatrixset", "format"} <= typing.get_type_hints(WMTSOptionsType).keys()
    assert {"maxZoom", "extent", "buffer", "generateId"} <= typing.get_type_hints(GeoJSONVTOptionsType).keys()
    assert {
        "event",
        "center",
        "zoom",
        "pitch",
        "rotation",
        "bounds",
        "size",
        "minZoom",
        "maxZoom",
        "mapType",
        "timestamp",
    } == typing.get_type_hints(RelayoutType).keys()
    assert {"phase", "name", "message", "timestamp"} == typing.get_type_hints(ErrorType).keys()


def test_l7_common_api_properties_are_localized():
    from docs.src.utils.i18n import component_api_description

    fallbacks = {
        "id": "Unique ID to identify this component in Dash callbacks.",
        "key": "A unique identifier for the component.",
        "style": "CSS style",
        "className": "className of the component",
    }
    for property_name, fallback in fallbacks.items():
        chinese = component_api_description("L7", property_name, fallback, "zh-cn")
        english = component_api_description("L7", property_name, fallback, "en-us")
        assert chinese != fallback
        assert english != fallback
