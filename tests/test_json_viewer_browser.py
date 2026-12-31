"""Exercise the built viewer through Dash and its callback outputs."""

import json
import os

import pytest
from dash import Dash, Input, Output, html

import dash_antd_components as dac
from tests.browser_server import start_react19_app

if os.getenv("DAC_BROWSER_TESTS") == "1":
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait
else:
    pytestmark = pytest.mark.skip(reason="Run pnpm run test:browser with a matching browser and driver")


def test_json_code_fonts(dash_duo):
    props = {"data": {"title": "中文测试内容", "count": 123}, "collapseStringsAfterLength": 3}
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [dac.JsonViewer(**props), dac.JsonTree(**props, searchable=True, editable=True)],
        theme={"token": {"fontFamilyCode": "DemoMono, monospace", "fontFamily": "DemoText, sans-serif"}},
    )
    start_react19_app(dash_duo, app)

    def check_font(selector):
        element = dash_duo.wait_for_element(selector)
        family = element.value_of_css_property("font-family")
        assert family.startswith("DemoMono, DemoText") and "PingFang SC" in family, family
        return element

    check_font(".dac-json-viewer-row")
    check_font(".dac-json-viewer-ellipsis")
    check_font(".dac-json-tree-key")
    search = check_font(".dac-json-tree-search input")
    check_font(".dac-json-tree-link")
    for path in ("/title", "/count"):
        check_font(f'.dac-json-tree [data-path="{path}"] .dac-json-tree-value').click()
        check_font(".dac-json-tree-editor input").send_keys(Keys.ESCAPE)
    search.send_keys("中文")
    check_font(".dac-json-tree-highlight")
    assert not dash_duo.get_logs()


def test_json_viewport_and_data_changes(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.JsonViewer(id="resize", data=list(range(90)), height=64),
            dac.JsonViewer(id="replace", data=[1, 2, 3, 4], maxDisplayLength=2),
        ],
        theme={"token": {"fontFamilyCode": "var(--missing-mono)", "fontFamily": "var(--missing-text)"}},
    )
    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    row = dash_duo.wait_for_element("#resize .dac-json-viewer-row")
    family = row.value_of_css_property("font-family")
    assert "Consolas" in family and "PingFang SC" in family
    driver.execute_script("dash_clientside.set_props('resize', {styles:{content:{height:640}}})")
    WebDriverWait(driver, 5).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "#resize .dac-json-viewer-row")) >= 20)
    dash_duo.wait_for_element("#replace .dac-json-viewer-ellipsis").click()
    dash_duo.wait_for_element('#replace [data-path="/3"]')
    driver.execute_script("dash_clientside.set_props('replace', {data:[5,6,7,8]})")
    dash_duo.wait_for_element("#replace .dac-json-viewer-ellipsis")
    assert driver.execute_script("""return document.querySelector('#replace [data-path="/3"]') === null""")
    assert not dash_duo.get_logs()


def test_tree_search_paging_and_rename(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.JsonTree(
                id="search",
                data=["hit" if i == 12 else str(i) for i in range(20)],
                searchable=True,
                debounce=500,
                maxDisplayLength=3,
            ),
            dac.JsonTree(
                id="rename",
                data={"a": {"b": [1, 2, 3]}, "ab": [4]},
                lang="en",
                groupArraysAfterLength=2,
                structuralEdits=True,
                expandedKeys=["", "/a", "/a/b", "group:0:/a/b", "/ab"],
            ),
        ]
    )
    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    search = dash_duo.wait_for_element("#search input")
    search.send_keys("hit")
    assert search.get_attribute("value") == "hit"
    assert driver.execute_script("return document.querySelector('#search mark') === null")
    dash_duo.wait_for_element("#search mark")
    dash_duo.wait_for_element("#search .dac-json-tree-link").click()
    dash_duo.wait_for_element('#search [data-path="/15"]')
    driver.execute_script("""document.querySelector('#rename [data-path="/a"] button[aria-label="Rename"]').click()""")
    editor = dash_duo.wait_for_element("#rename .dac-json-tree-editor input")
    editor.send_keys(Keys.CONTROL, "a", Keys.NULL, "x/y~", Keys.ENTER)
    dash_duo.wait_for_element('#rename [data-path="/x~1y~0/b/0"]')
    dash_duo.wait_for_element('#rename [data-path="/ab/0"]')
    assert not dash_duo.get_logs()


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
    start_react19_app(dash_duo, app)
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
    start_react19_app(dash_duo, app)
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
