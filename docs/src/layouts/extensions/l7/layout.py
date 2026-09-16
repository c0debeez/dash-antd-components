"""Focused examples for the declarative L7 container."""

from __future__ import annotations

from textwrap import dedent
from typing import cast

import dash_antd_components as dac
from dash_antd_components.L7 import LayerType, MapType

from ...spec import DemoSpec

BASE_MAP_LAYER = {
    "id": "base-map",
    "type": "raster",
    "source": {
        "data": ("https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}"),
        "options": {
            "parser": {
                "type": "rasterTile",
                "tileSize": 256,
                "minZoom": 2,
                "maxZoom": 18,
            }
        },
    },
}

CHINESE_MAP = {"type": "Map", "center": [120.4, 30.7], "zoom": 7}
US_BOUNDS = [[-125.0, 24.0], [-66.5, 49.5]]
BOSWASH_BOUNDS = [[-77.5, 38.5], [-70.5, 42.8]]
NYC_BOUNDS = [[-74.3, 40.45], [-73.65, 40.95]]
ENGLISH_MAP = {
    "type": "MapLibre",
    "style": "https://tiles.openfreemap.org/styles/liberty",
    "center": [-74.006, 40.7128],
    "zoom": 9,
    "minZoom": 3.5,
    "maxZoom": 18,
    "maxBounds": US_BOUNDS,
    "renderWorldCopies": False,
}

CITY_DATA = [
    {"name": "杭州", "lng": 120.2108, "lat": 30.246, "value": 28},
    {"name": "上海", "lng": 121.4737, "lat": 31.2305, "value": 36},
    {"name": "南京", "lng": 118.7969, "lat": 32.0603, "value": 22},
]

CITY_LAYER = {
    "id": "cities",
    "type": "point",
    "source": {
        "data": CITY_DATA,
        "options": {"parser": {"type": "json", "x": "lng", "y": "lat"}},
    },
    "shape": "circle",
    "size": {"field": "value", "values": [12, 28]},
    "color": "#1677ff",
    "active": True,
    "select": True,
    "style": {"opacity": 0.85, "stroke": "#fff", "strokeWidth": 2},
}

NYC_CITY_DATA = [
    {"name": "Manhattan", "lng": -74.006, "lat": 40.7128, "value": 36},
    {"name": "Brooklyn", "lng": -73.9442, "lat": 40.6782, "value": 31},
    {"name": "Queens", "lng": -73.7949, "lat": 40.7282, "value": 24},
]

NYC_CITY_LAYER = {
    **CITY_LAYER,
    "id": "new-york-boroughs",
    "source": {
        "data": NYC_CITY_DATA,
        "options": {"parser": {"type": "json", "x": "lng", "y": "lat"}},
    },
}

WEATHER_DATA = [
    {"lng": 120.210792, "lat": 30.246026, "temperature": 20, "name": "杭州"},
    {"lng": 121.473667, "lat": 31.230525, "temperature": 24, "name": "上海"},
    {"lng": 120.585294, "lat": 31.299758, "temperature": 31, "name": "苏州"},
    {"lng": 118.796624, "lat": 32.059344, "temperature": 25, "name": "南京"},
]

LINE_DATA = [
    {"line_name": "Route 1", "lnglat": [[120.05, 30.31], [120.12, 30.28], [120.2, 30.25], [120.31, 30.22]]},
    {"line_name": "Route 2", "lnglat": [[120.08, 30.18], [120.15, 30.21], [120.24, 30.27], [120.34, 30.3]]},
    {"line_name": "Route 3", "lnglat": [[120.1, 30.34], [120.17, 30.3], [120.25, 30.2], [120.3, 30.14]]},
]

HANGZHOU_DISTRICT_URL = "https://gw.alipayobjects.com/os/antfincdn/Y8eGLb9j9v/hangzhou-district.json"

HEATMAP_DATA = [
    {"lng": 121.469, "lat": 31.226, "t": 20},
    {"lng": 121.471, "lat": 31.229, "t": 100},
    {"lng": 121.474, "lat": 31.231, "t": 300},
    {"lng": 121.477, "lat": 31.234, "t": 600},
    {"lng": 121.481, "lat": 31.237, "t": 1000},
]

TEXT_DATA = [
    {"j": 122.45, "w": 30.7333, "t": 15.5, "text": "嵊泗 15.5"},
    {"j": 122.1, "w": 30.0333, "t": 15.4, "text": "定海 15.4"},
    {"j": 121.4333, "w": 31.2, "t": 14.6, "text": "徐家汇 14.6"},
    {"j": 121.3, "w": 30.2, "t": 14.4, "text": "慈溪 14.4"},
    {"j": 121.5, "w": 29.8, "t": 14.1, "text": "鄞县 14.1"},
    {"j": 121.6, "w": 32.0667, "t": 14.0, "text": "吕泗 14.0"},
    {"j": 121.45, "w": 31.4, "t": 13.8, "text": "宝山 13.8"},
    {"j": 120.8167, "w": 30.05, "t": 13.8, "text": "上虞 13.8"},
    {"j": 121.0, "w": 31.4, "t": 13.5, "text": "昆山 13.5"},
    {"j": 121.95, "w": 29.2, "t": 13.5, "text": "石浦 13.5"},
    {"j": 118.4167, "w": 31.3833, "t": 13.3, "text": "芜湖 13.3"},
    {"j": 119.0167, "w": 29.6167, "t": 13.3, "text": "淳安 13.3"},
    {"j": 119.65, "w": 29.1167, "t": 13.2, "text": "金华 13.2"},
    {"j": 119.5, "w": 31.4308, "t": 13.2, "text": "溧阳 13.2"},
    {"j": 120.4344, "w": 31.0797, "t": 13.1, "text": "东山 13.1"},
    {"j": 120.1667, "w": 30.2333, "t": 13.1, "text": "杭州 13.1"},
    {"j": 121.1167, "w": 30.65, "t": 13.1, "text": "平湖 13.1"},
]

NYC_WEATHER_DATA = [
    {"lng": -74.006, "lat": 40.7128, "temperature": 22, "name": "Manhattan"},
    {"lng": -73.9442, "lat": 40.6782, "temperature": 25, "name": "Brooklyn"},
    {"lng": -73.7949, "lat": 40.7282, "temperature": 28, "name": "Queens"},
    {"lng": -74.1502, "lat": 40.5795, "temperature": 20, "name": "Staten Island"},
]

NYC_LINE_DATA = [
    {
        "line_name": "Hudson Line",
        "lnglat": [[-74.014, 40.704], [-74.011, 40.735], [-73.997, 40.768], [-73.968, 40.804]],
    },
    {
        "line_name": "East River Line",
        "lnglat": [[-74.006, 40.712], [-73.985, 40.735], [-73.96, 40.758], [-73.93, 40.78]],
    },
    {
        "line_name": "Brooklyn Line",
        "lnglat": [[-74.01, 40.704], [-73.985, 40.69], [-73.956, 40.68], [-73.925, 40.67]],
    },
]

NYC_POLYGON_DATA = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {"adcode": "Manhattan", "name": "Manhattan"},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[-74.02, 40.7], [-73.975, 40.705], [-73.93, 40.88], [-73.97, 40.87], [-74.02, 40.7]]],
            },
        },
        {
            "type": "Feature",
            "properties": {"adcode": "Brooklyn", "name": "Brooklyn"},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[-74.04, 40.7], [-73.98, 40.74], [-73.85, 40.65], [-73.95, 40.57], [-74.04, 40.7]]],
            },
        },
        {
            "type": "Feature",
            "properties": {"adcode": "Queens", "name": "Queens"},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[-73.96, 40.74], [-73.7, 40.8], [-73.7, 40.56], [-73.86, 40.65], [-73.96, 40.74]]],
            },
        },
    ],
}

NYC_HEATMAP_DATA = [
    {"lng": -74.012, "lat": 40.706, "t": 20},
    {"lng": -74.002, "lat": 40.72, "t": 100},
    {"lng": -73.99, "lat": 40.735, "t": 300},
    {"lng": -73.976, "lat": 40.752, "t": 600},
    {"lng": -73.965, "lat": 40.77, "t": 1000},
]

NYC_TEXT_DATA = [
    {"j": -74.006, "w": 40.7128, "t": 22, "text": "Lower Manhattan 22"},
    {"j": -73.9855, "w": 40.758, "t": 24, "text": "Times Square 24"},
    {"j": -73.9654, "w": 40.7829, "t": 20, "text": "Central Park 20"},
    {"j": -73.9442, "w": 40.6782, "t": 25, "text": "Brooklyn 25"},
    {"j": -73.7949, "w": 40.7282, "t": 28, "text": "Queens 28"},
]

BASE_LAYER_CASES = {
    "point": {
        "id": "base-layer-point",
        "type": "point",
        "options": {"autoFit": True},
        "source": {"data": WEATHER_DATA, "options": {"parser": {"type": "json", "x": "lng", "y": "lat"}}},
        "shape": "circle",
        "size": {"field": "temperature", "values": [12, 30]},
        "color": {"field": "temperature", "values": ["#0f9960", "#33a02c", "#377eb8"]},
        "active": True,
        "style": {"opacity": 0.8},
    },
    "line": {
        "id": "base-layer-line",
        "type": "line",
        "options": {"autoFit": True},
        "source": {"data": LINE_DATA, "options": {"parser": {"type": "json", "coordinates": "lnglat"}}},
        "shape": "line",
        "size": 1.5,
        "color": {"field": "line_name", "values": ["#5B8FF9", "#5CCEA1", "#5D7092"]},
        "active": {"color": "#FFF684"},
        "style": {"opacity": 0.8, "lineType": "solid"},
    },
    "polygon": {
        "id": "base-layer-polygon",
        "type": "polygon",
        "options": {"autoFit": True},
        "source": {"data": HANGZHOU_DISTRICT_URL, "options": {"parser": {"type": "geojson"}}},
        "shape": "fill",
        "color": {"field": "adcode", "values": ["#0f9960", "#33a02c", "#477eb8"]},
        "active": True,
        "style": {"opacity": 0.6},
    },
    "heatmap": {
        "id": "base-layer-heatmap",
        "type": "heatmap",
        "options": {"autoFit": True},
        "source": {"data": HEATMAP_DATA, "options": {"parser": {"type": "json", "x": "lng", "y": "lat"}}},
        "shape": "heatmap",
        "size": {"field": "t", "values": [0, 1]},
        "style": {
            "intensity": 3,
            "radius": 20,
            "opacity": 1,
            "rampColors": {
                "colors": ["#FF4818", "#F7B74A", "#FFF598", "#F27DEB", "#8C1EB2", "#421EB2"],
                "positions": [0, 0.2, 0.4, 0.6, 0.8, 1],
            },
        },
    },
    "text": {
        "id": "base-layer-text",
        "type": "point",
        "options": {"autoFit": True},
        "source": {"data": TEXT_DATA, "options": {"parser": {"type": "json", "x": "j", "y": "w"}}},
        "shape": {"field": "text", "values": "text"},
        "size": 18,
        "color": {
            "field": "t",
            "values": [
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
            ],
        },
        "style": {
            "opacity": 1,
            "fontSize": 18,
            "stroke": "#fff",
            "strokeWidth": 2,
            "textAllowOverlap": False,
            "padding": [10, 10],
        },
    },
    "image": {
        "id": "base-layer-image",
        "type": "image",
        "options": {"autoFit": True},
        "source": {
            "data": "https://gw.alipayobjects.com/zos/rmsportal/FnHFeFklTzKDdUESRNDv.jpg",
            "options": {
                "parser": {
                    "type": "image",
                    "extent": [121.168, 30.2828, 121.384, 30.4219],
                }
            },
        },
        "style": {"opacity": 0.8},
    },
    "raster": {
        "id": "base-layer-raster",
        "type": "raster",
        "options": {"autoFit": True},
        "source": {
            "data": [0, 80, 160, 320, 480, 720, 960, 1200, 1500, 1800, 2200, 2800, 3600, 4800, 6400, 8000],
            "options": {
                "parser": {
                    "type": "raster",
                    "width": 4,
                    "height": 4,
                    "min": 0,
                    "max": 80,
                    "extent": [118.2, 29.0, 122.5, 33.0],
                }
            },
        },
        "style": {
            "opacity": 0.8,
            "domain": [0, 2000],
            "rampColors": {
                "colors": ["#206C7C", "#2EA9A1", "#91EABC", "#FFF598", "#F7B74A", "#FF4818"],
                "positions": [0, 0.2, 0.4, 0.6, 0.8, 1],
            },
        },
    },
    "rasterTile": {
        "id": "base-layer-raster-tile",
        "type": "raster",
        "source": {
            "data": "https://webst0{1-4}.is.autonavi.com/appmaptile?style=6&x={x}&y={y}&z={z}",
            "options": {"parser": {"type": "rasterTile", "tileSize": 256, "zoomOffset": 0}},
        },
        "visible": True,
        "style": {},
    },
}

BASE_LAYER_VIEW_STATES = {
    "point": {"bounds": [[118.2, 29.7], [122, 32.3]], "fitBoundsOptions": {"padding": 36}},
    "line": {"center": [120.2, 30.25], "zoom": 10},
    "polygon": {"bounds": [[119.7, 29.9], [120.55, 30.55]], "fitBoundsOptions": {"padding": 36}},
    "heatmap": {"center": [121.475, 31.231], "zoom": 14},
    "text": {"bounds": [[118.2, 29.0], [122.5, 32.2]], "fitBoundsOptions": {"padding": 36}},
    "image": {"bounds": [[121.168, 30.2828], [121.384, 30.4219]], "fitBoundsOptions": {"padding": 36}},
    "raster": {
        "bounds": [[118.2, 29.0], [122.5, 33.0]],
        "fitBoundsOptions": {"padding": 36},
    },
    "rasterTile": {"center": [120.210792, 30.246026], "zoom": 9},
}

ENGLISH_BASE_LAYER_CASES = {
    "point": {
        **BASE_LAYER_CASES["point"],
        "source": {
            "data": NYC_WEATHER_DATA,
            "options": {"parser": {"type": "json", "x": "lng", "y": "lat"}},
        },
    },
    "line": {
        **BASE_LAYER_CASES["line"],
        "source": {
            "data": NYC_LINE_DATA,
            "options": {"parser": {"type": "json", "coordinates": "lnglat"}},
        },
    },
    "polygon": {
        **BASE_LAYER_CASES["polygon"],
        "source": {"data": NYC_POLYGON_DATA, "options": {"parser": {"type": "geojson"}}},
    },
    "heatmap": {
        **BASE_LAYER_CASES["heatmap"],
        "source": {
            "data": NYC_HEATMAP_DATA,
            "options": {"parser": {"type": "json", "x": "lng", "y": "lat"}},
        },
    },
    "text": {
        **BASE_LAYER_CASES["text"],
        "source": {
            "data": NYC_TEXT_DATA,
            "options": {"parser": {"type": "json", "x": "j", "y": "w"}},
        },
    },
    "image": {
        **BASE_LAYER_CASES["image"],
        "source": {
            "data": "https://tiles.openfreemap.org/natural_earth/ne2sr/6/18/24.png",
            "options": {
                "parser": {
                    "type": "image",
                    "extent": [-78.75, 36.597889, -73.125, 40.979898],
                }
            },
        },
    },
    "raster": {
        **BASE_LAYER_CASES["raster"],
        "source": {
            **BASE_LAYER_CASES["raster"]["source"],
            "options": {
                "parser": {
                    "type": "raster",
                    "width": 4,
                    "height": 4,
                    "min": 0,
                    "max": 80,
                    "extent": [-74.3, 40.45, -73.65, 40.95],
                }
            },
        },
    },
    "rasterTile": {
        **BASE_LAYER_CASES["rasterTile"],
        "source": {
            "data": "https://tiles.openfreemap.org/natural_earth/ne2sr/{z}/{x}/{y}.png",
            "options": {"parser": {"type": "rasterTile", "tileSize": 256, "minZoom": 0, "maxZoom": 6, "zoomOffset": 0}},
        },
    },
}

ENGLISH_BASE_LAYER_VIEW_STATES = {
    "point": {"bounds": NYC_BOUNDS, "fitBoundsOptions": {"padding": 36}},
    "line": {"center": [-73.98, 40.73], "zoom": 10},
    "polygon": {"bounds": NYC_BOUNDS, "fitBoundsOptions": {"padding": 36}},
    "heatmap": {"center": [-73.985, 40.74], "zoom": 12},
    "text": {"bounds": NYC_BOUNDS, "fitBoundsOptions": {"padding": 36}},
    "image": {"bounds": [[-78.75, 36.597889], [-73.125, 40.979898]], "fitBoundsOptions": {"padding": 36}},
    "raster": {"bounds": NYC_BOUNDS, "fitBoundsOptions": {"padding": 36}},
    "rasterTile": {"center": [-74.006, 40.7128], "zoom": 6},
}

MAP_CONFIG_SNIPPETS = {
    "map": dedent(
        """
        import dash_antd_components as dac

        map_view = dac.L7(
            map={"type": "Map", "center": [120.210792, 30.246026], "zoom": 9},
            layers=[
                {
                    "id": "base-map",
                    "type": "raster",
                    "source": {
                        "data": "https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}",
                        "options": {"parser": {"type": "rasterTile", "tileSize": 256}},
                    },
                }
            ],
            style={"height": 420},
        )
        """
    ).strip(),
    "gaode": dedent(
        """
        import os
        import dash_antd_components as dac

        map_view = dac.L7(
            map={
                "type": "Gaode",
                "token": os.getenv("AMAP_TOKEN"),
                "center": [120.210792, 30.246026],
                "zoom": 9,
            },
            style={"height": 420},
        )
        """
    ).strip(),
    "baidu": dedent(
        """
        import os
        import dash_antd_components as dac

        map_view = dac.L7(
            map={
                "type": "Baidu",
                "token": os.getenv("BAIDU_TOKEN"),
                "center": [116.404, 39.915],
                "zoom": 10,
            },
            style={"height": 420},
        )
        """
    ).strip(),
    "tencent": dedent(
        """
        import os
        import dash_antd_components as dac

        map_view = dac.L7(
            map={
                "type": "Tencent",
                "token": os.getenv("TENCENT_TOKEN"),
                "style": "style1",
                "center": [121.4737, 31.2305],
                "zoom": 10,
            },
            style={"height": 420},
        )
        """
    ).strip(),
    "mapbox": dedent(
        """
        import os
        import dash_antd_components as dac

        map_view = dac.L7(
            map={
                "type": "Mapbox",
                "token": os.getenv("MAPBOX_TOKEN"),
                "style": "mapbox://styles/mapbox/streets-v12",
                "center": [-74.006, 40.7128],
                "zoom": 9,
            },
            style={"height": 420},
        )
        """
    ).strip(),
    "maplibre": dedent(
        """
        import os
        import dash_antd_components as dac

        maptiler_key = os.getenv("MAPLIBRE_TOKEN", "")

        map_view = dac.L7(
            map={
                "type": "MapLibre",
                "style": f"https://api.maptiler.com/maps/streets/style.json?key={maptiler_key}",
                "zoom": 10,
                "minZoom": 0,
                "maxZoom": 18,
            },
            style={"height": 420},
        )
        """
    ).strip(),
    "leaflet": dedent(
        """
        import os
        import dash_antd_components as dac

        tianditu_token = os.getenv("TIANDITU_TOKEN", "")

        map_view = dac.L7(
            map={
                "type": "Leaflet",
                "pitch": 0,
                "center": [112, 37.8],
                "zoom": 3,
                "minZoom": 1,
                "style": (
                    "https://t{s}.tianditu.gov.cn/vec_w/wmts?"
                    "SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=vec&"
                    "STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&"
                    "TILECOL={x}&TILEROW={y}&TILEMATRIX={z}"
                    f"&tk={tianditu_token}"
                ),
                "tileOptions": {
                    "subdomains": ["0", "1", "2", "3", "4", "5", "6", "7"],
                    "attribution": (
                        '&copy; <a href="http://lbs.tianditu.gov.cn/home.html">'
                        "天地图 GS(2022)3124号 - 甲测资字1100471</a>"
                    ),
                },
            },
            style={"height": 420},
        )
        """
    ).strip(),
    "tianditu": dedent(
        """
        import os
        import dash_antd_components as dac

        map_view = dac.L7(
            map={
                "type": "Tianditu",
                "token": os.getenv("TIANDITU_TOKEN"),
                "center": [120.0, 30.0],
                "zoom": 10,
            },
            style={"height": 420},
        )
        """
    ).strip(),
}

MAP_CONFIG_OPTIONS = [
    {"label": "默认地图", "value": "map", "style": {"whiteSpace": "nowrap"}},
    {"label": "高德地图", "value": "gaode", "style": {"whiteSpace": "nowrap"}},
    {"label": "百度地图", "value": "baidu", "style": {"whiteSpace": "nowrap"}},
    {"label": "腾讯地图", "value": "tencent", "style": {"whiteSpace": "nowrap"}},
    {"label": "Mapbox", "value": "mapbox", "style": {"whiteSpace": "nowrap"}},
    {"label": "MapLibre", "value": "maplibre", "style": {"whiteSpace": "nowrap"}},
    {"label": "Leaflet", "value": "leaflet", "style": {"whiteSpace": "nowrap"}},
    {"label": "天地图", "value": "tianditu", "style": {"whiteSpace": "nowrap"}},
]

MAP_PREVIEW_CONFIGS = {
    "map": {"type": "Map", "center": [120.210792, 30.246026], "zoom": 9},
    "gaode": {
        "type": "Gaode",
        "center": [120.210792, 30.246026],
        "zoom": 9,
    },
    "baidu": {"type": "Baidu", "center": [116.404, 39.915], "zoom": 10},
    "tencent": {
        "type": "Tencent",
        "style": "style1",
        "center": [121.4737, 31.2305],
        "zoom": 10,
    },
    "mapbox": {
        "type": "Mapbox",
        "style": "mapbox://styles/mapbox/streets-v12",
        "center": [-74.006, 40.7128],
        "zoom": 9,
    },
    "maplibre": {
        "type": "MapLibre",
        "center": [-74.006, 40.7128],
        "zoom": 10,
        "minZoom": 0,
        "maxZoom": 18,
    },
    "leaflet": {
        "type": "Leaflet",
        "pitch": 0,
        "center": [112, 37.8],
        "zoom": 3,
        "minZoom": 1,
        "tileOptions": {
            "subdomains": ["0", "1", "2", "3", "4", "5", "6", "7"],
            "attribution": (
                '&copy; <a href="http://lbs.tianditu.gov.cn/home.html">天地图 GS(2022)3124号 - 甲测资字1100471</a>'
            ),
        },
    },
    "tianditu": {"type": "Tianditu", "center": [120.0, 30.0], "zoom": 10},
}

MAP_TOKEN_PROVIDERS = {"gaode", "baidu", "tencent", "mapbox", "maplibre", "leaflet", "tianditu"}
MAPTILER_STYLE_URL = "https://api.maptiler.com/maps/streets/style.json"
TIANDITU_VECTOR_TILE_URL = (
    "https://t{s}.tianditu.gov.cn/cva_w/wmts?"
    "SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=cva&"
    "STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&"
    "TILECOL={x}&TILEROW={y}&TILEMATRIX={z}"
)


def map_token_input_state(value, locale="zh-cn"):
    selected = value if value in MAP_PREVIEW_CONFIGS else "map"
    requires_token = selected in MAP_TOKEN_PROVIDERS
    if locale == "en-us":
        placeholder = "Enter the selected map provider token" if requires_token else "No token is required"
    else:
        placeholder = "输入所选地图服务的 Token" if requires_token else "当前底图无需 Token"
    return not requires_token, placeholder


def build_l7_map_preview(value, token=None, locale="zh-cn"):
    selected = value if value in MAP_PREVIEW_CONFIGS else "map"
    normalized_token = token.strip() if isinstance(token, str) else ""
    if selected in MAP_TOKEN_PROVIDERS and not normalized_token:
        title = "Token required" if locale == "en-us" else "请输入 Token"
        description = (
            "Enter the selected map provider token above to load the preview."
            if locale == "en-us"
            else "请在上方输入所选地图服务的 Token 后加载预览。"
        )
        return dac.Flex(
            dac.Alert(title=title, description=description, type="info", showIcon=True),
            align="center",
            justify="center",
            style={"height": 420, "width": "100%"},
        )

    map_config = {**MAP_PREVIEW_CONFIGS[selected]}
    if selected == "maplibre":
        map_config["style"] = f"{MAPTILER_STYLE_URL}?key={normalized_token}"
    elif selected == "leaflet":
        map_config["style"] = f"{TIANDITU_VECTOR_TILE_URL}&tk={normalized_token}"
    elif selected in MAP_TOKEN_PROVIDERS and normalized_token:
        map_config["token"] = normalized_token
    return dac.L7(
        id="l7-map-config-map",
        key=f"l7-map-config-map-{selected}",
        map=cast(MapType, map_config),
        layers=cast(list[LayerType], [BASE_MAP_LAYER] if selected == "map" else []),
        controls=["zoom", "scale", "fullscreen"],
        options={"antialias": False},
        style={"height": 420, "width": "100%"},
    )


def base_layers():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="l7-base-layer-control",
                options=[
                    {"label": "点图层", "value": "point"},
                    {"label": "线图层", "value": "line"},
                    {"label": "面图层", "value": "polygon"},
                    {"label": "热力图层", "value": "heatmap"},
                    {"label": "文本图层", "value": "text"},
                    {"label": "图片图层", "value": "image"},
                    {"label": "栅格图层", "value": "raster"},
                    {"label": "图片栅格瓦片", "value": "rasterTile"},
                ],
                value="point",
                optionType="button",
                buttonStyle="solid",
            ),
            dac.L7(
                id="l7-base-layer-map",
                map=cast(MapType, CHINESE_MAP),
                layers=cast(list[LayerType], [BASE_MAP_LAYER, BASE_LAYER_CASES["point"]]),
                options={"antialias": False},
                controls=["zoom", "scale", "fullscreen"],
                style={"height": 460, "width": "100%"},
            ),
        ],
        vertical=True,
        gap="middle",
    )


BASE_LAYER_CALLBACK = """@app.callback(
    Output("l7-base-layer-map", "layers"),
    Output("l7-base-layer-map", "viewState"),
    Input("l7-base-layer-control", "value"),
)
def update_l7_base_layer(value):
    return [BASE_MAP_LAYER, BASE_LAYER_CASES[value]], BASE_LAYER_VIEW_STATES[value]
"""


def configured_map():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="l7-map-config-selector",
                value="map",
                options=MAP_CONFIG_OPTIONS,
                optionType="button",
                buttonStyle="solid",
                style={"width": "100%", "overflowX": "auto", "whiteSpace": "nowrap", "paddingBottom": 4},
            ),
            dac.PasswordInput(
                id="l7-map-config-token",
                prefix="Token",
                placeholder="当前底图无需 Token",
                allowClear=True,
                disabled=True,
                debounce=500,
                style={"maxWidth": 520},
            ),
            dac.Flex(
                build_l7_map_preview("map"),
                id="l7-map-config-preview",
                vertical=True,
                style={"width": "100%"},
            ),
            dac.Prism(
                MAP_CONFIG_SNIPPETS["map"],
                id="l7-map-config-code",
                language="python",
                theme="system",
                copyable=True,
                showLineNumbers=True,
                className="m-0 overflow-auto",
            ),
        ],
        vertical=True,
        gap="middle",
    )


MAP_CONFIG_CALLBACK = """@app.callback(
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
    disabled, placeholder = map_token_input_state(value, locale)
    return (
        MAP_CONFIG_SNIPPETS.get(value, MAP_CONFIG_SNIPPETS["map"]),
        build_l7_map_preview(value, preview_token, locale),
        disabled,
        placeholder,
        "" if reset_token else no_update,
    )
"""


def scene_control():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("定位杭州", id="l7-focus-hangzhou", type="primary"),
                    dac.Button("查看长三角", id="l7-focus-region"),
                ],
                wrap=True,
            ),
            dac.L7(
                id="l7-scene-control",
                map=cast(MapType, CHINESE_MAP),
                layers=cast(list[LayerType], [BASE_MAP_LAYER, CITY_LAYER]),
                options={"antialias": False},
                style={"height": 420, "width": "100%"},
            ),
        ],
        vertical=True,
        gap="middle",
    )


SCENE_CONTROL_CALLBACK = """@app.callback(
    Output("l7-scene-control", "viewState"),
    Input("l7-focus-hangzhou", "n_clicks"),
    Input("l7-focus-region", "n_clicks"),
    State("usage-locale", "data"),
    prevent_initial_call=True,
)
def update_l7_view(_, __, locale):
    if locale == "en-us":
        if ctx.triggered_id == "l7-focus-hangzhou":
            return {"center": [-74.006, 40.7128], "zoom": 11}
        return {"bounds": [[-77.5, 38.5], [-70.5, 42.8]], "fitBoundsOptions": {"padding": 32}}
    if ctx.triggered_id == "l7-focus-hangzhou":
        return {"center": [120.2108, 30.246], "zoom": 11}
    return {"bounds": [[118.3, 29.6], [122.2, 32.5]], "fitBoundsOptions": {"padding": 32}}
"""


def events():
    return dac.Flex(
        [
            dac.L7(
                id="l7-events-map",
                map=cast(MapType, CHINESE_MAP),
                layers=cast(list[LayerType], [BASE_MAP_LAYER, CITY_LAYER]),
                options={"antialias": False},
                clear_on_unhover=True,
                style={"height": 420, "width": "100%"},
            ),
            dac.Prism(
                "点击或悬停城市数据点",
                id="l7-events-output",
                language="json",
                theme="system",
                className="m-0 overflow-auto",
            ),
        ],
        vertical=True,
        gap="middle",
    )


EVENT_CALLBACK = """@app.callback(
    Output("l7-events-output", "code"),
    Input("l7-events-map", "clickData"),
    Input("l7-events-map", "hoverData"),
    Input("l7-events-map", "relayoutData"),
)
def show_l7_event(click_data, hover_data, relayout_data):
    values = {"clickData": click_data, "hoverData": hover_data, "relayoutData": relayout_data}
    prop = ctx.triggered[0]["prop_id"].rsplit(".", 1)[-1] if ctx.triggered else "relayoutData"
    return json.dumps({prop: values[prop]}, ensure_ascii=False, indent=2, default=str)
"""


DEMOS = (
    DemoSpec(
        "l7-configured-map",
        "l7",
        "通过配置生成地图",
        "通过 map、layers 和 controls 声明地图、图层与控件。",
        configured_map,
        wide=True,
        python_preamble="from dash import Input, Output, ctx, no_update",
        python_callback=MAP_CONFIG_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "l7-scene-control",
        "l7",
        "通过回调控制地图",
        "按钮触发 Dash 回调更新 viewState，以定位城市或调整地图可视范围。",
        scene_control,
        wide=True,
        python_preamble="from dash import Input, Output, State, ctx",
        python_callback=SCENE_CONTROL_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "l7-events",
        "l7",
        "事件监听",
        "点击、悬停和地图视口变化通过只读属性进入 Dash 回调。",
        events,
        wide=True,
        python_preamble="import json\nfrom dash import Input, Output, ctx",
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "l7-base-layers",
        "l7",
        "基础图层",
        "切换查看点、线、面、热力、文本、图片、数值栅格和图片栅格瓦片。",
        base_layers,
        wide=True,
        python_preamble="from dash import Input, Output",
        python_callback=BASE_LAYER_CALLBACK,
        source="dash",
    ),
)
