"""Exercise the built viewer through Dash and its callback outputs."""

import json
import os

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


@pytest.mark.skipif(os.getenv("DAC_BROWSER_TESTS") != "1", reason="Set DAC_BROWSER_TESTS=1 with a matching browser and driver")
def test_shared_json_controls(dash_duo):
    data = {"a/b": [1, 2], **{f"item{i}": i for i in range(30)}}
    props = {
        "data": data,
        "lang": "en",
        "copyIndent": 0,
        "height": 400,
        "maxHeight": 150,
        "highlightItems": {"/a~1b": "changed"},
    }
    app = Dash(__name__)
    app.layout = html.Div([dac.JsonViewer(id="viewer", **props), dac.JsonTree(id="tree", **props)])
    dash_duo.start_server(app)
    driver = dash_duo.driver
    driver.execute_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => {window.copied = text;}}});
    """)
    for name, selector in (
        ("viewer", '[data-path="/a~1b"][data-highlight="changed"]'),
        ("tree", '[data-path="/a~1b"][data-diff="changed"]'),
    ):
        dash_duo.wait_for_element(f"#{name} {selector}")
        assert dash_duo.wait_for_element(f"#{name}").size["height"] < 230
        driver.execute_script("window.copied = null")
        dash_duo.wait_for_element(f'#{name} button[aria-label="Copy all"]').click()
        copied = WebDriverWait(driver, 5).until(lambda browser: browser.execute_script("return window.copied"))
        assert "\n" not in copied and json.loads(copied) == data
    assert not dash_duo.get_logs()


@pytest.mark.skipif(os.getenv("DAC_BROWSER_TESTS") != "1", reason="Set DAC_BROWSER_TESTS=1 with a matching browser and driver")
def test_json_viewer_interactions(dash_duo):
    app = Dash(__name__)
    values = ["a long string to copy", False, None]
    app.layout = dac.ConfigProvider(
        [
            dac.JsonViewer(
                id="viewer",
                data={"a/b~": values},
                defaultExpandDepth=1,
                collapseStringsAfterLength=6,
                labels={"copy": "Copy", "more": "Show more", "less": "Show less"},
                highlightItems={"/a~1b~0/0": "changed"},
                classNames={"highlight": "changed-value"},
                events=["expand", "collapse", "click", "copy"],
            ),
            html.Pre(id="state"),
            dac.JsonViewer(id="paged", data={"": 0, "second": 1, "third": 2}, maxDisplayLength=2, labels={"more": "Show more"}),
            dac.JsonViewer(id="large", data=list(range(100_000)), height=200, groupArraysAfterLength=100),
        ]
    )
    app.clientside_callback(
        "function(keys, path, event) { return JSON.stringify({keys, path, event: event?.name, detail: event?.detail}); }",
        Output("state", "children"),
        Input("viewer", "expandedKeys"),
        Input("viewer", "selectedPath"),
        Input("viewer", "eventData"),
    )
    dash_duo.start_server(app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 10)
    row = "#viewer[data-dac-json-viewer] .dac-json-viewer-row"
    branch = row + '[data-path="/a~1b~0"]'
    leaf = row + '[data-path="/a~1b~0/0"]'

    def event(name):
        def matches(browser):
            text = browser.find_element(By.ID, "state").get_attribute("textContent")
            state = json.loads(text or "{}")
            return state if state.get("event") == name else False

        return wait.until(matches)

    dash_duo.wait_for_element(row + '[data-path=""]')
    assert not driver.find_elements(By.CSS_SELECTOR, row + '[data-path=""] button[aria-expanded]')
    assert not driver.find_elements(By.CSS_SELECTOR, leaf)
    dash_duo.wait_for_element(branch + ' button[aria-expanded="false"]').send_keys(Keys.ENTER)
    expanded = event("expand")
    assert "/a~1b~0" in expanded["keys"]
    assert expanded["detail"]["path"] == "/a~1b~0"
    value = dash_duo.wait_for_element(leaf + ".changed-value")
    assert values[0] not in value.text
    value.find_element(By.XPATH, ".//button[.='Show more']").click()
    wait.until(lambda browser: values[0] in browser.find_element(By.CSS_SELECTOR, leaf).text)
    # The row center may hit the inline "Show less" action on narrow screens.
    dash_duo.wait_for_element(leaf + " .dac-json-viewer-string").click()
    clicked = event("click")
    assert clicked["path"] == clicked["detail"]["pathSegments"] == ["a/b~", 0]

    driver.execute_script("""
        Object.defineProperty(navigator, 'clipboard', {value: {writeText: async text => {window.copied = text;}}});
    """)
    driver.execute_script("arguments[0].click()", driver.find_element(By.CSS_SELECTOR, branch + ' button[aria-label="Copy"]'))
    assert event("copy")["detail"]["path"] == "/a~1b~0"
    assert json.loads(driver.execute_script("return window.copied")) == values
    dash_duo.wait_for_element(branch + ' button[aria-expanded="true"]').click()
    assert "/a~1b~0" not in event("collapse")["keys"]
    assert not driver.find_elements(By.CSS_SELECTOR, leaf)
    driver.execute_script("dash_clientside.set_props('viewer', {expandedKeys: ['', '/a~1b~0']})")
    dash_duo.wait_for_element(leaf)
    assert event("collapse")["keys"] == ["", "/a~1b~0"]

    dash_duo.wait_for_element('#paged .dac-json-viewer-row[data-path="/"]')
    third = '#paged .dac-json-viewer-row[data-path="/third"]'
    assert not driver.find_elements(By.CSS_SELECTOR, third)
    driver.find_element(By.XPATH, "//div[@id='paged']//button[contains(.,'Show more')]").click()
    dash_duo.wait_for_element(third)
    dash_duo.wait_for_element("#large .dac-json-viewer-row")
    assert 1 < len(driver.find_elements(By.CSS_SELECTOR, "#large .dac-json-viewer-row")) < 100
    viewport = dash_duo.wait_for_element("#large .dac-json-viewer-content")
    driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", viewport)
    dash_duo.wait_for_element('#large [data-kind="close"]')
    assert not driver.find_elements(By.CSS_SELECTOR, '#large [data-path=""]')
    assert len(driver.find_elements(By.CSS_SELECTOR, "#large .dac-json-viewer-row")) < 100
    assert not dash_duo.get_logs()
