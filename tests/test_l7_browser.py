import base64
import json
import socket

import pytest
from dash import Dash, Input, Output, html, set_props
from dash.testing.composite import DashComposite
from flask import Response
from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def blue_regions(browser):
    return browser.driver.execute_async_script(
        """
        const done = arguments[arguments.length - 1];
        const image = new Image();
        image.onload = () => {
            const canvas = document.createElement('canvas');
            canvas.width = image.width; canvas.height = image.height;
            const context = canvas.getContext('2d');
            context.drawImage(image, 0, 0);
            const pixels = context.getImageData(0, 0, canvas.width, canvas.height).data;
            const mask = new Uint8Array(canvas.width * canvas.height);
            for (let i = 0; i < pixels.length; i += 4) {
                if (pixels[i + 2] > pixels[i] + 40 && pixels[i + 2] > pixels[i + 1] + 20) mask[i / 4] = 1;
            }
            let regions = 0;
            for (let i = 0; i < mask.length; i++) {
                if (!mask[i]) continue;
                const queue = [i]; mask[i] = 0;
                let area = 0;
                while (queue.length) {
                    const p = queue.pop(); area++;
                    const neighbors = [p - canvas.width, p + canvas.width];
                    if (p % canvas.width) neighbors.push(p - 1);
                    if (p % canvas.width < canvas.width - 1) neighbors.push(p + 1);
                    for (const q of neighbors) {
                        if (mask[q]) { mask[q] = 0; queue.push(q); }
                    }
                }
                if (area > 100) regions++;
            }
            done(regions);
        };
        image.onerror = () => done(0);
        image.src = 'data:image/png;base64,' + arguments[0];
        """,
        browser.find_element(".dac-l7").screenshot_as_base64,
    )


@pytest.fixture
def webgl_duo(request, dash_thread_server, tmp_path):
    class WebGLOptions(Options):
        def add_argument(self, argument):
            # Dash's default --disable-gpu prevents WebGL even with SwiftShader in recent Chrome.
            if argument != "--disable-gpu":
                super().add_argument(argument)

    options = WebGLOptions()
    options.add_argument("--enable-unsafe-swiftshader")
    options.add_argument("--use-gl=angle")
    options.add_argument("--use-angle=swiftshader")
    with DashComposite(
        server=dash_thread_server,
        browser="chrome",
        options=[options],
        remote=request.config.getoption("remote"),
        remote_url=request.config.getoption("remote_url"),
        headless=request.config.getoption("headless"),
        download_path=str(tmp_path),
    ) as browser:
        yield browser


def test_leaflet_initialization_and_controls_use_adapter_camera(webgl_duo):
    app = Dash(__name__)

    @app.server.get("/tiles/<subdomain>/<z>/<x>/<y>.png")
    def leaflet_tile(subdomain, z, x, y):
        return Response(
            base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
            ),
            mimetype="image/png",
        )

    app.layout = html.Div(
        [
            dac.L7(
                id="map",
                map={
                    "type": "Leaflet",
                    "center": [120.210792, 30.246026],
                    "zoom": 9,
                    "style": "/tiles/{s}/{z}/{x}/{y}.png",
                    "tileOptions": {
                        "subdomains": ["0", "1"],
                        "attribution": "Test map attribution",
                    },
                },
                style={"height": 360},
            ),
            html.Pre(id="viewport"),
            html.Pre(id="error"),
        ]
    )
    app.clientside_callback(
        "data => JSON.stringify(data)",
        Output("viewport", "children"),
        Input("map", "relayoutData"),
    )
    app.clientside_callback(
        "data => JSON.stringify(data)",
        Output("error", "children"),
        Input("map", "errorData"),
    )

    webgl_duo.start_server(app)
    webgl_duo.wait_for_element("#map canvas", timeout=40)
    webgl_duo.wait_for_element("#map .leaflet-tile-loaded", timeout=30)
    webgl_duo.wait_for_element("#map .l7-control-zoom", timeout=30)
    assert webgl_duo.driver.find_elements(By.CSS_SELECTOR, "#map .leaflet-control-zoom") == []
    tile_urls = [
        element.get_attribute("src")
        for element in webgl_duo.driver.find_elements(By.CSS_SELECTOR, "#map .leaflet-tile")
    ]
    assert tile_urls
    assert all("/tiles/0/" in url or "/tiles/1/" in url for url in tile_urls)
    assert "Test map attribution" in webgl_duo.find_element("#map .leaflet-control-attribution").text
    webgl_duo.wait_for_contains_text("#viewport", '"pitch":0', timeout=30)
    webgl_duo.wait_for_contains_text("#viewport", '"rotation":0', timeout=30)
    webgl_duo.wait_for_contains_text("#viewport", '"size":[', timeout=30)
    viewport = json.loads(webgl_duo.find_element("#viewport").text)
    assert len(viewport["size"]) == 2
    assert all(value > 0 for value in viewport["size"])
    assert webgl_duo.find_element("#error").get_attribute("textContent") in ("", "null")
    assert webgl_duo.get_logs() == []


def test_tianditu_sdk_failure_uses_dash_on_error_and_can_switch_map(webgl_duo):
    def handle_error(error):
        set_props(
            "errors",
            {
                "children": dac.Message(
                    content=str(error),
                    type="error",
                    duration=0,
                )
            },
        )

    app = Dash(__name__, on_error=handle_error)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """<script>
        window.tdtUnhandled = [];
        window.addEventListener('unhandledrejection', event => {
            window.tdtUnhandled.push(String(event.reason));
        });
        const append = document.head.appendChild.bind(document.head);
        document.head.appendChild = function(element) {
            if (element.tagName === 'SCRIPT' && element.src.includes('api.tianditu.gov.cn/api')) {
                setTimeout(() => element.onerror?.(new Event('error')), 0);
                return element;
            }
            return append(element);
        };
        </script>{%scripts%}""",
    )
    app.layout = dac.ConfigProvider(
        [
            html.Div(id="errors"),
            dac.L7(id="map", map={"type": "Tianditu", "token": "test-key"}),
            html.Button("Switch", id="switch"),
        ],
    )

    @app.callback(Input("map", "errorData"), prevent_initial_call=True)
    def report_map_error(error):
        if error:
            raise RuntimeError(error["message"])

    app.clientside_callback(
        "() => ({type:'Map',center:[120,30],zoom:10})",
        Output("map", "map"),
        Input("switch", "n_clicks"),
        prevent_initial_call=True,
    )
    webgl_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    webgl_duo.start_server(app, port=port)
    expected = "Tianditu SDK could not be loaded"
    WebDriverWait(webgl_duo.driver, 30).until(
        lambda driver: expected in driver.find_element(By.CSS_SELECTOR, ".ant-message").text
    )
    assert expected not in webgl_duo.driver.find_element(By.ID, "map").text
    assert webgl_duo.driver.execute_script("return window.tdtUnhandled") == []
    webgl_duo.find_element("#switch").click()
    WebDriverWait(webgl_duo.driver, 30).until(lambda driver: driver.find_elements(By.CSS_SELECTOR, ".l7-control-zoom"))
    assert webgl_duo.driver.execute_script("return window.tdtUnhandled") == []


def test_l7_tile_debug_layer_uses_native_source(webgl_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.L7(
                id="map",
                map={"type": "Map", "center": [0, 0], "zoom": 2},
                layers=[{"id": "tile-debug", "type": "tileDebug"}],
                controls=[],
            ),
            html.Pre(id="error"),
        ]
    )
    app.clientside_callback(
        "error => JSON.stringify(error)",
        Output("error", "children"),
        Input("map", "errorData"),
    )
    webgl_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    webgl_duo.start_server(app, port=port)
    webgl_duo.wait_for_element("#map canvas", timeout=40)
    WebDriverWait(webgl_duo.driver, 30).until(
        lambda driver: driver.execute_script("return document.querySelectorAll('#map canvas').length > 1")
    )
    assert webgl_duo.find_element("#error").get_attribute("textContent") in ("", "null")
    assert webgl_duo.get_logs() == []


def test_l7_standalone_render_interactions_updates_and_theme(webgl_duo, tmp_path):
    dash_duo = webgl_duo
    layer = {
        "id": "cities",
        "type": "point",
        "source": {
            "data": [{"lng": 0, "lat": 0, "name": "Origin", "amount": 1, "function": "business data"}],
            "options": {"parser": {"type": "json", "x": "lng", "y": "lat"}},
        },
        "shape": "circle",
        "size": 24,
        "color": {"field": "amount", "values": {"function": "l7Color"}},
        "select": True,
        "active": True,
    }
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """<script>
        window.dashAntdFunctions = {l7Color: (value, options, context) => {
            window.l7FunctionValue = value;
            window.l7FunctionLocale = context.locale;
            return context.token.colorPrimary;
        }};
    </script>{%scripts%}""",
    )
    app.layout = dac.ConfigProvider(
        [
            dac.L7(id="map", map={"type": "Map", "center": [0, 0], "zoom": 2}, layers=[layer], clear_on_unhover=True),
            html.Button("Update", id="update"),
            html.Button("Theme", id="theme"),
            html.Pre(id="state", style={"display": "none"}),
        ],
        id="provider",
        locale="en_US",
        theme={"token": {"fontFamily": "serif"}},
    )
    app.clientside_callback(
        "(click,hover,selected,viewport) => JSON.stringify({click,hover,selected,viewport})",
        Output("state", "children"),
        Input("map", "clickData"),
        Input("map", "hoverData"),
        Input("map", "selectedData"),
        Input("map", "relayoutData"),
    )
    updated = {**layer, "source": {**layer["source"], "data": [{"lng": 0, "lat": 0, "name": "Updated", "amount": 2}]}}
    app.clientside_callback(
        f"() => [{json.dumps(updated)}]", Output("map", "layers"), Input("update", "n_clicks"), prevent_initial_call=True
    )
    app.clientside_callback(
        '() => [{algorithm:"dark",token:{fontFamily:"cursive"}},"zh_CN"]',
        Output("provider", "theme"),
        Output("provider", "locale"),
        Input("theme", "n_clicks"),
        prevent_initial_call=True,
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.driver.set_window_size(1100, 800)
    dash_duo.start_server(app, port=port)
    try:
        dash_duo.wait_for_element("#map canvas", timeout=40)
    except TimeoutException:
        pytest.fail(f"L7 did not create a canvas: {dash_duo.find_element('#map').text}; {dash_duo.driver.get_log('browser')}")

    def state():
        return json.loads(dash_duo.find_element("#state").get_attribute("textContent") or "{}")

    def visible_point(driver):
        return blue_regions(dash_duo) == 1

    try:
        WebDriverWait(dash_duo.driver, 30).until(visible_point)
    except TimeoutException:
        dash_duo.driver.save_screenshot(str(tmp_path / "l7-render-failed.png"))
        pytest.fail(f"L7 point did not render: {dash_duo.get_logs()}")
    assert dash_duo.driver.find_elements(By.CSS_SELECTOR, ".l7-control-logo")
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element("#map")).click().perform()
    WebDriverWait(dash_duo.driver, 15).until(lambda _: state().get("click", {}).get("feature", {}).get("name") == "Origin")
    WebDriverWait(dash_duo.driver, 10).until(lambda _: len(state().get("selected", [])) == 1)
    assert state()["click"]["layerId"] == "cities"
    assert state()["click"]["targetType"] == "layer"
    assert state()["click"]["feature"]["function"] == "business data"
    assert dash_duo.driver.execute_script("return window.l7FunctionLocale").lower().startswith("en")
    assert state()["hover"]["feature"]["name"] == "Origin"
    assert state()["selected"][0]["feature"]["name"] == "Origin"
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element('[title="Fullscreen"]')).perform()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: state().get("hover") is None)
    # Separate clicks from the native map's double-click zoom gesture.
    first_click = state()["click"]["timestamp"]
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element("#theme")).perform()
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element("#map")).pause(0.6).click().perform()
    try:
        WebDriverWait(dash_duo.driver, 10).until(lambda _: state()["click"]["timestamp"] > first_click)
        WebDriverWait(dash_duo.driver, 10).until(lambda _: state().get("selected") == [])
    except TimeoutException:
        dash_duo.driver.save_screenshot(str(tmp_path / "l7-selection-failed.png"))
        pytest.fail(f"Selection did not toggle: {state()}, logs: {dash_duo.get_logs()}")
    dash_duo.find_element("#update").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: state().get("hover") is None)
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element("#map")).click().perform()
    WebDriverWait(dash_duo.driver, 15).until(lambda _: state().get("click", {}).get("feature", {}).get("name") == "Updated")
    assert dash_duo.driver.execute_script("return window.l7FunctionValue") == 2
    dash_duo.find_element('[title="Zoom in"]').click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: state().get("viewport", {}).get("zoom", 0) > 2)
    light_color = dash_duo.driver.execute_script(
        "return getComputedStyle(document.querySelector('#map .l7-button-control')).color"
    )
    dash_duo.find_element("#theme").click()
    dash_duo.wait_for_element('[title="放大"]')
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.execute_script(
            "return window.l7FunctionLocale === 'zh_CN' && "
            "getComputedStyle(document.querySelector('#map')).fontFamily === 'cursive'"
        )
    )
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.execute_script(
            "return getComputedStyle(document.querySelector('#map .l7-button-control')).color !== arguments[0]",
            light_color,
        )
    )
    assert dash_duo.driver.execute_script("""
        return [...document.querySelectorAll('#map .l7-button-control svg')].every(icon =>
            getComputedStyle(icon).fill === getComputedStyle(icon.closest('button')).color);
    """)
    for width in (1100, 390):
        dash_duo.driver.set_window_size(width, 800)
        WebDriverWait(dash_duo.driver, 15).until(visible_point)
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: driver.execute_script("""
            const root = document.querySelector('#map');
            return [...root.querySelectorAll('canvas')].every(canvas =>
                canvas.getBoundingClientRect().width <= root.clientWidth + 1)
                && document.documentElement.scrollWidth <= window.innerWidth;
        """)
        )
        dash_duo.driver.save_screenshot(str(tmp_path / f"l7-dark-{width}.png"))
    assert dash_duo.get_logs() == []


def test_l7_default_markers_render_and_update(webgl_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.L7(
                id="map",
                map={"type": "Map", "center": [121.44, 31.15], "zoom": 14},
                markers=[
                    {"id": "west", "lngLat": [121.435, 31.15], "data": {"name": "West"}},
                    {"id": "east", "lngLat": [121.445, 31.15], "data": {"name": "East"}},
                ],
                controls=[],
            ),
            html.Button("Update", id="update"),
            html.Button("Camera", id="camera"),
            html.Pre(id="state", style={"display": "none"}),
        ]
    )
    app.clientside_callback(
        "(click,viewport) => JSON.stringify({click,viewport})",
        Output("state", "children"),
        Input("map", "clickData"),
        Input("map", "relayoutData"),
    )
    app.clientside_callback(
        "() => [{id:'center',lngLat:[121.44,31.15]}]",
        Output("map", "markers"),
        Input("update", "n_clicks"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        "() => ({center:[121.44,31.16],zoom:13,pitch:20,rotation:5})",
        Output("map", "viewState"),
        Input("camera", "n_clicks"),
        prevent_initial_call=True,
    )
    webgl_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    webgl_duo.start_server(app, port=port)
    WebDriverWait(webgl_duo.driver, 30).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, "#map .l7-marker")) == 2)
    markers = webgl_duo.driver.find_elements(By.CSS_SELECTOR, "#map .l7-marker")
    assert all(marker.find_elements(By.CSS_SELECTOR, "svg") for marker in markers)
    markers[0].click()

    def state():
        return json.loads(webgl_duo.find_element("#state").get_attribute("textContent") or "{}")

    WebDriverWait(webgl_duo.driver, 10).until(lambda _: state().get("click", {}).get("markerId") == "west")
    assert state()["click"]["targetType"] == "marker"
    assert state()["click"]["data"] == {"name": "West"}
    webgl_duo.find_element("#update").click()
    WebDriverWait(webgl_duo.driver, 15).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, "#map .l7-marker")) == 1)
    webgl_duo.find_element("#camera").click()
    WebDriverWait(webgl_duo.driver, 15).until(lambda _: abs(state().get("viewport", {}).get("center", [0, 0])[1] - 31.16) < 0.001)
    assert {"bounds", "size", "minZoom", "maxZoom", "mapType", "timestamp"} <= state()["viewport"].keys()
    assert webgl_duo.get_logs() == []


def test_l7_unavailable_webgl_shows_error_instead_of_throwing(webgl_duo):
    dash_duo = webgl_duo
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """<script>
        const getContext = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function(type, ...args) {
            return type.startsWith('webgl') ? null : getContext.call(this, type, ...args);
        };
    </script>{%scripts%}""",
    )
    app.layout = dac.L7(labels={"error": "WebGL unavailable"})
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    try:
        dash_duo.wait_for_contains_text(".dac-l7", "WebGL unavailable", timeout=40)
    except TimeoutException:
        pytest.fail(f"Missing WebGL fallback: {dash_duo.get_logs()}")
    assert dash_duo.get_logs() == []
