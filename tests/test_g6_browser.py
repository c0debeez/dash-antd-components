import json
import socket

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


@pytest.mark.parametrize("callback_style", [False, True])
def test_g6_provider_font_defaults_preserve_explicit_styles(dash_duo, callback_style):
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """<script>
        window.textPaints = {};
        const fillText = CanvasRenderingContext2D.prototype.fillText;
        CanvasRenderingContext2D.prototype.fillText = function(text, ...args) {
            window.textPaints[text] = {font:this.font, fill:this.fillStyle};
            return fillText.call(this, text, ...args);
        };
        window.dashAntdFunctions = {providerNodeStyle: () => ({size:32})};
    </script>{%scripts%}""",
    )
    app.layout = dac.ConfigProvider(
        [
            dac.G6(
                id="graph",
                data={
                    "nodes": [
                        {"id": "a", "data": {"label": "Default"}, "style": {"x": 120, "y": 100}},
                        {
                            "id": "b",
                            "data": {"label": "Explicit"},
                            "style": {"x": 320, "y": 100, "labelFontFamily": "monospace", "labelFill": "#ff0000"},
                        },
                    ]
                },
                options={"autoFit": False, "node": {"style": {"function": "providerNodeStyle"} if callback_style else {}}},
                style={"height": 300},
            ),
            html.Button("Switch", id="switch"),
        ],
        id="provider",
        theme={"token": {"fontFamily": "serif"}},
    )
    app.clientside_callback(
        '() => ({algorithm:"dark",token:{fontFamily:"cursive"}})',
        Output("provider", "theme"),
        Input("switch", "n_clicks"),
        prevent_initial_call=True,
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    for font in ("serif", "cursive"):
        WebDriverWait(dash_duo.driver, 30).until(
            lambda driver, expected=font: driver.execute_script(
                "return (window.textPaints.Default?.font || '').includes(arguments[0])", expected
            )
        )
        painted = dash_duo.driver.execute_script("return window.textPaints.Explicit")
        assert "monospace" in painted["font"]
        assert painted["fill"] == "#ff0000"
        if font == "serif":
            dash_duo.find_element("#switch").click()
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize(
    ("case_name", "graph_theme"),
    [
        *[("cause-fishbone", value) for value in [None, "light", "dark", False, {"function": "chooseTheme"}]],
        ("subgraph", None),
        ("subgraph", "light"),
    ],
)
def test_g6_theme_precedence_and_localized_labels(dash_duo, case_name, graph_theme, tmp_path):
    from docs.src.layouts.extensions.g6.layout import scenario_case, tree_case
    from docs.src.utils.g6 import localize_g6_data

    data, options = scenario_case(case_name) if case_name == "subgraph" else tree_case(case_name)
    label = "子节点1" if case_name == "subgraph" else "品牌销量"
    if graph_theme is not None:
        options["theme"] = graph_theme
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """<script>
        window.paints = {};
        window.dashAntdFunctions = {chooseTheme: prev => {window.previousTheme = prev; return 'dark';}};
        const paint = CanvasRenderingContext2D.prototype.fillText;
        CanvasRenderingContext2D.prototype.fillText = function(text, ...args) {
            window.paints[text] = this.fillStyle;
            return paint.call(this, text, ...args);
        };
        </script>{%scripts%}""",
    )
    app.layout = dac.ConfigProvider(
        [
            dac.G6(id="graph", data=localize_g6_data(data), options=options, style={"height": 560}),
            html.Button("Switch", id="switch-theme"),
        ],
        id="provider",
        theme={"algorithm": "dark"},
    )
    app.clientside_callback(
        "() => ({algorithm:'default'})", Output("provider", "theme"), Input("switch-theme", "n_clicks"), prevent_initial_call=True
    )
    dash_duo.driver.set_window_size(1200, 900)
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    for provider_dark in [True, False]:
        WebDriverWait(dash_duo.driver, 30).until(lambda d: d.execute_script("return !!window.paints[arguments[0]]", label))
        rgb = dash_duo.driver.execute_script(
            """
            const ctx = document.createElement('canvas').getContext('2d');
            ctx.fillStyle = window.paints[arguments[0]]; ctx.fillRect(0,0,1,1);
            return Array.from(ctx.getImageData(0,0,1,1).data).slice(0,3);
        """,
            label,
        )
        dark = graph_theme == "dark" or isinstance(graph_theme, dict) or (graph_theme in (None, False) and provider_dark)
        assert (sum(rgb) > 500) == dark, (graph_theme, provider_dark, rgb)
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver, expected_dark=dark: driver.execute_script(
                """
            const canvas = document.querySelector('#graph canvas');
            const pixel = canvas.getContext('2d').getImageData(2, 2, 1, 1).data;
            return pixel[3] === 255 && ((pixel[0] + pixel[1] + pixel[2] < 384) === arguments[0]);
        """,
                expected_dark,
            )
        )
        dash_duo.driver.save_screenshot(str(tmp_path / f"g6-{case_name}-{'dark' if provider_dark else 'light'}-page.png"))
        if provider_dark:
            dash_duo.driver.save_screenshot(str(tmp_path / f"g6-{case_name}-dark.png"))
            if graph_theme in (None, False):
                dash_duo.driver.execute_script("window.paints = {}")
            dash_duo.find_element("#switch-theme").click()
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize(
    ("case_kind", "case_name"),
    [
        *[("scenario", name) for name in ("fund-flow", "organization", "diagnosis", "subgraph", "snake")],
        *[
            ("tree", name)
            for name in (
                "indented",
                "mindmap",
                "decision-fishbone",
                "cause-fishbone",
                "radial-dendrogram",
                "radial-compact",
            )
        ],
    ],
)
def test_g6_gallery_cases_render_without_runtime_errors(dash_duo, tmp_path, case_kind, case_name):
    from docs.src.layouts.extensions.g6.layout import RADIAL_TREE_JS, scenario_case, tree_case

    data, options = (scenario_case if case_kind == "scenario" else tree_case)(case_name)
    app = Dash(__name__)
    app.index_string = app.index_string.replace("{%scripts%}", f"<script>{RADIAL_TREE_JS}</script>{{%scripts%}}")
    dash_duo.driver.set_window_size(1200, 900)
    app.layout = dac.ConfigProvider(
        [
            dac.G6(id="graph", data=data, options=options, style={"height": 560}),
            html.Pre(id="layout-data", style={"display": "none"}),
        ]
    )
    app.clientside_callback(
        "value => JSON.stringify(value)",
        Output("layout-data", "children"),
        Input("graph", "relayoutData"),
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#graph canvas", timeout=40)
    browser_errors = []

    def rendered_or_failed(driver):
        browser_errors.extend(entry for entry in driver.get_log("browser") if entry["level"] == "SEVERE")
        return browser_errors or bool(driver.find_element(By.ID, "layout-data").get_attribute("textContent"))

    WebDriverWait(dash_duo.driver, 20).until(rendered_or_failed)
    assert browser_errors == [], "\n".join(entry["message"] for entry in browser_errors)
    if case_name == "cause-fishbone":
        rendered = json.loads(dash_duo.find_element("#layout-data").get_attribute("textContent"))
        nodes = rendered["nodes"]
        root = next(node for node in nodes if node["depth"] == 0)
        assert all(root["style"]["x"] > node["style"]["x"] for node in nodes if node["depth"] == 1)
        colors = dash_duo.driver.execute_script("""
            const colors = [[23,131,255], [240,143,86], [213,128,255], [0,201,201], [120,99,255], [219,157,13]];
            const counts = colors.map(() => 0);
            for (const canvas of document.querySelectorAll('#graph canvas')) {
                const pixels = canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
                for (let i=0; i<pixels.length; i+=4) {
                    colors.forEach((color,index) => {
                        const matchesColor = color.every((value,channel) => Math.abs(value-pixels[i+channel]) < 3);
                        if (Math.abs(pixels[i+3] - 153) < 3 && matchesColor) counts[index]++;
                    });
                }
            }
            return counts;
        """)
        assert all(count > 20 for count in colors), colors
    if case_name == "decision-fishbone":
        colors = dash_duo.driver.execute_script("""
            const colors = [[23,131,255], [240,143,86], [213,128,255], [0,201,201], [120,99,255]];
            const counts = colors.map(() => 0);
            for (const canvas of document.querySelectorAll('#graph canvas')) {
                const pixels = canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
                for (let i=0; i<pixels.length; i+=4) {
                    if (pixels[i+3] < 200) continue;
                    colors.forEach((color,index) => {
                        if (color.every((value,channel) => Math.abs(value-pixels[i+channel]) < 3)) counts[index]++;
                    });
                }
            }
            return counts;
        """)
        assert all(count > 20 for count in colors), colors
    if case_name == "snake":
        dash_duo.driver.set_window_size(1000, 800)
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: driver.execute_script("""
            let blue = 0;
            for (const canvas of document.querySelectorAll('#graph canvas')) {
                const pixels = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
                for (let i = 0; i < pixels.length; i += 4) {
                    if (pixels[i + 3] > 100 && pixels[i] < 60 && pixels[i + 1] > 100 && pixels[i + 2] > 220) blue++;
                }
            }
            // Blue completed edges must be present, not just the small blue nodes.
            return blue > 1000;
        """)
        )
    dash_duo.driver.save_screenshot(str(tmp_path / f"g6-{case_kind}-{case_name}.png"))
    assert dash_duo.get_logs() == []


def test_indented_tree_hover_add_and_collapse(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.G6(
                id="graph",
                data={
                    "nodes": [
                        {"id": "Root", "children": ["Child", "Sibling"], "style": {"x": 100, "y": 60}},
                        {"id": "Child", "style": {"x": 140, "y": 110}},
                        {"id": "Sibling", "style": {"x": 140, "y": 200}},
                    ],
                    "edges": [{"source": "Root", "target": "Child"}, {"source": "Root", "target": "Sibling"}],
                },
                options={
                    "autoFit": False,
                    "animation": False,
                    "node": {"type": "dac-indented"},
                    "edge": {"type": "dac-indented"},
                    "behaviors": ["dac-collapse-expand-tree", "dac-drag-branch"],
                },
                style={"width": 640, "height": 320},
            ),
            html.Pre(id="layout-data", style={"display": "none"}),
        ]
    )
    app.clientside_callback("value => JSON.stringify(value)", Output("layout-data", "children"), Input("graph", "relayoutData"))
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    canvas = dash_duo.wait_for_element("#graph canvas", timeout=40)
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.find_element(By.ID, "layout-data").get_attribute("textContent")
    )

    def move(x, y, click=False):
        actions = ActionChains(dash_duo.driver).move_to_element(canvas).move_by_offset(x - 320, y - 160)
        if click:
            actions.click()
        actions.perform()

    def child_has_pixels(driver):
        return driver.execute_script("""
            return [...document.querySelectorAll('#graph canvas')].some(canvas => {
                const ratio = canvas.width / 640;
                const pixels = canvas.getContext('2d').getImageData(140 * ratio, 110 * ratio, 40 * ratio, 15 * ratio).data;
                for (let i = 0; i < pixels.length; i += 4) {
                    if (pixels[i + 3] > 150 && pixels[i] < 180) return true;
                }
                return false;
            });
        """)

    WebDriverWait(dash_duo.driver, 10).until(child_has_pixels)
    for _ in range(2):
        move(105, 65)
        move(99, 88, True)
        WebDriverWait(dash_duo.driver, 10).until(lambda driver: not child_has_pixels(driver))
        move(100, 88, True)
        WebDriverWait(dash_duo.driver, 10).until(child_has_pixels)
    move(145, 115)
    move(139, 138, True)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(json.loads(driver.find_element(By.ID, "layout-data").get_attribute("textContent"))["nodes"]) == 4
    )
    move(145, 115)
    ActionChains(dash_duo.driver).click_and_hold().pause(0.2).move_by_offset(0, 20).pause(0.2).move_by_offset(0, 70).pause(
        0.3
    ).release().perform()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: any(
            edge["source"] == "Sibling" and edge["target"] == "Child"
            for edge in json.loads(driver.find_element(By.ID, "layout-data").get_attribute("textContent"))["edges"]
        )
    )
    state = json.loads(dash_duo.find_element("#layout-data").get_attribute("textContent"))
    nodes = {node["id"]: node for node in state["nodes"]}
    assert "Child" not in nodes["Root"]["children"]
    assert "Child" in nodes["Sibling"]["children"]
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("direction", ["left", "right"])
def test_mindmap_hover_collapse_and_add(dash_duo, direction):
    parent_x, child_x = (350, 520) if direction == "right" else (220, 50)
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.G6(
                id="graph",
                data={
                    "nodes": [
                        {"id": "Root", "depth": 0, "children": ["Parent"], "style": {"x": 280, "y": 60}},
                        {"id": "Parent", "depth": 1, "children": ["Child"], "style": {"x": parent_x, "y": 130}},
                        {"id": "Child", "depth": 2, "style": {"x": child_x, "y": 200}},
                    ],
                    "edges": [{"source": "Root", "target": "Parent"}, {"source": "Parent", "target": "Child"}],
                },
                options={
                    "autoFit": False,
                    "animation": False,
                    "node": {"type": "dac-mindmap", "style": {"size": [100, 32]}},
                    "edge": {"type": "dac-mindmap"},
                    "behaviors": ["dac-collapse-expand-tree"],
                    "transforms": ["dac-assign-color-by-branch"],
                },
                style={"width": 700, "height": 360},
            ),
            html.Pre(id="layout-data", style={"display": "none"}),
        ]
    )
    app.clientside_callback("value => JSON.stringify(value)", Output("layout-data", "children"), Input("graph", "relayoutData"))
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    try:
        canvas = dash_duo.wait_for_element("#graph canvas", timeout=40)
    except Exception:
        pytest.fail(f"Mindmap did not render: {dash_duo.driver.get_log('browser')}; {dash_duo.find_element('#graph').text}")
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.find_element(By.ID, "layout-data").get_attribute("textContent")
    )

    def move(x, y, click=False):
        origin = dash_duo.driver.execute_script("const r=arguments[0].getBoundingClientRect(); return [r.left,r.top];", canvas)
        actions = ActionChains(dash_duo.driver).move_to_location(origin[0] + x, origin[1] + y)
        if click:
            actions.click()
        actions.perform()

    button_x = parent_x + (106 if direction == "right" else -6)

    def badge_visible(driver):
        return driver.execute_script(
            """
            return [...document.querySelectorAll('#graph canvas')].some(canvas => {
                const ratio = canvas.width / 700;
                const pixels = canvas.getContext('2d').getImageData((arguments[0]-5)*ratio, 157*ratio, 10*ratio, 10*ratio).data;
                    let blue = 0;
                    for (let i=0; i<pixels.length; i+=4) {
                        if (pixels[i+3]>150 && pixels[i]<70 && pixels[i+2]>180) blue++;
                    }
                    return blue > 50 * ratio * ratio;
            });
        """,
            button_x,
        )

    assert not badge_visible(dash_duo.driver)
    for _ in range(2):
        move(parent_x + 50, 146)
        WebDriverWait(dash_duo.driver, 10).until(badge_visible)
        move(button_x, 162, True)
        move(680, 330)
        WebDriverWait(dash_duo.driver, 10).until(badge_visible)
        move(button_x, 162, True)
        move(680, 330)
        WebDriverWait(dash_duo.driver, 10).until(lambda driver: not badge_visible(driver))
    move(parent_x + 50, 146)
    move(parent_x + (124 if direction == "right" else -24), 162, True)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: len(json.loads(driver.find_element(By.ID, "layout-data").get_attribute("textContent"))["nodes"]) == 4
    )
    assert dash_duo.get_logs() == []


def test_fund_flow_collapse_button_toggles_children(dash_duo):
    app = Dash(__name__)
    app.layout = dac.G6(
        id="graph",
        data={
            "nodes": [
                {
                    "id": "parent",
                    "name": "Parent",
                    "label": "100",
                    "status": "B",
                    "rate": 1,
                    "children": ["child"],
                    "style": {"x": 160, "y": 100},
                },
                {"id": "child", "name": "Child", "label": "100", "status": "B", "rate": 1, "style": {"x": 460, "y": 100}},
            ],
            "edges": [{"source": "parent", "target": "child"}],
        },
        options={
            "autoFit": False,
            "animation": False,
            "node": {"type": "dac-fund-flow", "style": {"size": [202, 60], "radius": 4}},
            "behaviors": [],
        },
        style={"width": 640, "height": 300},
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    canvas = dash_duo.wait_for_element("#graph canvas", timeout=40)

    def child_visible(driver):
        return driver.execute_script("""
            return Array.from(document.querySelectorAll('#graph canvas')).some(canvas => {
            const ratio = canvas.width / canvas.getBoundingClientRect().width;
            const pixel = canvas.getContext('2d').getImageData(
                Math.round(460 * ratio), Math.round(128 * ratio), 1, 1).data;
            return pixel[3] > 100 && pixel[2] > pixel[0] + 100;
            });
        """)

    WebDriverWait(dash_duo.driver, 20).until(child_visible)
    for visible in (False, True):
        ActionChains(dash_duo.driver).move_to_element(canvas).move_by_offset(-59, -50).click().perform()
        WebDriverWait(dash_duo.driver, 10).until(lambda driver, expected=visible: child_visible(driver) == expected)
    assert dash_duo.get_logs() == []


def test_organization_zoom_restores_detail_shapes(dash_duo, tmp_path):
    from docs.src.layouts.extensions.g6.layout import organization_case

    data, options = organization_case()
    node = data["nodes"][0]
    node["style"] = {"x": 320, "y": 150}
    options.pop("layout")
    options.update({"autoFit": False, "animation": False})
    app = Dash(__name__)
    app.layout = dac.G6(id="graph", data={"nodes": [node]}, options=options, style={"width": 640, "height": 300})
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#graph canvas", timeout=40)

    def color_pixels(driver):
        return driver.execute_script("""
            let blue = 0, teal = 0;
            for (const canvas of document.querySelectorAll('#graph canvas')) {
                const pixels = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
                for (let i = 0; i < pixels.length; i += 4) {
                    if (pixels[i + 3] < 100) continue;
                    if (pixels[i] < 70 && pixels[i + 1] > 90 && pixels[i + 1] < 155 && pixels[i + 2] > 150) blue++;
                    if (pixels[i] < 70 && pixels[i + 1] > 170 && pixels[i + 2] > 160) teal++;
                }
            }
            return {blue, teal};
        """)

    WebDriverWait(dash_duo.driver, 20).until(lambda driver: color_pixels(driver)["blue"] > 20)
    for delta, overview in ((600, True), (-600, False), (30, True), (-600, False)):
        dash_duo.driver.execute_script(
            """
            const canvas = document.querySelector('#graph canvas');
            const rect = canvas.getBoundingClientRect();
            document.elementFromPoint(rect.left + 320, rect.top + 150).dispatchEvent(new WheelEvent('wheel', {
                deltaY: arguments[0], clientX: rect.left + 320, clientY: rect.top + 150,
                bubbles: true, cancelable: true,
            }));
        """,
            delta,
        )

        def switched(driver, expected=overview):
            pixels = color_pixels(driver)
            return pixels["teal"] > 700 and pixels["blue"] == 0 if expected else pixels["blue"] > 20

        WebDriverWait(dash_duo.driver, 10).until(switched)
        dash_duo.driver.save_screenshot(str(tmp_path / f"organization-{'overview' if overview else 'detailed'}.png"))
    assert dash_duo.get_logs() == []


def test_diagnosis_react_node_hover_and_selection(dash_duo, tmp_path):
    from docs.src.layouts.extensions.g6.layout import diagnosis_case

    data, options = diagnosis_case()
    node = data["nodes"][3]
    node["style"].update({"x": 320, "y": 150})
    options.pop("layout")
    options.update({"autoFit": False, "animation": False})
    app = Dash(__name__)
    app.layout = dac.G6(id="graph", data={"nodes": [node]}, options=options, style={"width": 640, "height": 300})
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#graph .anticon-bug", timeout=40)
    card = dash_duo.driver.execute_script(
        "return document.querySelector('#graph .anticon-bug').closest('.ant-flex').parentElement"
    )
    assert card.text == "RAM PROBLEM"
    assert card.value_of_css_property("background-color") == "rgba(137, 131, 243, 1)"
    assert card.value_of_css_property("border-radius") == "16px"
    ActionChains(dash_duo.driver).move_to_element(card).perform()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: card.value_of_css_property("background-color") == "rgba(246, 197, 35, 1)")
    card.click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: card.value_of_css_property("border-top-color") == "rgba(0, 0, 0, 1)")
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element("#graph")).move_by_offset(-300, -130).perform()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: card.value_of_css_property("background-color") == "rgba(137, 131, 243, 1)")
    assert card.value_of_css_property("border-top-color") == "rgba(0, 0, 0, 1)"
    dash_duo.driver.save_screenshot(str(tmp_path / "diagnosis-selected.png"))
    ActionChains(dash_duo.driver).click().perform()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: card.value_of_css_property("border-top-color") == "rgba(137, 131, 243, 1)")
    assert dash_duo.get_logs() == []


def test_subgraph_contextmenu_expands_and_collapses_group(dash_duo):
    from docs.src.layouts.extensions.g6.layout import subgraph_case

    data, options = subgraph_case()
    node = data["nodes"][0]
    node["style"] = {"x": 320, "y": 150}
    combo = data["combos"][1]
    combo.pop("combo")
    combo["style"] = {"collapsed": True}
    options["zoom"] = 1
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.G6(id="graph", data={"nodes": [node], "combos": [combo]}, options=options, style={"width": 640, "height": 400}),
        locale="en_US",
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    canvas = dash_duo.wait_for_element("#graph canvas", timeout=40)
    WebDriverWait(dash_duo.driver, 20).until(lambda driver: driver.find_elements(By.CSS_SELECTOR, ".g6-contextmenu"))

    def menu_click(label, activate=True):
        ActionChains(dash_duo.driver).move_to_element(canvas).move_by_offset(0, -50).context_click().perform()
        item = WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: next(
                (
                    item
                    for item in driver.find_elements(By.CSS_SELECTOR, ".g6-contextmenu-li")
                    if item.is_displayed() and item.text == label
                ),
                None,
            )
        )
        if activate:
            item.click()

    menu_click("Expand")
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: len([item for item in driver.find_elements(By.CSS_SELECTOR, "#graph canvas") if item.is_displayed()]) > 2
    )
    menu_click("Collapse")
    menu_click("Expand", activate=False)
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("reuse_ids", [False, True])
def test_radial_drag_then_indented_resets_label_rotation(dash_duo, reuse_ids):
    from docs.src.layouts.extensions.g6.layout import tree_case

    radial_data, radial_options = tree_case("radial-dendrogram")
    tree_data, tree_options = tree_case("indented")
    if reuse_ids:
        radial_data = tree_data
    radial_root = radial_data["nodes"][0]["id"]
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """<script>
        window.labelPaints = {};
        const originalFillText = CanvasRenderingContext2D.prototype.fillText;
        CanvasRenderingContext2D.prototype.fillText = function(text, ...args) {
            const m = this.getTransform();
            window.labelPaints[text] = {a:m.a, b:m.b, c:m.c, d:m.d, e:m.e, f:m.f};
            return originalFillText.call(this, text, ...args);
        };
        </script>{%scripts%}""",
    )
    app.layout = html.Div(
        [
            html.Button("Indented", id="switch"),
            dac.G6(id="graph", data=tree_data, options=tree_options, style={"height": 560}),
            html.Pre(id="layout-data", style={"display": "none"}),
        ]
    )

    @app.callback(Output("graph", "data"), Output("graph", "options"), Input("switch", "n_clicks"), prevent_initial_call=True)
    def switch(n):
        return (radial_data, radial_options) if n % 2 else (tree_data, tree_options)

    app.clientside_callback("value => JSON.stringify(value)", Output("layout-data", "children"), Input("graph", "relayoutData"))
    dash_duo.driver.set_window_size(1200, 900)
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#graph canvas", timeout=40)
    WebDriverWait(dash_duo.driver, 20).until(lambda d: d.execute_script("return !!window.labelPaints['Modeling Methods']"))
    dash_duo.driver.execute_script("window.labelPaints = {}")
    dash_duo.find_element("#switch").click()
    WebDriverWait(dash_duo.driver, 20).until(lambda d: d.execute_script("return !!window.labelPaints[arguments[0]]", radial_root))
    canvas = dash_duo.find_element("#graph canvas")
    position = dash_duo.driver.execute_script(
        """
        const m = window.labelPaints[arguments[0]];
        const c = document.querySelector('#graph canvas');
        const ratio = c.width / c.getBoundingClientRect().width;
        return [m.e / ratio, m.f / ratio];
    """,
        radial_root,
    )
    rect = canvas.rect
    ActionChains(dash_duo.driver).move_to_element(canvas).move_by_offset(
        int(position[0] - rect["width"] / 2), int(position[1] - rect["height"] / 2)
    ).click_and_hold().move_by_offset(30, 20).release().perform()
    dash_duo.driver.execute_script("window.labelPaints = {}")
    dash_duo.find_element("#switch").click()
    WebDriverWait(dash_duo.driver, 20).until(lambda d: d.execute_script("return !!window.labelPaints['Modeling Methods']"))
    paints = dash_duo.driver.execute_script("return window.labelPaints")
    assert len(set(paints) & {node["id"] for node in tree_data["nodes"]}) > 5
    for node in tree_data["nodes"]:
        if node["id"] in paints:
            paint = paints[node["id"]]
            assert abs(paint["b"]) < 1e-6 and abs(paint["c"]) < 1e-6, (node["id"], paint)
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("initial_case", ["organization", "subgraph", "fund-flow"])
def test_switch_scenario_to_snake_and_theme(dash_duo, tmp_path, initial_case):
    from docs.src.layouts.extensions.g6.layout import scenario_case

    data, options = scenario_case(initial_case)
    snake_data, snake_options = scenario_case("snake")
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """<script>
        window.snakePaint = null;
        const original = CanvasRenderingContext2D.prototype.fillText;
        CanvasRenderingContext2D.prototype.fillText = function(text, ...args) {
            if (text === '开始流程') window.snakePaint = this.fillStyle;
            return original.call(this, text, ...args);
        };
        </script>{%scripts%}""",
    )
    app.layout = dac.ConfigProvider(
        [
            html.Button("Snake", id="switch"),
            html.Button("Theme", id="theme"),
            dac.G6(id="graph", data=data, options=options, style={"height": 560}),
            html.Pre(id="layout-data", style={"display": "none"}),
        ],
        id="provider",
    )

    @app.callback(Output("graph", "data"), Output("graph", "options"), Input("switch", "n_clicks"), prevent_initial_call=True)
    def switch(_):
        return snake_data, snake_options

    app.clientside_callback("v => JSON.stringify(v)", Output("layout-data", "children"), Input("graph", "relayoutData"))
    app.clientside_callback(
        "n => n % 2 ? {algorithm:'dark'} : {}", Output("provider", "theme"), Input("theme", "n_clicks"), prevent_initial_call=True
    )
    dash_duo.driver.set_window_size(1200, 900)
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#graph canvas", timeout=40)
    if initial_case == "subgraph":
        WebDriverWait(dash_duo.driver, 20).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "#graph canvas")) > 1)
    else:
        WebDriverWait(dash_duo.driver, 30).until(lambda d: d.find_element(By.ID, "layout-data").get_attribute("textContent"))
    dash_duo.find_element("#switch").click()
    WebDriverWait(dash_duo.driver, 20).until(
        lambda d: len(json.loads(d.find_element(By.ID, "layout-data").get_attribute("textContent"))["nodes"]) == 16
    )
    rendered = json.loads(dash_duo.find_element("#layout-data").get_attribute("textContent"))
    nodes = sorted(rendered["nodes"], key=lambda n: int(n["id"]))
    rows = {}
    for node in nodes:
        rows.setdefault(round(node["style"]["y"], 4), []).append(node["style"]["x"])
    assert [len(row) for _, row in sorted(rows.items())] == [6, 6, 4], rows
    assert len({(n["style"]["x"], n["style"]["y"]) for n in nodes}) == 16
    assert nodes[0]["style"]["x"] < nodes[5]["style"]["x"]
    assert nodes[6]["style"]["x"] > nodes[11]["style"]["x"]
    WebDriverWait(dash_duo.driver, 10).until(lambda d: d.execute_script("return !!window.snakePaint"))
    before = dash_duo.driver.execute_script("return window.snakePaint")
    dash_duo.driver.save_screenshot(str(tmp_path / "snake-light.png"))
    dash_duo.find_element("#theme").click()
    WebDriverWait(dash_duo.driver, 15).until(lambda d: d.execute_script("return window.snakePaint") != before)
    dash_duo.driver.save_screenshot(str(tmp_path / "snake-dark.png"))
    dash_duo.find_element("#theme").click()
    WebDriverWait(dash_duo.driver, 15).until(lambda d: d.execute_script("return window.snakePaint") == before)
    assert dash_duo.get_logs() == []


def test_g6_removing_layout_and_plugins_does_not_keep_previous_options(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.G6(
                id="graph",
                data={"nodes": [{"id": "a", "style": {"x": 120, "y": 120}}]},
                options={
                    "autoFit": False,
                    "layout": {"type": "circular"},
                    "plugins": [{"type": "minimap", "className": "test-minimap"}],
                },
                style={"width": 600, "height": 400},
            ),
            html.Button("Reset options", id="reset"),
            html.Pre(id="click"),
        ]
    )
    app.clientside_callback(
        "() => ({autoFit:false})", Output("graph", "options"), Input("reset", "n_clicks"), prevent_initial_call=True
    )
    app.clientside_callback("value => JSON.stringify(value)", Output("click", "children"), Input("graph", "clickData"))
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element(".test-minimap", timeout=40)
    dash_duo.find_element("#reset").click()
    WebDriverWait(dash_duo.driver, 15).until(lambda driver: not driver.find_elements(By.CSS_SELECTOR, ".test-minimap"))
    canvas = dash_duo.find_element("#graph canvas")
    ActionChains(dash_duo.driver).move_to_element(canvas).move_by_offset(-180, -80).click().perform()
    dash_duo.wait_for_contains_text("#click", '"id":"a"')
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("layout_type", ["circular", "antv-dagre"])
def test_g6_documented_layouts_render_and_resize(dash_duo, tmp_path, layout_type):
    from docs.src.layouts.extensions.g6.layout import DATA

    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.G6(id="graph", data=DATA, options={"layout": {"type": layout_type}}, style={"height": 400}),
            html.Pre(id="layout-data", style={"display": "none"}),
        ]
    )
    app.clientside_callback(
        "data => JSON.stringify(data)",
        Output("layout-data", "children"),
        Input("graph", "relayoutData"),
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#graph canvas", timeout=40)
    WebDriverWait(dash_duo.driver, 10).until(lambda _: bool(dash_duo.find_element("#layout-data").get_attribute("textContent")))
    layout_data = json.loads(dash_duo.find_element("#layout-data").get_attribute("textContent"))
    assert [edge["target"] for edge in layout_data["edges"]] == [edge["target"] for edge in DATA["edges"]]
    for width in (1100, 390):
        dash_duo.driver.set_window_size(width, 800)
        WebDriverWait(dash_duo.driver, 15).until(
            lambda driver: driver.execute_script("""
            const root = document.querySelector('#graph').getBoundingClientRect();
            return Array.from(document.querySelectorAll('#graph canvas')).some(canvas => {
                const bounds = canvas.getBoundingClientRect();
                if (Math.abs(bounds.width - root.width) > 2) return false;
                const pixels = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
                const mask = new Uint8Array(canvas.width * canvas.height);
                for (let i = 0; i < pixels.length; i += 4) {
                    if (pixels[i + 3] > 100 && pixels[i + 2] > pixels[i] + 30) mask[i / 4] = 1;
                }
                // Count connected blue node shapes, not merely a nonblank canvas.
                let nodes = 0;
                for (let i = 0; i < mask.length; i++) {
                    if (!mask[i]) continue;
                    const queue = [i];
                    mask[i] = 0;
                    let area = 0;
                    while (queue.length) {
                        const p = queue.pop();
                        area++;
                        const neighbors = [p - canvas.width, p + canvas.width];
                        if (p % canvas.width) neighbors.push(p - 1);
                        if (p % canvas.width < canvas.width - 1) neighbors.push(p + 1);
                        for (const neighbor of neighbors) {
                            if (mask[neighbor]) { mask[neighbor] = 0; queue.push(neighbor); }
                        }
                    }
                    if (area > 20) nodes++;
                }
                return nodes === 5;
            });
        """)
        )
        dash_duo.driver.save_screenshot(str(tmp_path / f"g6-{layout_type}-{width}.png"))
    assert dash_duo.get_logs() == []


def test_g6_click_hover_selection_and_dynamic_data(dash_duo, tmp_path):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.G6(
                id="graph",
                data={
                    "nodes": [
                        {"id": "a", "style": {"x": 120, "y": 120}, "data": {"label": "Alpha"}},
                        {"id": "b", "style": {"x": 420, "y": 220}, "data": {"label": "Beta"}},
                    ],
                    "edges": [{"id": "ab", "source": "a", "target": "b"}],
                },
                options={"autoFit": False, "node": {"style": {"size": 50}}},
                clear_on_unhover=True,
                style={"width": 600, "height": 400},
            ),
            html.Pre(id="state", style={"whiteSpace": "pre-wrap"}),
            html.Button("Replace", id="replace"),
        ],
        theme={"algorithm": "dark"},
    )
    app.clientside_callback(
        "(click,hover,selected) => JSON.stringify({click,hover,selected})",
        Output("state", "children"),
        Input("graph", "clickData"),
        Input("graph", "hoverData"),
        Input("graph", "selectedData"),
    )
    app.clientside_callback(
        "() => ({nodes:[{id:'c',style:{x:120,y:120},data:{label:'Gamma'}}],edges:[]})",
        Output("graph", "data"),
        Input("replace", "n_clicks"),
        prevent_initial_call=True,
    )
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    canvas = dash_duo.wait_for_element("#graph canvas", timeout=40)
    dash_duo.wait_for_contains_text("#state", '"selected"', timeout=30)
    ActionChains(dash_duo.driver).move_to_element(canvas).move_by_offset(-180, -80).click().perform()
    dash_duo.wait_for_contains_text("#state", '"Alpha"')

    def selected(driver):
        state = json.loads(driver.find_element(By.ID, "state").text)
        return state.get("click", {}).get("id") == "a" and any(node["id"] == "a" for node in state["selected"]["nodes"])

    WebDriverWait(dash_duo.driver, 10).until(selected)
    assert json.loads(dash_duo.find_element("#state").text)["hover"]["id"] == "a"
    dash_duo.driver.save_screenshot(str(tmp_path / "g6-dark.png"))
    dash_duo.find_element("#replace").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda driver: json.loads(driver.find_element(By.ID, "state").text)["hover"] is None)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: json.loads(driver.find_element(By.ID, "state").text)["selected"]["nodes"] == []
    )
    ActionChains(dash_duo.driver).move_to_element(canvas).move_by_offset(-180, -80).click().perform()
    dash_duo.wait_for_contains_text("#state", '"Gamma"')
    assert dash_duo.get_logs() == []
