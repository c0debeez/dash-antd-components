import json
import socket

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_x6_provider_fonts_edge_labels_and_locale(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.X6(
                id="graph",
                data={
                    "nodes": [
                        {"id": "a", "x": 40, "y": 40, "width": 120, "height": 40, "label": "Default"},
                        {
                            "id": "b",
                            "x": 300,
                            "y": 40,
                            "width": 120,
                            "height": 40,
                            "label": "Explicit",
                            "attrs": {"label": {"fontFamily": "monospace", "fill": "#ff0000"}},
                        },
                    ],
                    "edges": [{"source": "a", "target": "b", "labels": ["Edge"]}],
                },
            ),
            html.Button("Switch", id="switch"),
        ],
        id="provider",
        locale="en_US",
        theme={"token": {"fontFamily": "serif", "fontSize": 18, "colorText": "#123456"}},
    )
    app.clientside_callback(
        '() => [{algorithm:"dark", token:{fontFamily:"cursive",fontSize:20,colorText:"#abcdef"}},"zh_CN"]',
        Output("provider", "theme"),
        Output("provider", "locale"),
        Input("switch", "n_clicks"),
        prevent_initial_call=True,
    )
    start(app, dash_duo)

    def styles():
        return dash_duo.driver.execute_script("""
            return [...document.querySelectorAll('#graph text')].map(el => ({
                text: el.textContent, font: getComputedStyle(el).fontFamily,
                size: getComputedStyle(el).fontSize, fill: getComputedStyle(el).fill
            }));
        """)

    for font, size, fill, label in [
        ("serif", "18px", "rgb(18, 52, 86)", "Zoom in"),
        ("cursive", "20px", "rgb(171, 205, 239)", "放大"),
    ]:
        WebDriverWait(dash_duo.driver, 10).until(
            lambda _, expected=font: all(
                any(item["text"] == text and item["font"] == expected for item in styles()) for text in ("Default", "Edge")
            )
        )
        for item in styles():
            if item["text"] in ("Default", "Edge"):
                assert (item["size"], item["fill"]) == (size, fill)
            elif item["text"] == "Explicit":
                assert (item["font"], item["fill"]) == ("monospace", "rgb(255, 0, 0)")
        assert dash_duo.find_element('[data-x6-action="zoomIn"]').get_attribute("aria-label") == label
        if font == "serif":
            dash_duo.find_element("#switch").click()
    assert dash_duo.get_logs() == []


def start(app, dash_duo):
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.driver.set_window_size(1100, 800)
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element(".x6-node", timeout=40)


def state(dash_duo):
    return json.loads(dash_duo.find_element("#state").get_attribute("textContent"))


def cells(dash_duo):
    return state(dash_duo)["data"]["cells"]


def test_x6_edit_history_theme_and_persistence(dash_duo, tmp_path):
    from docs.src.layouts.extensions.x6.layout import DATA

    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.X6(id="graph", data=DATA, persistence=True, persistence_type="session", clear_on_unhover=True),
            html.Button("Theme", id="theme"),
            html.Pre(id="state", style={"display": "none"}),
        ],
        id="provider",
        theme={"algorithm": "default"},
    )
    app.clientside_callback(
        "(data,click,hover,selected) => JSON.stringify({data,click,hover,selected})",
        Output("state", "children"),
        Input("graph", "data"),
        Input("graph", "clickData"),
        Input("graph", "hoverData"),
        Input("graph", "selectedData"),
    )
    app.clientside_callback(
        "n => ({algorithm:n % 2 ? 'dark' : 'default'})",
        Output("provider", "theme"),
        Input("theme", "n_clicks"),
        prevent_initial_call=True,
    )
    start(app, dash_duo)
    # Hidden output avoids layout changes while observing full serialized state.
    node = dash_duo.find_element('.x6-node[data-cell-id="input"]')
    ActionChains(dash_duo.driver).move_to_element(node).click_and_hold().move_by_offset(40, 40).release().perform()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: next(c for c in cells(dash_duo) if c["id"] == "input").get("position", {}).get("x") == 80
    )
    moved = cells(dash_duo)
    dash_duo.find_element('[data-x6-action="undo"]').click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: next(c for c in cells(dash_duo) if c["id"] == "input")["position"]["x"] == 40
    )
    dash_duo.find_element('[data-x6-action="redo"]').click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: cells(dash_duo) == moved)
    dash_duo.find_element("#theme").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.execute_script("""
            const fill = getComputedStyle(document.querySelector('.x6-node text')).fill;
            return fill.startsWith('rgba(255, 255, 255') || fill.startsWith('rgb(255, 255, 255');
        """)
    )
    assert dash_duo.find_element('[data-x6-action="undo"]').is_enabled()
    dash_duo.driver.save_screenshot(str(tmp_path / "x6-dark.png"))
    dash_duo.find_element('.x6-node[data-cell-id="input"]').click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: state(dash_duo).get("click", {}).get("id") == "input")
    dash_duo.find_element('[data-x6-action="remove"]').click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: len(cells(dash_duo)) == 3)
    dash_duo.find_element('[data-x6-action="undo"]').click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: len(cells(dash_duo)) == 5)
    dash_duo.driver.refresh()
    dash_duo.wait_for_element('.x6-node[data-cell-id="input"]', timeout=30)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: next(c for c in cells(dash_duo) if c["id"] == "input")["position"]["x"] == 80
    )
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("editable", [False, True])
def test_x6_responsive_connections_demo(dash_duo, tmp_path, editable):
    from docs.src.layouts.extensions.x6.layout import connections

    graph = connections()
    graph.id = "graph"
    graph.editable = editable
    app = Dash(__name__)
    app.layout = dac.ConfigProvider([graph, html.Pre(id="state", style={"display": "none"})])
    app.clientside_callback("data => JSON.stringify({data})", Output("state", "children"), Input("graph", "data"))
    start(app, dash_duo)
    assert len(dash_duo.driver.find_elements(By.CSS_SELECTOR, ".x6-node")) == 3
    assert len(dash_duo.driver.find_elements(By.CSS_SELECTOR, ".x6-port-body")) == 6
    source = dash_duo.find_element('.x6-node[data-cell-id="input"] [port="out"]')
    target = dash_duo.find_element('.x6-node[data-cell-id="process"] [port="in"]')
    ActionChains(dash_duo.driver).move_to_element(source).click_and_hold().move_to_element(target).release().perform()
    if editable:
        WebDriverWait(dash_duo.driver, 10).until(
            lambda _: any(
                cell.get("source", {}).get("cell") == "input" and cell.get("target", {}).get("cell") == "process"
                for cell in cells(dash_duo)
            )
        )
    else:
        assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, ".x6-edge")
        node = dash_duo.find_element('.x6-node[data-cell-id="input"]')
        before = node.rect
        ActionChains(dash_duo.driver).move_to_element(node).click_and_hold().move_by_offset(50, 30).release().perform()
        assert node.rect == before
    for width in (1100, 390):
        dash_duo.driver.set_window_size(width, 800)
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: driver.execute_script("""
                const root = document.querySelector('#graph').getBoundingClientRect();
                return [...document.querySelectorAll('.x6-node')].every(node => {
                    const r = node.getBoundingClientRect();
                    return r.left >= root.left && r.right <= root.right && r.top >= root.top && r.bottom <= root.bottom;
                }) && document.documentElement.scrollWidth <= window.innerWidth;
            """)
        )
        dash_duo.driver.save_screenshot(str(tmp_path / f"x6-{editable}-{width}.png"))
    assert dash_duo.get_logs() == []
