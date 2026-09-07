import ast
import json
import time
from pathlib import Path
from typing import Any, cast

from dash import Dash, Input, Output, html
from fastapi.testclient import TestClient
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from docs import create_app
from docs.src.callbacks.extensions.fragment import register_callbacks as register_fragment_callbacks
from docs.src.callbacks.general.float_button import register_callbacks as register_float_button_callbacks
from docs.src.callbacks.layout.masonry import (
    LIMIT_MESSAGE,
    MAX_ITEMS,
    add_dynamic_item,
    persist_masonry_columns,
    render_dynamic_items,
)
from docs.src.layouts.extensions.event_source import layout as event_source_layout
from docs.src.layouts.extensions.fragment import layout as fragment_layout
from docs.src.layouts.extensions.infographic.layout import DEMOS as INFOGRAPHIC_DEMOS
from docs.src.layouts.extensions.lottie import layout as lottie_layout
from docs.src.layouts.extensions.markdown.layout import DEMOS as MARKDOWN_DEMOS
from docs.src.layouts.extensions.markdown.layout import THEME_CALLBACK_JS, theme_switching
from docs.src.layouts.extensions.s2.layout import DEMOS as S2_DEMOS
from docs.src.layouts.extensions.s2.layout import _linked_chart_options, _linked_sales
from docs.src.layouts.feedback.message.layout import global_config as message_global_config
from docs.src.layouts.general.button.layout import DOWNLOAD_CALLBACK, browser_action
from docs.src.layouts.general.float_button.layout import back_top as float_button_back_top
from docs.src.layouts.general.icon.layout import DEMOS as ICON_DEMOS
from docs.src.layouts.navigation.pagination.layout import custom_size_changer
from docs.src.layouts.navigation.tabs.layout import overflow_popup
from docs.src.layouts.registry import DEMOS
from docs.src.layouts.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT
from docs.src.utils.i18n import component_api_description, localize_component, localize_source
from docs.src.utils.renderer import _api_table


def test_masonry_dynamic_demo_persists_json_safe_item_data_and_renders_content():
    item_data = [
        {"key": 1, "height": 120},
        {"key": 2, "column": 0, "height": 80},
    ]
    layout_items = [
        {"key": 1, "column": 2},
        {"key": 2, "column": 1},
    ]

    updated_items, changed = persist_masonry_columns(item_data, layout_items)
    rendered_items = render_dynamic_items(updated_items)

    assert changed is True
    assert updated_items == [
        {"key": 1, "column": 2, "height": 120},
        {"key": 2, "column": 1, "height": 80},
    ]
    assert rendered_items[0]["data"] == 120
    assert isinstance(rendered_items[0]["children"], dac.Card)
    assert persist_masonry_columns(updated_items, layout_items) == (updated_items, False)
    assert render_dynamic_items([]) == []


def test_masonry_dynamic_demo_limits_items_to_25():
    item_data = [{"key": index, "column": index % 4, "height": 50} for index in range(MAX_ITEMS)]

    unchanged_items, added = add_dynamic_item(item_data)

    assert unchanged_items == item_data
    assert added is False

    updated_items, added = add_dynamic_item(item_data[:-1])

    assert len(updated_items) == MAX_ITEMS
    assert added is True
    assert localize_component(LIMIT_MESSAGE, "en-us") == ("The maximum limit has been reached. You can add up to 25 items.")


def test_demo_translation_supports_dynamic_text_fragments():
    assert localize_component("标签页 10 的内容", "en-us") == "Tab 10 content"
    assert localize_component("类别 3.1", "en-us") == "Category 3.1"
    assert localize_source('f"已选择 {count} 项"', "en-us") == 'f"Selected {count} items"'


def test_fragment_page_has_dom_free_and_theme_token_examples():
    assert [demo.id for demo in fragment_layout.DEMOS] == ["fragment-basic", "fragment-theme-token"]
    assert [demo.title_for("en-us") for demo in fragment_layout.DEMOS] == [
        "Basic Usage",
        "Get ConfigProvider Style Tokens",
    ]
    assert 'Input("fragment-theme-token", "token")' in fragment_layout.DEMOS[1].python_source
    assert component_api_description("Fragment", "children", "fallback", "zh-cn") == ("不创建额外 DOM 包装节点而直接返回的子组件")
    assert component_api_description("Fragment", "token", "fallback", "zh-cn") == (
        "从最近的 ConfigProvider 继承的当前 Ant Design 主题 Token，只读"
    )


def test_fragment_theme_token_example_uses_clientside_callbacks():
    app = Dash(__name__)
    layout = fragment_layout.theme_token()
    app.layout = layout
    register_fragment_callbacks(app)

    callbacks = {item["output"]: item for item in app._callback_list}
    assert callbacks["fragment-theme-provider.theme"]["clientside_function"] is not None
    assert callbacks["fragment-theme-preview.style"]["clientside_function"] is not None
    assert callbacks["fragment-theme-preview.style"]["inputs"] == [{"id": "fragment-theme-token", "property": "token"}]
    preview = cast(Any, cast(Any, layout).children).children[1]
    assert preview.style == fragment_layout.TOKEN_PREVIEW_INITIAL_STYLE


def test_event_source_controls_follow_the_stream_status():
    app = create_app({"TESTING": True})
    callbacks = {item["output"]: item for item in app.state.dash._callback_list}

    for prefix in ("event-source-get", "event-source-post"):
        output = f"..{prefix}-control.children...{prefix}-control.icon.."
        callback = callbacks[output]
        assert callback["inputs"] == [{"id": prefix, "property": "status"}]
        assert callback.get("running") is None

    for demo in event_source_layout.DEMOS:
        assert f'Input("{demo.id}", "status")' in demo.python_source
        assert "running=[" not in demo.python_source


def test_docs_bundle_registers_every_example_function_prop():
    root = Path(__file__).parents[1]
    bundle = (root / "docs" / "src" / "assets" / "js" / "bundle.js").read_text(encoding="utf-8")
    registered = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(bundle)}
    referenced = {
        match.group("reference") for demo in DEMOS.values() for match in FUNCTION_REFERENCE.finditer(demo.python_source)
    }

    assert referenced <= registered, sorted(referenced - registered)


def test_infographic_document_references_every_registered_demo():
    root = Path(__file__).parents[1]
    document = (root / "docs" / "src" / "resources" / "markdown" / "extensions" / "infographic.md").read_text(encoding="utf-8")

    for demo in INFOGRAPHIC_DEMOS:
        assert f"<!-- demo:{demo.id} -->" in document


def test_docs_prism_nodes_do_not_pin_light_or_dark_theme():
    root = Path(__file__).parents[1]

    for path in (root / "docs").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if not (isinstance(node.func.value, ast.Name) and node.func.value.id == "dac" and node.func.attr == "Prism"):
                continue
            theme = next((keyword.value for keyword in node.keywords if keyword.arg == "theme"), None)
            if isinstance(theme, ast.Constant):
                assert theme.value == "system", f"{path}:{node.lineno} pins Prism theme to {theme.value!r}"


def test_docs_callback_output_collapse_items_force_render():
    root = Path(__file__).parents[1]

    for path in (root / "docs" / "src" / "layouts").rglob("*.py"):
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


def test_message_global_config_uses_shared_app_instance():
    app = message_global_config()
    notice = app.children.children[2]

    assert app.message == {
        "maxCount": 3,
        "rtl": False,
        "stack": {"threshold": 2},
        "top": 64,
    }
    assert notice.id == "message-config-notice"
    assert "config" not in notice.to_plotly_json()["props"]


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


def test_lottie_basic_example_uses_dash_asset_url(monkeypatch):
    monkeypatch.setattr(
        lottie_layout,
        "get_asset_url",
        lambda path: f"/prefix/assets/{path}",
    )

    component = lottie_layout.basic()
    demo = next(item for item in lottie_layout.DEMOS if item.id == "lottie-basic")
    selector, animation = component.children

    assert selector.value == "/prefix/assets/lottie/preloader.json"
    assert selector.options == [
        {"label": "预加载", "value": "/prefix/assets/lottie/preloader.json"},
        {"label": "客户服务", "value": "/prefix/assets/lottie/customer_service.json"},
        {"label": "杂耍球", "value": "/prefix/assets/lottie/juggling_ball.json"},
    ]
    assert animation.src == "/prefix/assets/lottie/preloader.json"
    assert demo.python_source.startswith("from dash import get_asset_url")
    assert 'Output("lottie-basic-animation", "src")' in demo.python_source


def test_lottie_examples_and_api_are_localized(monkeypatch):
    monkeypatch.setattr(lottie_layout, "get_asset_url", lambda path: f"/assets/{path}")
    localized = localize_component(lottie_layout.basic(), "en-us")
    selector, _animation = localized.children
    localized_controls = localize_component(lottie_layout.controls(), "en-us")
    _animation, buttons, output = localized_controls.children

    assert [item["label"] for item in selector.options] == ["Preloader", "Customer Service", "Juggling Ball"]
    assert [button.children for button in buttons.children] == ["Play", "Pause", "Stop", "Reload"]
    assert output.items[0]["label"] == "Callback Output"
    assert component_api_description("Lottie", "src", "fallback", "zh-cn") == (
        "Lottie 动画 JSON 数据，或指向 Lottie JSON 文件的 URL/路径"
    )
    assert component_api_description("Lottie", "operation", "fallback", "zh-cn") == (
        "Dash 回调请求执行的命令；处理完成后重置为 null"
    )


def test_s2_document_references_every_registered_demo():
    root = Path(__file__).parents[1]
    document = (root / "docs" / "src" / "resources" / "markdown" / "extensions" / "s2.md").read_text(encoding="utf-8")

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
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "docs" / "src" / "assets"))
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
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-tabs-dropdown") if element.is_displayed()),
            False,
        )
    )
    assert "更多标签页" in popup.text, popup.get_attribute("outerHTML")
    assert dash_duo.get_logs() == []


def test_button_download_example_includes_fastapi_link():
    link_button = browser_action().children[1]

    assert link_button.type == "link"
    assert link_button.href == "/api/button-download"
    assert link_button.target == "_blank"
    assert '@app.server.get("/api/button-download")' in DOWNLOAD_CALLBACK
    assert "app.backend" not in DOWNLOAD_CALLBACK


def test_button_fastapi_download_route():
    server = create_app({"TESTING": True})

    with TestClient(server) as client:
        response = client.get("/api/button-download")

    assert response.status_code == 200
    assert response.content == b"Generated by a FastAPI download route."
    assert response.headers["Content-Type"] == "text/plain; charset=utf-8"
    assert response.headers["Content-Disposition"] == 'attachment; filename="dash-ant-design-server-example.txt"'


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
    assert (Path(__file__).parents[1] / "docs" / "src" / "assets" / "images" / "heart.svg").is_file()
    assert (Path(__file__).parents[1] / "docs" / "src" / "assets" / "images" / "panda.svg").is_file()


def test_api_table_only_shows_tooltip_for_overflowing_cells(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "docs" / "src" / "assets"))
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
        lambda driver: not any(item.is_displayed() for item in driver.find_elements(By.CSS_SELECTOR, ".ant-tooltip-container"))
    )
    assert dash_duo.get_logs() == []


def test_literal_semantic_dom_examples_use_supported_slots():  # noqa: C901
    root = Path(__file__).parents[1]
    semantic_dom = json.loads(
        (root / "docs" / "src" / "resources" / "generated" / "semantic-dom.json").read_text(encoding="utf-8")
    )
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

    for file in sorted((root / "docs" / "src" / "layouts").rglob("*.py")):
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
