import json
import re
import time
from pathlib import Path
from typing import Any, Literal, cast

import pytest
from dash import Dash, Input, Output, html
from flask import send_from_directory
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_display.listy import (
    register_callbacks as register_listy_callbacks,
)
from src.callbacks.extensions.lottie import (
    register_callbacks as register_lottie_callbacks,
)
from src.callbacks.extensions.sheet import (
    register_callbacks as register_sheet_callbacks,
)
from src.layouts.data_display.listy.layout import (
    drag_sorting,
    grouped,
    infinite_loading,
    item_field,
    rich_item_renderer,
)
from src.layouts.extensions.lottie.layout import basic as lottie_basic
from src.layouts.extensions.sheet.layout import basic as sheet_basic
from src.layouts.extensions.sheet.layout import dynamic as sheet_dynamic
from src.layouts.extensions.sheet.layout import events as sheet_events
from src.layouts.extensions.sheet.layout import export as sheet_export
from src.layouts.extensions.sheet.layout import kpi_trend as sheet_kpi_trend
from src.layouts.extensions.sheet.layout import mini_chart as sheet_mini_chart
from src.layouts.extensions.sheet.layout import table as sheet_table

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from .component_cases import ASSETS_FOLDER, component_id, make_case
from .component_helpers import component_props

DOCS_ASSETS_FOLDER = str(Path(__file__).parents[1] / "src" / "assets")
COMPONENT_NAMES = list(dac.__all__)
COMPONENT_GROUPS = [COMPONENT_NAMES[index : index + 12] for index in range(0, len(COMPONENT_NAMES), 12)]


def test_lottie_switches_asset_sources_without_render_loop(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER, suppress_callback_exceptions=True)
    app.layout = lottie_basic()
    register_lottie_callbacks(app)

    dash_duo.start_server(app)

    def view_box(_driver):
        # Read atomically: changing sources replaces the SVG during this wait.
        return _driver.execute_script(
            "return document.querySelector('#lottie-basic-animation svg')?.getAttribute('viewBox') ?? null;"
        )

    WebDriverWait(dash_duo.driver, 30).until(lambda driver: view_box(driver) == "0 0 800 600")

    items = dash_duo.driver.find_elements(By.CSS_SELECTOR, "#lottie-basic-selector .ant-segmented-item")
    next(item for item in items if item.text == "客户服务").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: view_box(driver) == "0 0 830 568")

    items = dash_duo.driver.find_elements(By.CSS_SELECTOR, "#lottie-basic-selector .ant-segmented-item")
    next(item for item in items if item.text == "杂耍球").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: view_box(driver) == "0 0 546 510")

    assert dash_duo.get_logs() == []


def test_highlight_tracks_color_scheme_and_config_provider_background(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("Dark", id="markdown-code-theme"),
            dac.ConfigProvider(
                dac.Highlight(id="highlight-code", code="const theme = 'system';", language="javascript"),
                id="markdown-code-provider",
                theme={
                    "algorithm": "default",
                    "token": {
                        "colorBgContainer": "#ff0000",
                        "colorText": "#00ff00",
                        "colorBorderSecondary": "#ff00ff",
                    },
                },
            ),
        ]
    )

    @app.callback(
        Output("markdown-code-provider", "theme"),
        Input("markdown-code-theme", "n_clicks"),
        prevent_initial_call=True,
    )
    def use_dark_theme(_):
        return {
            "algorithm": "dark",
            "token": {
                "colorBgContainer": "#ff0000",
                "colorText": "#00ff00",
                "colorBorderSecondary": "#ff00ff",
            },
        }

    dash_duo.start_server(app)
    code_block = dash_duo.wait_for_element("#highlight-code.dac-highlight", timeout=30)
    light_palette = dash_duo.driver.execute_script(
        """
        const style = getComputedStyle(arguments[0]);
        return [
            style.getPropertyValue('--highlight-bg').trim(),
            style.getPropertyValue('--highlight-text').trim(),
            style.getPropertyValue('--highlight-border').trim(),
        ];
        """,
        code_block,
    )

    dash_duo.find_element("#markdown-code-theme").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _driver: dash_duo.find_element("#highlight-code").get_attribute("data-theme") == "dark"
    )
    dark_palette = dash_duo.driver.execute_script(
        """
        const style = getComputedStyle(arguments[0]);
        return [
            style.getPropertyValue('--highlight-bg').trim(),
            style.getPropertyValue('--highlight-text').trim(),
            style.getPropertyValue('--highlight-border').trim(),
        ];
        """,
        code_block,
    )

    assert light_palette == ["#ff0000", "#00ff00", "#ff00ff"]
    assert dark_palette == ["#ff0000", "#00ff00", "#ff00ff"]
    assert dash_duo.get_logs() == []


def test_highlight_four_digit_line_numbers_do_not_wrap(dash_duo):
    code = "\n".join(f"line {index}" for index in range(1, 1006))
    app = Dash(__name__)
    app.layout = dac.Highlight(
        id="long-highlight-code",
        code=code,
        language="plain",
        showLineNumbers=True,
    )

    dash_duo.start_server(app)
    code_block = dash_duo.wait_for_element("#long-highlight-code.dac-highlight", timeout=30)
    metrics = dash_duo.driver.execute_script(
        """
        const code = arguments[0];
        const line = code.querySelector('.dac-highlight-line-numbers span:nth-child(1000)');
        const style = getComputedStyle(code);
        return {
            digits: style.getPropertyValue('--highlight-line-number-digits').trim(),
            height: line.getBoundingClientRect().height,
            lineHeight: parseFloat(getComputedStyle(line).lineHeight),
            text: line.textContent,
        };
        """,
        code_block,
    )

    assert metrics["digits"] == "4"
    assert metrics["text"] == "1000"
    assert metrics["height"] == pytest.approx(metrics["lineHeight"], abs=0.5)
    assert dash_duo.get_logs() == []


def test_markdown_auto_theme_tracks_config_provider(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("Dark", id="markdown-theme-button"),
            dac.ConfigProvider(
                dac.Markdown(
                    id="markdown-auto-theme",
                    content="# Token theme",
                ),
                id="markdown-theme-provider",
                theme={"algorithm": "default"},
            ),
        ]
    )

    @app.callback(
        Output("markdown-theme-provider", "theme"),
        Input("markdown-theme-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def use_dark_theme(_):
        return {"algorithm": "dark"}

    dash_duo.start_server(app)
    markdown = dash_duo.wait_for_element("#markdown-auto-theme > div", timeout=30)
    assert "x-markdown-light" in markdown.get_attribute("class")
    assert (
        dash_duo.driver.execute_script(
            'return getComputedStyle(arguments[0]).getPropertyValue("--table-body-bg").trim()',
            markdown,
        )
        == "#ffffff"
    )

    dash_duo.find_element("#markdown-theme-button").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _driver: "x-markdown-dark" in markdown.get_attribute("class"))
    assert (
        dash_duo.driver.execute_script(
            'return getComputedStyle(arguments[0]).getPropertyValue("--table-body-bg").trim()',
            markdown,
        )
        == "#141414"
    )
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("component_names", COMPONENT_GROUPS, ids=lambda names: f"{names[0]}-{names[-1]}")
def test_all_components_render_and_participate_in_callbacks(dash_duo, component_names):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)

    @app.server.get("/test-media/<filename>")
    def media_file(filename):
        return send_from_directory(Path(__file__).resolve().parents[1] / "src/assets/media", filename)

    app.layout = html.Div(
        [html.Div(make_case(name), id=f"host-{name.lower()}", className="component-host") for name in component_names]
        + [html.Div(id="all-components-callback")],
        id="component-gallery",
    )

    callback_inputs = [Input(component_id(name), "hidden") for name in component_names]

    @app.callback(Output("all-components-callback", "children"), callback_inputs)
    def confirm_callback_values(*values):
        return str(sum(value is True for value in values))

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#all-components-callback", "0", timeout=30)

    for name in component_names:
        assert dash_duo.find_element(f"#host-{name.lower()}") is not None

    dash_duo.driver.execute_script(
        """
        const names = arguments[0];
        names.forEach((name) => {
            window.dash_clientside.set_props(`component-${name.toLowerCase()}`, {hidden: true});
        });
        """,
        component_names,
    )
    dash_duo.wait_for_text_to_equal("#all-components-callback", str(len(component_names)), timeout=30)

    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    if browser_logs:
        print("\n".join(log["message"] for log in browser_logs))
    assert browser_logs == [], "all exported components should render without browser errors"


def test_fragment_only_returns_selected_theme_tokens(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.Fragment(
                id="selected-theme-token",
                tokenKeys=["colorPrimary", "borderRadius", "unknownToken"],
            ),
            html.Pre(id="selected-theme-token-output"),
        ]
    )

    @app.callback(Output("selected-theme-token-output", "children"), Input("selected-theme-token", "token"))
    def show_selected_token(token):
        return json.dumps(token or {}, sort_keys=True)

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _driver: dash_duo.find_element("#selected-theme-token-output").text not in ("", "{}"),
    )

    token = json.loads(dash_duo.find_element("#selected-theme-token-output").text)
    assert set(token) == {"borderRadius", "colorPrimary"}
    assert dash_duo.get_logs() == []


def test_fragment_exposes_resolved_config_provider_appearance(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Fragment(
            [
                html.Div("content"),
                html.Pre(id="fragment-config-output"),
            ],
            id="fragment-config",
        ),
        locale="en_US",
        theme={"algorithm": "dark", "token": {"fontFamily": "Inter, sans-serif"}},
    )

    @app.callback(
        Output("fragment-config-output", "children"),
        Input("fragment-config", "token"),
        Input("fragment-config", "hashId"),
        Input("fragment-config", "locale"),
        Input("fragment-config", "theme"),
    )
    def show_fragment_config(token, hash_id, locale, theme):
        return json.dumps(
            {
                "fontFamily": (token or {}).get("fontFamily"),
                "hashId": hash_id,
                "locale": locale,
                "theme": theme,
            }
        )

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _driver: dash_duo.find_element("#fragment-config-output").text not in ("", "{}"),
    )

    config = json.loads(dash_duo.find_element("#fragment-config-output").text)
    assert config["fontFamily"] == "Inter, sans-serif"
    assert config["hashId"]
    assert config["locale"] == "en_US"
    assert config["theme"] == "dark"
    assert dash_duo.get_logs() == []


def test_sheet_documented_examples_render(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [sheet_basic(), sheet_table(), sheet_dynamic(), sheet_export(), sheet_events(), sheet_kpi_trend(), sheet_mini_chart()]
    )
    register_sheet_callbacks(app)

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, "canvas")) == 7)
    assert dash_duo.driver.execute_script(
        "return Array.from(document.querySelectorAll('canvas')).some((canvas) => canvas.__s2_instance__.isTableMode())"
    )
    WebDriverWait(dash_duo.driver, 30).until(lambda _driver: "rendered" in dash_duo.find_element("#sheet-events-output").text)
    assert dash_duo.driver.execute_script(
        "return typeof document.querySelector('#sheet-kpi-trend canvas').__s2_instance__.options.dataCell === 'function'"
    )
    assert dash_duo.driver.execute_script(
        """
        const sheet = document.querySelector('#sheet-mini-chart canvas').__s2_instance__;
        return sheet.options.hierarchyType === 'tree'
            && typeof sheet.options.dataSet === 'function'
            && typeof sheet.options.dataCell === 'function'
            && sheet.dataCfg.fields.rows.includes('$$extra$$')
            && sheet.facet.getDataCells().some((cell) => cell.isMultiData());
        """
    )
    assert dash_duo.get_logs() == []


def test_listy_virtual_rendering_and_imperative_scroll(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            html.Button("Scroll", id="listy-scroll-trigger"),
            dac.Listy(
                id="listy-runtime",
                items=[{"id": f"item-{index}", "children": f"Item {index}"} for index in range(500)],
                height=240,
                rowKey="id",
                virtual=True,
                classNames={"root": "test-listy-root", "item": "test-listy-item"},
            ),
            dac.ConfigProvider(
                dac.Listy(
                    items=[
                        {"id": "a-1", "children": dac.Text("Alpha"), "group": "A"},
                        {"id": "a-2", "children": dac.Text("Atom"), "group": "A"},
                        {"id": "b-1", "children": dac.Text("Beta"), "group": "B"},
                    ],
                    height=180,
                    rowKey="id",
                    group={
                        "key": {"function": "testListyGroupKey"},
                        "title": {"function": "testListyGroupTitle"},
                    },
                    sticky=True,
                    classNames={
                        "root": "test-listy-dark-root",
                        "groupHeader": "test-listy-group-header",
                    },
                ),
                theme={"algorithm": "dark"},
            ),
        ]
    )

    @app.callback(
        Output("listy-runtime", "scrollTo"),
        Input("listy-scroll-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def scroll_listy(_n_clicks):
        return {"key": "item-400", "align": "top"}

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal(".test-listy-item", "Item 0", timeout=30)

    rendered_items = dash_duo.driver.find_elements(By.CSS_SELECTOR, ".test-listy-item")
    assert 0 < len(rendered_items) < 500
    assert dash_duo.find_element(".test-listy-root") is not None
    dash_duo.wait_for_text_to_equal(".test-listy-group-header", "A (2)", timeout=30)
    scrollbar_overrides = dash_duo.driver.execute_script(
        """
        const override = (selector) => document.querySelector(selector).style
            .getPropertyValue('--rc-virtual-list-scrollbar-bg');
        return [override('.test-listy-root'), override('.test-listy-dark-root')];
        """
    )
    assert scrollbar_overrides == ["", ""]

    dash_duo.find_element("#listy-scroll-trigger").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: any("Item 400" in element.text for element in driver.find_elements(By.CSS_SELECTOR, ".test-listy-item"))
    )
    assert dash_duo.get_logs() == []


def test_listy_documented_renderers_and_infinite_loading(dash_duo):
    app = Dash(
        __name__,
        assets_folder=DOCS_ASSETS_FOLDER,
        suppress_callback_exceptions=True,
    )
    app.layout = html.Div([item_field(), grouped(), rich_item_renderer(), infinite_loading()])
    register_listy_callbacks(app)

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-listy")) == 4)

    lists = dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-listy")
    assert lists[0].find_element(By.CSS_SELECTOR, ".ant-tag").text == "Task 0"
    assert "Aaron Baker" in lists[1].text
    assert lists[1].find_element(By.CSS_SELECTOR, ".ant-avatar").text == "A"
    assert lists[1].find_element(By.CSS_SELECTOR, ".ant-listy-group-header").text == "A"
    assert "Olivia" in lists[2].text
    assert "commented on your merge request" in lists[2].text
    dash_duo.wait_for_text_to_equal("#listy-infinite-status", "50 items loaded", timeout=30)

    found_scroller = dash_duo.driver.execute_script(
        """
        const root = document.querySelectorAll('.ant-listy')[3];
        const scroller = [root, ...root.querySelectorAll('*')]
            .find((element) => element.scrollHeight > element.clientHeight + 1);
        if (!scroller) return false;
        scroller.scrollTop = scroller.scrollHeight;
        scroller.dispatchEvent(new Event('scroll', { bubbles: true }));
        return true;
        """
    )
    assert found_scroller
    dash_duo.wait_for_text_to_equal("#listy-infinite-status", "100 items loaded", timeout=30)
    assert dash_duo.get_logs() == []


def test_listy_drag_sorting_example_reorders_items():
    provider = drag_sorting()
    items = component_props(component_props(provider)["children"])["items"]
    assert [item["id"] for item in items] == list(range(20))
    assert [item["children"].index for item in items] == list(range(20))
    assert all(item["children"].handleClassName == "listy-drag-sorting-handle" for item in items)
    assert all(item["children"].elementSelector == ".ant-listy-item" for item in items)
    assert all(item["children"].dropAnimation is None for item in items)
    assert all(item["children"].transition["idle"] is False for item in items)
    assert component_props(provider)["pointerActivationDistance"] == 1
    assert component_props(provider)["axis"] == "vertical"
    assert "eventTypes" not in provider.to_plotly_json()["props"]


def test_listy_drag_sorting_example_supports_keyboard_reorder(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    app.layout = drag_sorting()
    register_listy_callbacks(app)

    dash_duo.start_server(app)
    rows = dash_duo.driver.find_elements(By.CSS_SELECTOR, ".listy-drag-sorting-list .ant-listy-item")
    assert [row.text for row in rows[:3]] == ["Item 0", "Item 1", "Item 2"]

    handle = dash_duo.wait_for_element('[data-dnd-handle="0"]', timeout=30)
    handle.send_keys(Keys.SPACE)
    handle.send_keys(Keys.ARROW_DOWN)
    handle.send_keys(Keys.SPACE)

    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            [row.text for row in driver.find_elements(By.CSS_SELECTOR, ".listy-drag-sorting-list .ant-listy-item")[:3]]
            == ["Item 1", "Item 0", "Item 2"]
        )
    )
    labels = [row.text for row in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".listy-drag-sorting-list .ant-listy-item")]
    assert len(labels) == 20
    assert len(set(labels)) == 20
    assert set(labels) == {f"Item {index}" for index in range(20)}
    assert dash_duo.get_logs() == []


def test_listy_drag_sorting_example_supports_pointer_reorder(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    app.layout = drag_sorting()
    register_listy_callbacks(app)

    dash_duo.start_server(app)
    source = dash_duo.wait_for_element('[data-dnd-handle="0"]', timeout=30)
    target = dash_duo.wait_for_element('[data-dnd-handle="2"]', timeout=30)
    row = dash_duo.driver.find_elements(By.CSS_SELECTOR, ".listy-drag-sorting-list .ant-listy-item")[0]
    assert dash_duo.driver.execute_script("return arguments[0].style.touchAction", row) != "none"
    assert dash_duo.driver.execute_script("return getComputedStyle(arguments[0]).touchAction", source) == "none"
    background = dash_duo.driver.execute_script("return getComputedStyle(arguments[0]).backgroundColor", source)
    ActionChains(dash_duo.driver).move_to_element(source).perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.execute_script("return getComputedStyle(arguments[0]).backgroundColor", source) != background
    )
    assert dash_duo.driver.execute_script("return getComputedStyle(arguments[0]).cursor", source) == "move"
    ActionChains(dash_duo.driver).move_to_element(source).click_and_hold().move_to_element(target).pause(0.2).release().perform()

    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, ".listy-drag-sorting-list .ant-listy-item")[0].text != "Item 0"
    )
    labels = [row.text for row in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".listy-drag-sorting-list .ant-listy-item")]
    assert len(labels) == 20
    assert set(labels) == {f"Item {index}" for index in range(20)}
    assert dash_duo.get_logs() == []


def test_markdown_renders_from_async_chunk_with_theme_and_sanitization(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Markdown(
        content=(
            "# Markdown heading\n\n"
            "| Name | Value |\n"
            "| --- | --- |\n"
            "| Safe | Rendered |\n\n"
            "<script>window.markdownScriptExecuted = true;</script>"
        ),
        id="markdown",
        className="x-markdown-dark",
        **cast(dict[str, Any], {"data-testid": "markdown"}),
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#markdown h1", "Markdown heading", timeout=30)
    dash_duo.wait_for_text_to_equal("#markdown tbody td", "Safe", timeout=30)

    assert dash_duo.find_element("#markdown").get_attribute("data-testid") == "markdown"
    assert "x-markdown-dark" in dash_duo.find_element("#markdown > div").get_attribute("class")
    assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, "#markdown script")
    assert dash_duo.driver.execute_script("return window.markdownScriptExecuted === true;") is False
    resources = dash_duo.driver.execute_script("return performance.getEntriesByType('resource').map((entry) => entry.name);")
    assert any("async-markdown.js" in name for name in resources)
    assert dash_duo.get_logs() == []


def test_table_summary_async_components_preserve_valid_table_nesting(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Table(
        columns=[{"title": "Value", "dataIndex": "value"}],
        dataSource=[{"key": "one", "value": "One"}],
        pagination=False,
        summary=dac.TableSummary(
            dac.TableSummaryRow(
                dac.TableSummaryCell("Total", index=0),
            ),
        ),
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("tfoot td", "Total", timeout=30)

    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    if browser_logs:
        print("\n".join(log["message"] for log in browser_logs))
    assert browser_logs == [], "table summary lazy fallbacks must not inject invalid DOM elements"


def test_icon_theme_suffixes_load_independent_async_chunks(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Icon(id="icon-outlined", icon="search-outlined"),
            html.Button("Load more icon themes", id="load-icon-themes"),
            html.Div(id="lazy-icon-themes"),
        ]
    )

    @app.callback(Output("lazy-icon-themes", "children"), Input("load-icon-themes", "n_clicks"))
    def load_icon_themes(n_clicks):
        if not n_clicks:
            return None
        return [
            dac.Icon(id="icon-filled", icon="heart-filled"),
            dac.Icon(id="icon-twotone", icon="smile-twotone"),
            dac.Icon(id="icon-rare", icon="account-book-outlined"),
            dac.Icon(id="icon-rare-filled", icon="account-book-filled"),
            dac.Icon(id="icon-rare-twotone", icon="account-book-twotone"),
            dac.Icon(icon=cast(IconName, "missing-outlined")),
            dac.Icon(icon=cast(IconName, "MenuFoldOutlined")),
        ]

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#icon-outlined.anticon-search", timeout=30)

    initial_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert any("/async-icon-outlined.js" in name for name in initial_resources)
    assert all("/async-icon-filled.js" not in name for name in initial_resources)
    assert all("/async-icon-twotone.js" not in name for name in initial_resources)

    dash_duo.find_element("#load-icon-themes").click()
    dash_duo.wait_for_element("#icon-filled.anticon-heart", timeout=30)
    dash_duo.wait_for_element("#icon-twotone.anticon-smile", timeout=30)
    dash_duo.wait_for_element("#icon-rare.anticon-account-book", timeout=30)
    dash_duo.wait_for_element("#icon-rare-filled.anticon-account-book", timeout=30)
    dash_duo.wait_for_element("#icon-rare-twotone.anticon-account-book", timeout=30)
    dash_duo.wait_for_element('[data-dac-missing-icon="missing-outlined"]', timeout=30)
    dash_duo.wait_for_element('[data-dac-missing-icon="MenuFoldOutlined"]', timeout=30)

    loaded_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    for chunk in ("async-icon-filled.js", "async-icon-twotone.js"):
        assert any(f"/{chunk}" in name for name in loaded_resources)
    assert all(not re.search(r"/async-icon-(?:outlined|filled|twotone)-\d+\.js", name) for name in loaded_resources)
    assert dash_duo.get_logs() == []


def test_json_navigation_nodes_do_not_forward_internal_event_keys(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Menu(
                items=[
                    {
                        "type": "group",
                        "label": "Group",
                        "children": [{"label": "Grouped item", "key": "grouped-item"}],
                    },
                    {
                        "label": "Submenu",
                        "key": "submenu",
                        "children": [{"label": "Submenu item", "key": "submenu-item"}],
                    },
                ],
                mode="inline",
            ),
            dac.Tree(treeData=[{"title": "Tree node", "key": "tree-node"}]),
            make_case("TreeSelectNode"),
        ]
    )

    dash_duo.start_server(app, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    dash_duo.wait_for_text_to_equal(".ant-menu-item-group-title", "Group", timeout=30)

    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    if browser_logs:
        print("\n".join(log["message"] for log in browser_logs))
    event_key_logs = [log for log in browser_logs if "eventKey" in log["message"]]
    assert event_key_logs == [], "rc-menu and rc-tree internal eventKey props must not reach native DOM nodes"


def test_date_picker_and_range_picker_render_all_picker_modes(dash_duo):
    picker_types: list[Literal["date", "month", "week", "year", "quarter"]] = ["date", "month", "week", "year", "quarter"]
    picker_values = {
        "date": "2026-07-23",
        "month": "2026-07",
        "week": "2026-30周",
        "year": "2026",
        "quarter": "2026-Q3",
    }
    app = Dash(__name__)
    app.layout = html.Div(
        [dac.DatePicker(id=f"date-{picker}", picker=picker, value=picker_values[picker]) for picker in picker_types]
        + [
            dac.DateRangePicker(
                id=f"date-range-{picker}",
                picker=picker,
                value=[picker_values[picker], picker_values[picker]],
            )
            for picker in picker_types
        ]
    )

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-picker")) == 10,
    )

    input_values = [
        element.get_attribute("value") for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-picker-input input")
    ]
    assert "Invalid Date" not in input_values
    assert input_values.count("2026-30周") == 3
    assert input_values.count("2026-Q3") == 3, input_values

    for picker in ("week", "quarter"):
        dash_duo.find_element(f"#date-{picker}").click()
        popup = WebDriverWait(dash_duo.driver, 5).until(
            lambda driver, picker=picker: next(
                (
                    element
                    for element in driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown")
                    if element.is_displayed() and element.find_elements(By.CSS_SELECTOR, f".ant-picker-{picker}-panel")
                ),
                False,
            ),
        )
        assert isinstance(popup, WebElement)
        selectable_cells = popup.find_elements(
            By.CSS_SELECTOR,
            ".ant-picker-cell-in-view:not(.ant-picker-cell-disabled)",
        )
        selectable_cells[-1].find_element(By.CSS_SELECTOR, ".ant-picker-cell-inner").click()
        WebDriverWait(dash_duo.driver, 5).until(
            lambda _driver, picker=picker: (
                dash_duo.find_element(f"#date-{picker}").get_attribute("value") not in ("", "Invalid Date")
            ),
        )

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_date_picker_locale_defaults_and_config_provider_override(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.DatePicker(id="locale-default-date", picker="week", value="2026-30周"),
            dac.DateRangePicker(
                id="locale-default-range",
                picker="week",
                value=["2026-30周", "2026-31周"],
            ),
            dac.ConfigProvider(
                html.Div(
                    [
                        dac.DatePicker(id="locale-en-date", picker="week", value="2026-30th"),
                        dac.DateRangePicker(
                            id="locale-en-range",
                            picker="week",
                            value=["2026-30th", "2026-31st"],
                        ),
                    ]
                ),
                locale="en-us",
            ),
        ]
    )

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-picker-input input")) == 6,
    )

    input_values = [
        element.get_attribute("value") for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-picker-input input")
    ]
    assert input_values == [
        "2026-30周",
        "2026-30周",
        "2026-31周",
        "2026-30th",
        "2026-30th",
        "2026-31st",
    ]

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_auto_complete_named_functions_and_boolean_search_button_render(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.AutoComplete(
                id="named-filter-auto-complete",
                options=[
                    {"value": "Burns Bay Road"},
                    {"value": "Downing Street"},
                ],
                showSearch={"filterOption": {"function": "autoComplete.caseInsensitive"}},
                styles={"function": "autoComplete.semanticStyles"},
                variant="filled",
                style={"width": 200},
            ),
            dac.SearchInput(id="boolean-search-button", enterButton=True),
            dac.AutoComplete(
                dac.TextAreaInput(
                    id="custom-auto-complete-textarea",
                    className="custom",
                    placeholder="input here",
                    style={"height": 50},
                ),
                id="custom-auto-complete",
                options=[],
                style={"width": 200},
            ),
            dac.AutoComplete(
                dac.SearchInput(
                    id="certain-category-input",
                    size="large",
                    placeholder="input here",
                ),
                id="certain-category-auto-complete",
                options=[
                    {
                        "label": "Libraries",
                        "options": [
                            {"value": "AntDesign", "label": "AntDesign"},
                            {"value": "AntDesign UI", "label": "AntDesign UI"},
                        ],
                    }
                ],
                popupMatchSelectWidth=500,
                style={"width": 250},
            ),
            dac.AutoComplete(
                dac.SearchInput(
                    id="matching-popup-input",
                    size="large",
                    placeholder="input here",
                ),
                id="matching-popup-auto-complete",
                options=[{"value": "matching width", "label": "matching width"}],
                popupMatchSelectWidth=True,
                style={"width": 300, "maxWidth": "100%"},
            ),
        ]
    )

    @app.callback(
        Output("certain-category-input", "value"),
        Input("certain-category-auto-complete", "selectedValue"),
        prevent_initial_call=True,
    )
    def sync_certain_category_value(selected_value):
        return selected_value

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#react-entry-point", timeout=30)
    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    assert browser_logs == [], "\n".join(log["message"] for log in browser_logs)

    dash_duo.wait_for_element("#boolean-search-button", timeout=30)
    custom_textarea = dash_duo.wait_for_element("#custom-auto-complete-textarea", timeout=30)
    custom_textarea.click()
    custom_input_styles = dash_duo.driver.execute_script(
        """
        const textarea = arguments[0];
        const select = textarea.closest(".ant-select");
        return {
            textareaRect: textarea.getBoundingClientRect().toJSON(),
            selectRect: select.getBoundingClientRect().toJSON(),
            selectBoxShadow: getComputedStyle(select).boxShadow,
        };
        """,
        custom_textarea,
    )
    assert custom_input_styles["textareaRect"]["width"] == custom_input_styles["selectRect"]["width"] == 200
    assert custom_input_styles["textareaRect"]["height"] == custom_input_styles["selectRect"]["height"] == 50
    assert custom_input_styles["selectBoxShadow"] == "none"

    dash_duo.find_element("#named-filter-auto-complete").send_keys("burns")
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: any(
            "Burns Bay Road" in element.text for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-item-option")
        ),
    )

    certain_input = dash_duo.find_element("#certain-category-input")
    certain_input.click()
    certain_option = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-item-option")
                if element.is_displayed() and element.text == "AntDesign"
            ),
            False,
        ),
    )
    assert isinstance(certain_option, WebElement)
    certain_option.click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: dash_duo.find_element("#certain-category-input").get_attribute("value") == "AntDesign",
    )

    matching_input = dash_duo.find_element("#matching-popup-input")
    matching_input.click()
    matching_popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-dropdown")
                if element.is_displayed() and "matching width" in element.text
            ),
            False,
        ),
    )
    matching_widths = dash_duo.driver.execute_script(
        """
        return [
            arguments[0].closest(".ant-input-search").getBoundingClientRect().width,
            arguments[1].getBoundingClientRect().width,
        ];
        """,
        matching_input,
        matching_popup,
    )
    assert abs(matching_widths[0] - matching_widths[1]) <= 1
    assert dash_duo.get_logs() == []


def test_cascader_named_functions_custom_trigger_and_dash_state(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    options = [
        {
            "value": "zhejiang",
            "label": "Zhejiang",
            "children": [
                {
                    "value": "hangzhou",
                    "label": "Hangzhou",
                    "children": [{"value": "xihu", "label": "West Lake"}],
                }
            ],
        }
    ]
    app.layout = html.Div(
        [
            dac.Cascader(
                id="function-cascader",
                options=options,
                allowClear={"clearIcon": dac.Icon(icon="close-circle-outlined")},
                showSearch={
                    "filter": {"function": "cascader.filter"},
                    "searchIcon": dac.Icon(icon="search-outlined"),
                },
                styles={"function": "cascader.semanticStyles"},
                variant="filled",
                searchValue="",
                selectedOptions=[],
                style={"width": 240},
            ),
            dac.Cascader(
                dac.Link("Change city", id="custom-cascader-trigger-link"),
                id="custom-cascader-trigger",
                options=[{**options[0], "label": dac.Text("Zhejiang")}],
                selectedOptions=[],
            ),
            dac.Cascader(
                id="multiple-cascader",
                options=options,
                multiple=True,
                showSearch=True,
                selectedOptions=[],
                style={"width": 240},
            ),
            html.Div(
                dac.CascaderPanel(
                    id="multiple-cascader-panel",
                    options=options,
                    multiple=True,
                    selectedOptions=[],
                ),
                id="multiple-cascader-panel-container",
            ),
            html.Pre(id="cascader-render-state"),
            html.Pre(id="multiple-cascader-render-state"),
            html.Pre(id="multiple-cascader-panel-render-state"),
        ]
    )

    @app.callback(
        Output("cascader-render-state", "children"),
        Input("function-cascader", "value"),
        Input("function-cascader", "selectedOptions"),
    )
    def show_state(value, selected_options):
        return json.dumps(
            {
                "value": value,
                "selectedOptions": selected_options,
            }
        )

    @app.callback(
        Output("multiple-cascader-render-state", "children"),
        Input("multiple-cascader", "selectedOptions"),
    )
    def show_multiple_state(selected_options):
        return json.dumps(selected_options)

    @app.callback(
        Output("multiple-cascader-panel-render-state", "children"),
        Input("multiple-cascader-panel", "selectedOptions"),
    )
    def show_multiple_panel_state(selected_options):
        return json.dumps(selected_options)

    dash_duo.start_server(app)
    cascader = dash_duo.wait_for_element("#function-cascader", timeout=30)
    cascader.click()
    cascader.send_keys("west")
    option = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-cascader-menu-item")
                if element.is_displayed() and "West Lake" in element.text
            ),
            False,
        )
    )
    assert isinstance(option, WebElement)
    option.click()

    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: '"value": ["zhejiang", "hangzhou", "xihu"]' in driver.find_element(By.ID, "cascader-render-state").text
    )
    state = json.loads(dash_duo.find_element("#cascader-render-state").text)
    assert [option["value"] for option in state["selectedOptions"]] == [
        "zhejiang",
        "hangzhou",
        "xihu",
    ]

    multiple_cascader = dash_duo.find_element("#multiple-cascader")
    multiple_cascader.click()
    multiple_cascader.send_keys("west")
    multiple_option = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-cascader-menu-item")
                if element.is_displayed() and "West Lake" in element.text
            ),
            False,
        )
    )
    assert isinstance(multiple_option, WebElement)
    multiple_option.find_element(By.CSS_SELECTOR, ".ant-cascader-checkbox").click()

    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.find_element(By.ID, "multiple-cascader-render-state").text not in {"", "[]"}
    )
    multiple_state = json.loads(dash_duo.find_element("#multiple-cascader-render-state").text)
    assert [[option["value"] for option in path] for path in multiple_state] == [["zhejiang"]]

    panel = dash_duo.find_element("#multiple-cascader-panel-container")
    panel.find_element(By.CSS_SELECTOR, ".ant-cascader-checkbox").click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.find_element(By.ID, "multiple-cascader-panel-render-state").text not in {"", "[]"}
    )
    panel_state = json.loads(dash_duo.find_element("#multiple-cascader-panel-render-state").text)
    assert [[option["value"] for option in path] for path in panel_state] == [["zhejiang"]]

    dash_duo.find_element("#custom-cascader-trigger-link").click()
    browser_logs = dash_duo.get_logs()
    assert browser_logs == [], "\n".join(log["message"] for log in browser_logs)
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: any(
            element.is_displayed() and "Zhejiang" in element.text
            for element in driver.find_elements(By.CSS_SELECTOR, ".ant-cascader-menus")
        )
    )


def test_date_picker_function_format_and_extra_footer(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.DatePicker(
                id="custom-format-date",
                value="2015-01-01",
                format={"function": "datePicker.customFormat"},
                renderExtraFooter={"function": "datePicker.renderExtraFooter"},
            ),
            dac.DatePicker(
                id="format-list-date",
                value="01/01/2015",
                format=["DD/MM/YYYY", "DD/MM/YY", "DD-MM-YYYY", "DD-MM-YY"],
            ),
            html.Div(
                [
                    dac.DatePicker(
                        disabledDate={"function": "datePicker.disablePastDate"},
                        disabledTime={"function": "datePicker.disabledDateTime"},
                    ),
                    dac.DatePicker(
                        picker="month",
                        disabledDate={"function": "datePicker.disablePastMonth"},
                    ),
                    dac.DateRangePicker(
                        disabledDate={"function": "datePicker.disablePastDate"},
                        disabledTime={"function": "datePicker.disabledRangeTime"},
                    ),
                    dac.DateRangePicker(
                        disabledDate={"function": "datePicker.disabled7Days"},
                    ),
                    dac.DateRangePicker(
                        picker="month",
                        disabledDate={"function": "datePicker.disabled6Months"},
                    ),
                    dac.DatePicker(
                        classNames={"function": "datePicker.semanticClassNames"},
                        styles={"function": "datePicker.semanticStyles"},
                    ),
                ],
                style={"display": "none"},
            ),
            html.Pre(id="custom-format-value"),
        ]
    )

    @app.callback(Output("custom-format-value", "children"), Input("custom-format-date", "value"))
    def show_custom_format_value(value):
        return value

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#custom-format-value", "2015-01-01", timeout=30)
    assert dash_duo.find_element("#custom-format-date").get_attribute("value") == "custom format: 2015/01/01"
    assert dash_duo.find_element("#format-list-date").get_attribute("value") == "01/01/2015"

    dash_duo.find_element("#custom-format-date").click()
    popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown") if element.is_displayed()),
            False,
        ),
    )
    assert isinstance(popup, WebElement)
    footer_text = popup.find_element(By.CSS_SELECTOR, ".ant-picker-footer-extra .ant-typography")
    assert footer_text.text == "额外的页脚内容"
    assert "ant-typography-secondary" in footer_text.get_attribute("class")
    cells = popup.find_elements(By.CSS_SELECTOR, ".ant-picker-cell-in-view .ant-picker-cell-inner")
    cells[-1].click()

    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: dash_duo.find_element("#custom-format-value").text != "2015-01-01",
    )
    callback_value = dash_duo.find_element("#custom-format-value").text
    assert callback_value.startswith("2015-")
    assert not callback_value.startswith("custom format:")
    assert dash_duo.find_element("#custom-format-date").get_attribute("value").startswith("custom format: 2015/")

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_button_defaults_global_config_and_semantic_functions(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Button("按钮", id="global-button"),
                dac.Button(
                    "Styled",
                    id="function-button",
                    classNames={"function": "testButtonClassNames"},
                    styles={"function": "testButtonStyles"},
                ),
                dac.Button("Solid", id="solid-button", variant="solid"),
                dac.Button("Loading", id="global-loading-button", loading=True),
            ]
        ),
        button={
            "autoInsertSpace": False,
            "shape": "round",
            "loadingIcon": dac.Icon(icon="smile-outlined"),
        },
    )

    dash_duo.start_server(app)
    global_button = dash_duo.wait_for_element("#global-button", timeout=30)
    assert "ant-btn-default" in global_button.get_attribute("class")
    assert "ant-btn-round" in global_button.get_attribute("class")
    assert "ant-btn-two-chinese-chars" not in global_button.get_attribute("class")

    function_button = dash_duo.find_element("#function-button")
    assert "test-button-function-root" in function_button.get_attribute("class")
    assert function_button.value_of_css_property("border-radius") == "17px"
    assert function_button.find_element(By.CSS_SELECTOR, ".test-button-function-content").text == "Styled"

    solid_button = dash_duo.find_element("#solid-button")
    assert "ant-btn-color-primary" in solid_button.get_attribute("class")
    assert "ant-btn-variant-solid" in solid_button.get_attribute("class")

    dash_duo.wait_for_element("#global-loading-button .anticon-smile", timeout=30)

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_config_provider_applies_theme_size_disabled_and_direction(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.ConfigProvider(
                dac.Button("Themed", id="config-themed-button", type="primary"),
                theme={
                    "algorithm": ["dark", "compact"],
                    "token": {"colorPrimary": "#00b96b"},
                },
            ),
            dac.ConfigProvider(
                dac.Button("Configured", id="config-context-button"),
                componentDisabled=True,
                componentSize="large",
                direction="rtl",
            ),
        ]
    )

    dash_duo.start_server(app)
    themed_button = dash_duo.wait_for_element("#config-themed-button", timeout=30)
    context_button = dash_duo.wait_for_element("#config-context-button", timeout=30)

    themed_color = themed_button.value_of_css_property("background-color")
    assert themed_color == "rgba(3, 160, 94, 1)"
    assert themed_button.size["height"] < context_button.size["height"]
    assert context_button.get_attribute("disabled") == "true"
    assert "ant-btn-lg" in context_button.get_attribute("class")
    assert "ant-btn-rtl" in context_button.get_attribute("class")
    assert dash_duo.get_logs() == []


def test_happy_provider_applies_button_interaction_effect(dash_duo):
    app = Dash(__name__)
    app.layout = dac.HappyProvider(dac.Button("Happy Work", id="happy-work-button", type="primary"))

    dash_duo.start_server(app)
    button = dash_duo.wait_for_element("#happy-work-button", timeout=30)
    button.click()

    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: driver.execute_script(
            "return Array.from(arguments[0].attributes).some(a => a.name.startsWith('data-happy-wave-target-'));",
            button,
        )
    )
    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, ".happy-wave")
    )

    time.sleep(0.7)
    assert dash_duo.get_logs() == []


def test_config_provider_supports_custom_wave_effects(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.ConfigProvider(
                dac.Button("Disabled", id="wave-disabled", type="primary"),
                wave={"disabled": True},
            ),
            dac.ConfigProvider(
                dac.Button("Inset", id="wave-inset", type="primary"),
                wave={"showEffect": {"function": "wave.showInsetEffect"}},
            ),
            dac.ConfigProvider(
                dac.Button("Shake", id="wave-shake", type="primary"),
                wave={"showEffect": {"function": "wave.showShakeEffect"}},
            ),
        ]
    )

    dash_duo.start_server(app)

    disabled_button = dash_duo.wait_for_element("#wave-disabled", timeout=30)
    disabled_button.click()
    assert not disabled_button.find_elements(By.CSS_SELECTOR, ".dash-ant-wave-inset-holder")

    inset_button = dash_duo.find_element("#wave-inset")
    inset_button.click()
    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, "#wave-inset .dash-ant-wave-inset-dot")
    )

    shake_button = dash_duo.find_element("#wave-shake")
    shake_button.click()
    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: "rotate(" in (driver.find_element(By.ID, "wave-shake").get_attribute("style") or "")
    )

    time.sleep(1.3)
    assert not inset_button.find_elements(By.CSS_SELECTOR, ".dash-ant-wave-inset-holder")
    assert shake_button.value_of_css_property("transform") == "none"
    assert dash_duo.get_logs() == []


def test_divider_defaults_and_semantic_function_references_render(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.Divider("Default", id="divider-default"),
            dac.Divider(
                "Class function",
                id="divider-class-function",
                titlePlacement="start",
                classNames={"function": "divider.classNames"},
            ),
            dac.Divider(
                "Style function",
                id="divider-style-function",
                size="small",
                styles={"function": "divider.styles"},
            ),
            dac.Divider("Dotted", id="divider-dotted", variant="dotted"),
            dac.Divider(
                "Orientation wins",
                id="divider-orientation",
                type="vertical",
                orientation="horizontal",
                titlePlacement="end",
                styles={"content": {"margin": "0 24px"}},
            ),
            dac.Divider(id="divider-vertical", vertical=True),
        ]
    )

    dash_duo.start_server(app)
    default = dash_duo.wait_for_element("#divider-default", timeout=30)
    class_function = dash_duo.wait_for_element("#divider-class-function", timeout=30)
    style_function = dash_duo.wait_for_element("#divider-style-function", timeout=30)
    dotted = dash_duo.wait_for_element("#divider-dotted", timeout=30)
    orientation = dash_duo.wait_for_element("#divider-orientation", timeout=30)
    vertical = dash_duo.wait_for_element("#divider-vertical", timeout=30)

    assert "ant-divider-plain" not in default.get_attribute("class")
    assert "divider-function-root" in class_function.get_attribute("class")
    assert "!border-blue-500" in class_function.find_element(By.CSS_SELECTOR, ".ant-divider-rail").get_attribute("class")
    assert "text-blue-600" in class_function.find_element(By.CSS_SELECTOR, ".ant-divider-inner-text").get_attribute("class")
    assert style_function.value_of_css_property("opacity") == "0.6"
    rail_color = style_function.find_element(By.CSS_SELECTOR, ".ant-divider-rail").value_of_css_property("border-color")
    content_color = style_function.find_element(By.CSS_SELECTOR, ".ant-divider-inner-text").value_of_css_property("color")
    assert rail_color in {"rgb(22, 119, 255)", "rgba(22, 119, 255, 1)"}
    assert content_color in {"rgb(22, 119, 255)", "rgba(22, 119, 255, 1)"}
    assert "ant-divider-dotted" in dotted.get_attribute("class")
    assert "ant-divider-horizontal" in orientation.get_attribute("class")
    assert orientation.find_element(By.CSS_SELECTOR, ".ant-divider-inner-text").value_of_css_property("margin-right") == "24px"
    assert "ant-divider-vertical" in vertical.get_attribute("class")
    assert dash_duo.get_logs() == []


def test_flex_global_vertical_orientation_and_css_gap_render(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Flex([html.Span("One"), html.Span("Two")], id="flex-global"),
                dac.Flex(
                    [html.Span("One"), html.Span("Two")],
                    id="flex-horizontal",
                    orientation="horizontal",
                ),
                dac.Flex(
                    [html.Span("One"), html.Span("Two")],
                    id="flex-css-gap",
                    gap="2rem",
                    component="section",
                ),
            ]
        ),
        flex={"vertical": True},
    )

    dash_duo.start_server(app)
    global_flex = dash_duo.wait_for_element("#flex-global", timeout=30)
    horizontal = dash_duo.wait_for_element("#flex-horizontal", timeout=30)
    css_gap = dash_duo.wait_for_element("#flex-css-gap", timeout=30)

    assert "ant-flex-vertical" in global_flex.get_attribute("class")
    assert "ant-flex-vertical" not in horizontal.get_attribute("class")
    assert css_gap.tag_name == "section"
    assert css_gap.value_of_css_property("gap") == "32px"
    assert dash_duo.get_logs() == []


def test_color_picker_switching_to_gradient_keeps_structured_dash_value(dash_duo):
    app = Dash(__name__)
    gradient = [
        {"color": "rgb(16, 142, 233)", "percent": 0},
        {"color": "rgb(135, 208, 104)", "percent": 100},
    ]
    app.layout = html.Div(
        [
            dac.ColorPicker(
                id="color-picker-gradient-mode",
                defaultValue=gradient,
                mode=["single", "gradient"],
                allowClear=True,
                showText=True,
            ),
            html.Pre(id="color-picker-gradient-value"),
        ]
    )

    @app.callback(
        Output("color-picker-gradient-value", "children"),
        Input("color-picker-gradient-mode", "value"),
    )
    def show_gradient_value(value):
        return json.dumps(value)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#color-picker-gradient-mode", timeout=30).click()
    dash_duo.wait_for_element(".ant-segmented-item", timeout=10)
    mode_items = dash_duo.find_elements(".ant-segmented-item")
    assert len(mode_items) == 2
    mode_items[0].click()
    dash_duo.wait_for_contains_text("#color-picker-gradient-value", "rgb")
    mode_items = dash_duo.find_elements(".ant-segmented-item")
    mode_items[-1].click()
    dash_duo.wait_for_contains_text("#color-picker-gradient-value", '"percent": 100')
    value = json.loads(dash_duo.wait_for_element("#color-picker-gradient-value").text)
    assert value == [
        {"color": "rgb(16,142,233)", "percent": 0},
        {"color": "rgb(135,208,104)", "percent": 100},
    ]
    assert dash_duo.get_logs() == []


def test_color_picker_clear_emits_none_instead_of_transparent_black(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.ColorPicker(id="color-picker-clear-value", value="#1677ff", allowClear=True),
            html.Pre(id="color-picker-cleared-output"),
        ]
    )

    @app.callback(
        Output("color-picker-cleared-output", "children"),
        Input("color-picker-clear-value", "value"),
    )
    def show_cleared_value(value):
        return json.dumps(value)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#color-picker-clear-value", timeout=30).click()
    dash_duo.wait_for_element('[aria-label="Clear color"]', timeout=10).click()
    dash_duo.wait_for_text_to_equal("#color-picker-cleared-output", "null")
    assert dash_duo.get_logs() == []


def test_color_picker_named_renderers_and_dash_state_events(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.ColorPicker(
                id="color-picker-events",
                value="#1677ff",
                open=False,
                showText={"function": "colorPicker.customText"},
                panelRender={"function": "colorPicker.titlePanelRender"},
                presets=[{"label": "Recommended", "colors": ["#52c41a"]}],
                completeValue="#1677ff",
            ),
            dac.ColorPicker(
                id="color-picker-horizontal-panel",
                defaultValue="#1677ff",
                styles={"popupOverlayInner": {"width": 480}},
                presets=[
                    {"label": "primary", "key": "primary", "colors": ["#1677ff"]},
                    {"label": "red", "key": "red", "colors": ["#f5222d"]},
                ],
                panelRender={"function": "colorPicker.horizontalPanelRender"},
            ),
            html.Pre(id="color-picker-events-output"),
        ]
    )

    @app.callback(
        Output("color-picker-events-output", "children"),
        Input("color-picker-events", "value"),
        Input("color-picker-events", "completeValue"),
        Input("color-picker-events", "open"),
    )
    def show_color_picker_events(value, complete_value, open_):
        return json.dumps(
            {
                "value": value,
                "completeValue": complete_value,
                "open": open_,
            }
        )

    dash_duo.start_server(app)
    trigger = dash_duo.wait_for_element("#color-picker-events", timeout=30)
    assert "自定义文本" in trigger.text
    trigger.click()
    dash_duo.wait_for_contains_text("#color-picker-events-output", '"open": true')
    dash_duo.wait_for_contains_text("body", "颜色选择器")
    dash_duo.wait_for_element(".ant-color-picker-presets-color", timeout=10).click()
    dash_duo.wait_for_contains_text("#color-picker-events-output", '"value": "rgb(82,196,26)"')
    dash_duo.wait_for_contains_text("#color-picker-events-output", '"completeValue": "rgb(82,196,26)"')
    dash_duo.wait_for_element("#color-picker-horizontal-panel", timeout=10).click()
    dash_duo.wait_for_contains_text("body", "primary")
    dash_duo.wait_for_contains_text("body", "red")
    dash_duo.wait_for_element('[role="separator"]', timeout=10)
    assert dash_duo.driver.execute_script(
        """
        let node = document.querySelector('[role="separator"]');
        let maxWidth = 0;
        while (node && node !== document.body) {
            maxWidth = Math.max(maxWidth, node.getBoundingClientRect().width);
            node = node.parentElement;
        }
        return maxWidth > 400;
        """
    )
    assert dash_duo.get_logs() == []
