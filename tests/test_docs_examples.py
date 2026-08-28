import ast
import json
import time
from pathlib import Path

from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from docs import create_app
from docs.content.documents import _api_table
from docs.examples import DEMOS
from docs.examples.extensions.echarts import (
    MARKET_DATES,
    MARKET_PRICES,
    _bar_options,
    _bloomberg_options,
    bloomberg_style,
)
from docs.examples.extensions.infographic import DEMOS as INFOGRAPHIC_DEMOS
from docs.examples.extensions.markdown import DEMOS as MARKDOWN_DEMOS
from docs.examples.extensions.markdown import THEME_CALLBACK_JS, theme_switching
from docs.examples.extensions.s2 import DEMOS as S2_DEMOS
from docs.examples.extensions.s2 import _linked_chart_options, _linked_sales
from docs.examples.feedback.actions import DOWNLOAD_CALLBACK, browser_action
from docs.examples.general.float_button import back_top as float_button_back_top
from docs.examples.general.float_button import register_callbacks as register_float_button_callbacks
from docs.examples.general.icon import DEMOS as ICON_DEMOS
from docs.examples.navigation.pagination import custom_size_changer
from docs.examples.navigation.tabs import overflow_popup
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT
from docs.i18n import localize_component


def test_docs_bundle_registers_every_example_function_prop():
    root = Path(__file__).parents[1]
    bundle = (root / "docs" / "assets" / "js" / "bundle.js").read_text(encoding="utf-8")
    registered = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(bundle)}
    referenced = {
        match.group("reference") for demo in DEMOS.values() for match in FUNCTION_REFERENCE.finditer(demo.python_source)
    }

    assert referenced <= registered, sorted(referenced - registered)


def test_infographic_document_references_every_registered_demo():
    root = Path(__file__).parents[1]
    document = (root / "docs" / "markdown" / "extensions" / "infographic.md").read_text(encoding="utf-8")

    for demo in INFOGRAPHIC_DEMOS:
        assert f"<!-- demo:{demo.id} -->" in document


def test_docs_prism_nodes_do_not_pin_light_or_dark_theme():
    root = Path(__file__).parents[1]

    for path in (root / "docs").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if not (
                isinstance(node.func.value, ast.Name) and node.func.value.id == "dac" and node.func.attr == "Prism"
            ):
                continue
            theme = next((keyword.value for keyword in node.keywords if keyword.arg == "theme"), None)
            if isinstance(theme, ast.Constant):
                assert theme.value == "system", f"{path}:{node.lineno} pins Prism theme to {theme.value!r}"


def test_docs_callback_output_collapse_items_force_render():
    root = Path(__file__).parents[1]

    for path in (root / "docs" / "examples").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Dict):
                continue
            item = {
                key.value: value
                for key, value in zip(node.keys, node.values, strict=True)
                if isinstance(key, ast.Constant) and isinstance(key.value, str)
            }
            label = item.get("label")
            if not (isinstance(label, ast.Constant) and label.value == "回调输出"):
                continue
            force_render = item.get("forceRender")
            assert isinstance(force_render, ast.Constant) and force_render.value is True, (
                f"{path}:{node.lineno} callback output must set forceRender=True"
            )


def test_docs_callback_output_collapse_label_is_translated_to_english():
    collapse = dac.Collapse(items=[{"key": "callback-output", "label": "回调输出"}])

    localized = localize_component(collapse, "en-us")

    assert localized.items[0]["label"] == "Callback Output"


def test_markdown_theme_example_defaults_to_docs_dark_algorithm(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        theme_switching(),
        id="usage-config-provider",
        theme={"algorithm": "dark"},
    )
    app.clientside_callback(
        THEME_CALLBACK_JS,
        Output("markdown-theme-provider", "theme"),
        Output("markdown-theme-mode", "value"),
        Output("markdown-theme-container", "style"),
        Input("markdown-theme-mode", "value"),
        Input("usage-config-provider", "theme"),
    )

    dash_duo.start_server(app)
    selected = dash_duo.wait_for_element("#markdown-theme-mode .ant-segmented-item-selected", timeout=30)
    container = dash_duo.find_element("#markdown-theme-container")

    assert selected.text == "暗色"
    assert (
        dash_duo.driver.execute_script(
            "return getComputedStyle(arguments[0]).backgroundColor",
            container,
        )
        == "rgb(20, 20, 20)"
    )
    assert dash_duo.get_logs() == []


def test_markdown_theme_example_source_includes_clientside_callback():
    demo = next(item for item in MARKDOWN_DEMOS if item.id == "markdown-theme")

    assert "app.clientside_callback(" in demo.python_source
    assert 'Output("markdown-theme-provider", "theme")' in demo.python_source
    assert 'Input("usage-config-provider", "theme")' in demo.python_source


def test_s2_document_references_every_registered_demo():
    root = Path(__file__).parents[1]
    document = (root / "docs" / "markdown" / "extensions" / "s2.md").read_text(encoding="utf-8")

    for demo in S2_DEMOS:
        assert f"<!-- demo:{demo.id} -->" in document


def test_s2_linked_example_filters_by_compact_cell_query():
    data, title = _linked_sales(
        {
            "rowQuery": {"province": "浙江", "city": "杭州"},
            "colQuery": {"category": "家具", "type": "桌子"},
        }
    )
    options = _linked_chart_options(data)

    assert title == "浙江 / 杭州 / 家具 / 桌子"
    assert len(data) == 1
    assert options["data"] == [
        {"label": "杭州 · 桌子", "metric": "销售额", "value": 7789},
        {"label": "杭州 · 桌子", "metric": "利润", "value": 2367},
    ]


def test_navigation_function_prop_examples_render_from_docs_bundle(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "docs" / "assets"))
    app.layout = html.Div([custom_size_changer(), overflow_popup()])

    dash_duo.start_server(app)
    size_changer = dash_duo.wait_for_element(
        ".ant-pagination-options-size-changer",
        timeout=30,
    )
    assert size_changer.tag_name == "select"

    dash_duo.wait_for_element(".ant-tabs-nav-more", timeout=30).click()
    popup = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-tabs-dropdown")
                if element.is_displayed()
            ),
            False,
        )
    )
    assert "更多标签页" in popup.text, popup.get_attribute("outerHTML")
    assert dash_duo.get_logs() == []


def test_button_download_example_includes_flask_link():
    link_button = browser_action().children[1]

    assert link_button.type == "link"
    assert link_button.href == "/api/button-download"
    assert link_button.target == "_blank"
    assert '@server.get("/api/button-download")' in DOWNLOAD_CALLBACK
    assert "app.backend" not in DOWNLOAD_CALLBACK
    assert "app.server" not in DOWNLOAD_CALLBACK


def test_button_flask_download_route():
    server = create_app({"TESTING": True})

    response = server.test_client().get("/api/button-download")

    assert response.status_code == 200
    assert response.data == b"Generated by a Flask download route."
    assert response.mimetype == "text/plain"
    assert response.headers["Content-Disposition"] == ("attachment; filename=dash-ant-design-server-example.txt")


def test_float_button_back_top_example_reports_clicks(dash_duo):
    app = Dash(__name__)
    app.layout = float_button_back_top()
    register_float_button_callbacks(app)

    dash_duo.start_server(app)
    scroll_container = dash_duo.wait_for_element("#float-button-back-top-scroll", timeout=30)
    dash_duo.driver.execute_script(
        "arguments[0].style.height = '256px';"
        "arguments[0].style.overflowY = 'auto';"
        "arguments[0].scrollTop = arguments[0].scrollHeight;"
        "arguments[0].dispatchEvent(new Event('scroll'));",
        scroll_container,
    )
    back_top = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, "#float-button-back-top-trigger")
                if element.is_displayed()
            ),
            False,
        )
    )
    back_top.click()

    dash_duo.wait_for_text_to_equal("#float-button-back-top-output", "n_clicks: 1", timeout=10)


def test_api_table_cells_use_single_line_overflow_tooltips():
    table = _api_table("Button").children[1]

    assert table.tableLayout == "fixed"
    assert all(column["ellipsis"] == {"showTitle": False} for column in table.columns)
    assert all(column["render"] == {"function": "docs.apiTableCell"} for column in table.columns)


def test_icon_examples_show_factory_imports_and_asset_images():
    demos = {demo.id: demo for demo in ICON_DEMOS}
    factory_source = demos["icon-factories"].python_source
    svg_source = demos["icon-custom-svg"].python_source

    assert factory_source.startswith("from dash_antd_components.icons import ")
    assert "HomeOutlined" in factory_source.splitlines()[0]
    assert "StarFilled" in factory_source.splitlines()[0]
    assert svg_source.startswith("from dash import get_asset_url, html")
    assert 'src=get_asset_url("images/heart.svg")' in svg_source
    assert 'src=get_asset_url("images/panda.svg")' in svg_source
    assert "dac.Icon(\n            html.Img(" in svg_source
    assert (Path(__file__).parents[1] / "docs" / "assets" / "images" / "heart.svg").is_file()
    assert (Path(__file__).parents[1] / "docs" / "assets" / "images" / "panda.svg").is_file()


def test_echarts_bar_example_reserves_space_for_bottom_legend():
    options = _bar_options()

    assert options["legend"]["bottom"] == 0
    assert options["grid"]["bottom"] >= 72
    assert options["grid"]["containLabel"] is True


def test_echarts_bloomberg_example_uses_linked_price_and_volume_grids():
    options = _bloomberg_options()

    assert options["backgroundColor"] == "#050505"
    assert options["axisPointer"]["link"] == [{"xAxisIndex": "all"}]
    assert options["dataZoom"][0]["xAxisIndex"] == [0, 1]
    assert len(options["grid"]) == len(options["xAxis"]) == len(options["yAxis"]) == 2
    assert options["series"][0]["data"] == MARKET_PRICES
    assert len(options["series"][1]["data"]) == len(MARKET_DATES)
    assert {item["itemStyle"]["color"] for item in options["series"][1]["data"]} == {"#00c853", "#ff3d57"}


def test_echarts_bloomberg_example_renders(dash_duo):
    app = Dash(__name__)
    app.layout = bloomberg_style()

    dash_duo.start_server(app)
    canvas = dash_duo.wait_for_element("canvas", timeout=30)
    assert canvas.size["width"] > 600
    assert canvas.size["height"] >= 500
    orange_pixels = dash_duo.driver.execute_script(
        "const canvas = arguments[0];"
        "const pixels = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;"
        "let count = 0;"
        "for (let index = 0; index < pixels.length; index += 4) {"
        "  if (pixels[index] > 200 && pixels[index + 1] > 100 && pixels[index + 1] < 210 && pixels[index + 2] < 40) count++;"
        "}"
        "return count;",
        canvas,
    )
    assert orange_pixels > 100
    assert dash_duo.get_logs() == []


def test_api_table_only_shows_tooltip_for_overflowing_cells(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "docs" / "assets"))
    app.layout = html.Div([html.Div("Outside", id="tooltip-outside"), _api_table("Button")])

    dash_duo.start_server(app)
    overflow_cell = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (
                cell
                for cell in driver.find_elements(By.CSS_SELECTOR, ".usage-api-table-cell")
                if driver.execute_script(
                    "const container = arguments[0].closest('td, th') || arguments[0].parentElement; "
                    "return arguments[0].scrollWidth > Math.min(arguments[0].clientWidth, container.clientWidth) + 1",
                    cell,
                )
            ),
            False,
        )
    )

    assert dash_duo.driver.execute_script("return getComputedStyle(arguments[0]).whiteSpace", overflow_cell) == "nowrap"
    full_text = overflow_cell.text
    ActionChains(dash_duo.driver).move_to_element(overflow_cell).perform()
    tooltip = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (item for item in driver.find_elements(By.CSS_SELECTOR, ".ant-tooltip-container") if item.is_displayed()),
            False,
        )
    )
    assert tooltip.text == full_text

    ActionChains(dash_duo.driver).move_to_element(tooltip).perform()
    time.sleep(0.3)
    assert tooltip.is_displayed()

    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element("#tooltip-outside")).perform()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: (
            not any(item.is_displayed() for item in driver.find_elements(By.CSS_SELECTOR, ".ant-tooltip-container"))
        )
    )
    assert dash_duo.get_logs() == []


def test_literal_semantic_dom_examples_use_supported_slots():  # noqa: C901
    root = Path(__file__).parents[1]
    semantic_dom = json.loads((root / "docs" / "_generated" / "semantic-dom.json").read_text(encoding="utf-8"))
    errors: list[str] = []

    def validate(file: Path, component: str, prop: str, shape: dict, value: ast.AST, prefix: str = "") -> None:
        if not isinstance(value, ast.Dict):
            return
        literal_keys = [key.value for key in value.keys if isinstance(key, ast.Constant) and isinstance(key.value, str)]
        if literal_keys == ["function"]:
            return
        valid_keys = {key for key in shape if not key.startswith("$")}
        for key_node, child in zip(value.keys, value.values, strict=True):
            if not isinstance(key_node, ast.Constant) or not isinstance(key_node.value, str):
                continue
            key = key_node.value
            path = f"{prefix}.{key}" if prefix else key
            if key not in valid_keys:
                errors.append(f"{file.relative_to(root)}:{key_node.lineno}: {component}.{prop}.{path}")
            elif isinstance(shape[key], dict):
                validate(file, component, prop, shape[key], child, path)

    for file in sorted((root / "docs" / "examples").rglob("*.py")):
        tree = ast.parse(file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if not isinstance(node.func.value, ast.Name) or node.func.value.id != "dac":
                continue
            component = node.func.attr
            if component not in semantic_dom:
                continue
            for keyword in node.keywords:
                if keyword.arg in {"classNames", "styles"}:
                    validate(file, component, keyword.arg, semantic_dom[component][keyword.arg], keyword.value)

    assert not errors, "\n".join(errors)
