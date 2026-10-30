import ast
import asyncio
import inspect
import json
import shutil
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
from dash import Dash, Input, Output, html
from fastapi.testclient import TestClient
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.extensions import event_source as event_source_callbacks
from src.callbacks.extensions.fragment import (
    register_callbacks as register_fragment_callbacks,
)
from src.callbacks.extensions.markdown import STREAM_SYNTAX_REQUEST_JS
from src.callbacks.extensions.markdown import (
    register_callbacks as register_markdown_callbacks,
)
from src.callbacks.extensions.sheet import (
    population_analysis_update,
    sheet_theme_update,
)
from src.callbacks.extensions.sheet import (
    register_callbacks as register_sheet_callbacks,
)
from src.callbacks.general.float_button import (
    register_callbacks as register_float_button_callbacks,
)
from src.callbacks.layout.masonry import (
    LIMIT_MESSAGE,
    MAX_ITEMS,
    add_dynamic_item,
    persist_masonry_columns,
    render_dynamic_items,
)
from src.layouts.data_display.calendar.layout import CALENDAR_JS
from src.layouts.data_display.collapse.layout import COLLAPSE_JS
from src.layouts.data_display.statistic.layout import STATISTIC_FORMATTER_JS
from src.layouts.data_display.table.layout import TABLE_JS
from src.layouts.data_display.table.layout import basic as table_basic
from src.layouts.data_display.tree.layout import TREE_SWITCHER_ICON_JS
from src.layouts.data_display.tree.layout import basic as tree_basic
from src.layouts.data_entry.color_picker.layout import COLOR_PICKER_JS
from src.layouts.data_entry.select.layout import SELECT_JS
from src.layouts.extensions.event_source import layout as event_source_layout
from src.layouts.extensions.fragment import layout as fragment_layout
from src.layouts.extensions.infographic.layout import DEMOS as INFOGRAPHIC_DEMOS
from src.layouts.extensions.lottie import layout as lottie_layout
from src.layouts.extensions.markdown.layout import DEMOS as MARKDOWN_DEMOS
from src.layouts.extensions.markdown.layout import (
    MARKDOWN_COMPONENTS_JS,
    THEME_CALLBACK_JS,
    THEME_STYLE_CALLBACK_JS,
    theme_switching,
)
from src.layouts.extensions.sheet.layout import DEMOS as SHEET_DEMOS
from src.layouts.extensions.sheet.layout import linked_chart_options, linked_sales
from src.layouts.extensions.sheet.population import (
    POPULATION_ANALYSIS_JS,
    population_config,
)
from src.layouts.feedback.message.layout import global_config as message_global_config
from src.layouts.general.button.layout import DEMOS as BUTTON_DEMOS
from src.layouts.general.button.layout import DOWNLOAD_CALLBACK, browser_action
from src.layouts.general.float_button.layout import back_top as float_button_back_top
from src.layouts.general.icon.layout import DEMOS as ICON_DEMOS
from src.layouts.navigation.anchor.layout import DEMOS as ANCHOR_DEMOS
from src.layouts.navigation.anchor.layout import hash_navigation
from src.layouts.navigation.pagination.layout import custom_size_changer
from src.layouts.navigation.steps.layout import STEPS_JS
from src.layouts.navigation.tabs.layout import overflow_popup
from src.layouts.other.config_provider import layout as config_provider_layout
from src.layouts.registry import DEMOS
from src.layouts.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT
from src.utils.docgen import (
    EARLY_LIBRARY_CAPTURE,
    collect_docs_function_references,
    render_demo_function_bundle,
    validate_demo_function_registry,
)
from src.utils.i18n import (
    component_api_description,
    localize_component,
    localize_source,
    translate,
)
from src.utils.renderer import api_table, demo_card

import dash_antd_components as dac
from src import create_app

from .component_helpers import component_props


def test_demo_card_dark_surface_matches_config_provider_before_hydration():
    card = demo_card(BUTTON_DEMOS[0], lambda path: path)

    assert "dark:bg-[#101723]" in component_props(card)["className"]
    assert "dark:border-[#263347]" in component_props(card)["className"]
    assert component_props(card)["children"][1].__class__ is BUTTON_DEMOS[0].layout().__class__


def test_anchor_hash_navigation_demo_uses_existing_anchor_props():
    demo = next(item for item in ANCHOR_DEMOS if item.id == "anchor-hash-navigation")
    layout: Any = hash_navigation()
    anchor = cast(dac.Anchor, component_props(component_props(component_props(layout)["children"])["children"][1])["children"])
    props = anchor.to_plotly_json()["props"]

    assert demo.wide is True
    assert isinstance(anchor, dac.Anchor)
    assert "hashNavigation" not in props
    assert props["targetContainer"] == ".anchor-hash-viewport"
    assert "URL 哈希导航" in translate("document.anchor.block-2", "zh-cn")
    assert "automatically restores" in translate("document.anchor.block-2", "en-us")


def test_demo_function_registry_requires_callable_references():
    if shutil.which("node") is None:
        pytest.skip("Node.js is unavailable")

    bundle = "window.dashAntdFunctions = { demo: { valid: function () {}, invalid: 1 } };"
    validate_demo_function_registry(bundle, {"demo.valid"})
    with pytest.raises(RuntimeError, match="demo.invalid"):
        validate_demo_function_registry(bundle, {"demo.invalid"})
    with pytest.raises(RuntimeError, match="demo.missing"):
        validate_demo_function_registry(bundle, {"demo.missing"})


def test_docs_function_references_cover_callbacks_and_api_tables():
    references = collect_docs_function_references()
    assert "docs.apiTableCell" in references
    assert "table.renderTags" not in references
    assert "message.semanticStyles" not in references
    assert not EARLY_LIBRARY_CAPTURE.search(
        (Path(__file__).parents[1] / "src" / "assets" / "js" / "bundle.js")
        .read_text(encoding="utf-8")
        .split("/* END GENERATED DEMO FUNCTIONS */", 1)[0]
    )


def test_demo_bundle_generator_rejects_early_component_capture(monkeypatch):
    from src.layouts import registry

    demo = SimpleNamespace(
        page="button",
        python_source='{"function": "demo.bad"}',
        javascript_source=(
            "var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};\n"
            "var dac = window.dash_antd_components;\n"
            "dacfuncs.demo = dacfuncs.demo || {};\n"
            "dacfuncs.demo.bad = function () { return dac.Button; };"
        ),
    )
    monkeypatch.setattr(registry, "DEMOS", {"demo-bad": demo})
    with pytest.raises(RuntimeError, match="captures dash_antd_components"):
        render_demo_function_bundle("")


def test_documentation_renderers_resolve_components_after_registration():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is unavailable")

    sources = [
        COLOR_PICKER_JS,
        SELECT_JS,
        COLLAPSE_JS,
        STEPS_JS,
        CALENDAR_JS,
        MARKDOWN_COMPONENTS_JS,
    ]
    script = (
        "const vm = require('node:vm');"
        "const window = {}; const document = {documentElement: {lang: 'en-us'}};"
        "const React = {createElement: (type, props, ...children) => {"
        " if (type == null) throw new Error('Missing component in renderer');"
        " return {type, props, children}; }};"
        f"for (const source of {json.dumps(sources)}) vm.runInNewContext(source, {{window, document, React}});"
        "window.dash_antd_components = new Proxy({}, {get: (_, name) => function Component() {}});"
        "const f = window.dashAntdFunctions;"
        "f.colorPicker.titlePanelRender('panel');"
        "f.colorPicker.horizontalPanelRender('panel', {components: {Picker() {}, Presets() {}}});"
        "f.select.tagRender({value: 'blue', label: 'Choice'});"
        "f.collapse.caretIcon({isActive: true});"
        "f.steps.customDot('dot', {index: 0}, {}, {props: {current: 0}});"
        "f.calendar.noticeCell({date() {return 1;}}, {type: 'date'},"
        " {notices: {1: [{type: 'success', content: 'notice'}]}});"
        "window.dash_antd_components = {};"
        "f.markdown.incompleteImage(); f.markdown.incompleteTable();"
        "f.markdown.incompleteHtml();"
        "window.dash_antd_components = new Proxy({}, {get: (_, name) => function Component() {}});"
        "f.markdown.welcome({title: 'Welcome', 'data-icon': '/icon', 'data-description': 'Description'});"
    )
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)  # noqa: S603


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
    assert persist_masonry_columns(updated_items, layout_items) == (
        updated_items,
        False,
    )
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
    assert [demo.id for demo in fragment_layout.DEMOS] == [
        "fragment-basic",
        "fragment-theme-token",
    ]
    assert [demo.title_for("en-us") for demo in fragment_layout.DEMOS] == [
        "Basic Usage",
        "Get ConfigProvider Style Tokens",
    ]
    assert 'Input("fragment-theme-token", "token")' in fragment_layout.DEMOS[1].python_source
    assert component_api_description("Fragment", "children", "fallback", "zh-cn") == ("不创建额外 DOM 包装节点而直接返回的子组件")
    assert component_api_description("Fragment", "tokenKeys", "fallback", "zh-cn") == (
        "需要向 Dash 暴露的 Token 名称；未知名称会被忽略，省略时返回全部可序列化 Token"
    )
    assert component_api_description("Fragment", "token", "fallback", "zh-cn") == (
        "从最近的 ConfigProvider 继承的当前 Ant Design 主题 Token，只读"
    )
    assert component_api_description("Fragment", "hashId", "fallback", "zh-cn") == (
        "从最近的 ConfigProvider 继承的当前 CSS-in-JS 哈希标识，只读"
    )
    assert component_api_description("Fragment", "locale", "fallback", "zh-cn") == (
        "从最近的 ConfigProvider 继承的当前 Ant Design 语言名称，只读"
    )
    assert component_api_description("Fragment", "theme", "fallback", "zh-cn") == (
        "根据最近的 ConfigProvider 已解析主题 Token 推断出的亮色或暗色模式，只读"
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
    preview = component_props(cast(Any, component_props(cast(Any, layout))["children"]))["children"][1]
    assert preview.style == fragment_layout.TOKEN_PREVIEW_INITIAL_STYLE


def test_config_provider_theme_token_example_uses_fragment():
    layout = config_provider_layout.theme_token()
    token_state = component_props(cast(Any, layout))["children"][1]

    assert isinstance(token_state, dac.Fragment)
    assert component_props(token_state)["tokenKeys"] == [
        "colorPrimary",
        "colorBgContainer",
        "colorText",
        "borderRadius",
    ]


def test_event_source_generation_controls_support_loading_and_stop(monkeypatch):
    app = create_app({"TESTING": True})
    callbacks = {item["output"]: item for item in app.state.dash._callback_list}

    streaming_callback = next(
        item for item in callbacks.values() if item["inputs"] == [{"id": "event-source-native-start", "property": "n_clicks"}]
    )
    assert streaming_callback["websocket"] is True
    assert streaming_callback["no_output"] is False
    assert streaming_callback["output"] == "event-source-native-output.children"
    assert streaming_callback["inputs"] == [{"id": "event-source-native-start", "property": "n_clicks"}]
    assert streaming_callback["state"] == [
        {"id": "event-source-native-input", "property": "value"},
        {"id": "event-source-native-stop", "property": "n_clicks"},
        {"id": "locale", "property": "data"},
    ]
    callback = app.state.dash.callback_map[streaming_callback["output"]]["callback"]
    assert inspect.isasyncgenfunction(callback.__wrapped__)
    assert streaming_callback["running"]["running"] == {
        "event-source-native-start.loading": True,
        "event-source-native-start.disabled": True,
        "event-source-native-stop.disabled": False,
    }

    async def tokens(_prompt, _locale):
        for token in ("first", "second", "third"):
            yield token

    class Websocket:
        is_shutdown = False
        calls = 0

        async def get_prop(self, _component_id, _property):
            self.calls += 1
            return 1 if self.calls == 3 else 0

    websocket = Websocket()
    monkeypatch.setattr(event_source_callbacks, "ctx", SimpleNamespace(websocket=websocket))
    monkeypatch.setattr(event_source_callbacks, "simulate_openai_stream", tokens)

    async def collect():
        return [value async for value in callback.__wrapped__(1, "prompt", 0, "zh-cn")]

    updates = asyncio.run(collect())
    assert updates == ["", "first", "firstsecond"]

    for prefix in ("event-source-get", "event-source-post"):
        status_output = f"..{prefix}-start.loading...{prefix}-start.disabled...{prefix}-stop.disabled.."
        status_callback = callbacks[status_output]
        assert status_callback["inputs"] == [{"id": prefix, "property": "status"}]

        control_callback = next(
            item
            for item in callbacks.values()
            if item["inputs"] and item["inputs"][0] == {"id": f"{prefix}-start", "property": "n_clicks"}
        )
        assert control_callback["inputs"][:2] == [
            {"id": f"{prefix}-start", "property": "n_clicks"},
            {"id": f"{prefix}-stop", "property": "n_clicks"},
        ]

    native_demo = next(demo for demo in event_source_layout.DEMOS if demo.id == "event-source-native")
    assert "async def stream_with_dash" in native_demo.python_source
    assert 'async for token in simulate_openai_stream(prompt or "", locale)' in native_demo.python_source
    assert "yield output" in native_demo.python_source
    assert "range(0, len(answer)" not in native_demo.python_source
    assert "websocket=True" in native_demo.python_source
    assert "ctx.websocket" in native_demo.python_source

    for demo in event_source_layout.DEMOS:
        assert 'icon=dac.Icon(icon="play-circle-filled")' in demo.python_source
        assert 'icon=dac.Icon(icon="stop-filled")' in demo.python_source
        assert "danger=True" in demo.python_source

    for layout, controls_index in (
        (event_source_layout.native_stream(), 1),
        (event_source_layout.get_stream(), 1),
        (event_source_layout.post_stream(), 1),
    ):
        start_button, stop_button = component_props(component_props(cast(Any, layout))["children"][controls_index])["children"]
        assert start_button.icon.icon == "play-circle-filled"
        assert stop_button.icon.icon == "stop-filled"
        assert stop_button.danger is True
        assert stop_button.disabled is True

    assert "running=[" in native_demo.python_source


def test_event_source_native_websocket_stream_stops_without_callback_error():
    app = create_app({"TESTING": True})
    callback = next(
        item
        for item in app.state.dash._callback_list
        if item["inputs"] == [{"id": "event-source-native-start", "property": "n_clicks"}]
    )
    payload = {
        "output": callback["output"],
        "outputs": {"id": "event-source-native-output", "property": "children"},
        "inputs": [{"id": "event-source-native-start", "property": "n_clicks", "value": 1}],
        "state": [
            {"id": "event-source-native-input", "property": "value", "value": "probe"},
            {"id": "event-source-native-stop", "property": "n_clicks", "value": 0},
            {"id": "locale", "property": "data", "value": "zh-cn"},
        ],
        "changedPropIds": ["event-source-native-start.n_clicks"],
    }
    updates = []
    with TestClient(app).websocket_connect("/_dash-ws-callback", headers={"origin": "http://testserver"}) as websocket:
        websocket.send_json(
            {
                "type": "callback_request",
                "requestId": "native",
                "rendererId": "test",
                "payload": payload,
            }
        )
        while True:
            messages = json.loads(websocket.receive_text())
            for message in messages if isinstance(messages, list) else [messages]:
                if message["type"] == "get_props_request":
                    websocket.send_json(
                        {
                            "type": "get_props_response",
                            "requestId": message["requestId"],
                            "payload": {"n_clicks": 1 if len(updates) > 1 else 0},
                        }
                    )
                elif message["type"] == "callback_response":
                    result = message["payload"]
                    assert result["status"] == "ok"
                    assert result["stream"] is True
                    if result.get("done"):
                        assert updates == ["", "主题：probe\n\n"]
                        return
                    updates.append(result["data"]["response"]["event-source-native-output"]["children"])


def test_docs_bundle_registers_every_example_function_prop():
    root = Path(__file__).parents[1]
    bundle = (root / "src" / "assets" / "js" / "bundle.js").read_text(encoding="utf-8")
    registered = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(bundle)}
    referenced = {
        match.group("reference") for demo in DEMOS.values() for match in FUNCTION_REFERENCE.finditer(demo.python_source)
    }

    assert referenced <= registered, sorted(referenced - registered)


def test_tree_basic_renders_nodes_with_default_state():
    tree = tree_basic()
    assert not hasattr(tree, "children")
    assert component_props(tree)["treeData"][0]["key"] == "0-0"
    assert component_props(tree)["treeData"][0]["children"][0]["children"][0]["disableCheckbox"] is True
    assert component_props(tree)["treeData"][0]["children"][0]["children"][1]["disabled"] is True
    assert component_props(tree)["defaultExpandedKeys"] == ["0-0", "0-0-0"]
    assert component_props(tree)["defaultCheckedKeys"] == ["0-0-0-0"]
    assert component_props(tree)["defaultSelectedKeys"] == ["0-0-0-0"]


def test_tree_switcher_icon_resolves_library_after_registration():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is unavailable")

    script = (
        "const vm = require('node:vm');"
        "const window = {};"
        "const React = {createElement: (type, props) => ({type, props})};"
        f"vm.runInNewContext({json.dumps(TREE_SWITCHER_ICON_JS)}, {{window, React}});"
        "const Icon = function Icon() {};"
        "window.dash_antd_components = {Icon};"
        "const collapsed = window.dashAntdFunctions.tree.switcherIcon({expanded: false});"
        "const expanded = window.dashAntdFunctions.tree.switcherIcon({expanded: true});"
        "if (collapsed.type !== Icon || collapsed.props.icon !== 'plus-square-outlined' ||"
        " expanded.type !== Icon || expanded.props.icon !== 'minus-square-outlined')"
        " throw new Error('Tree switcher icon did not resolve after library load');"
    )
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)  # noqa: S603


def test_statistic_formatter_resolves_library_after_registration():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is unavailable")

    script = (
        "const vm = require('node:vm');"
        "const window = {};"
        "const React = {createElement: (type, props) => ({type, props})};"
        f"vm.runInNewContext({json.dumps(STATISTIC_FORMATTER_JS)}, {{window, React}});"
        "const CountUp = function CountUp() {};"
        "window.dash_antd_components = {CountUp};"
        "const result = window.dashAntdFunctions.statistic.countUpFormatter(112893);"
        "if (result.type !== CountUp || result.props.end !== 112893 || result.props.separator !== ',')"
        " throw new Error('Statistic formatter did not resolve after library load');"
    )
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)  # noqa: S603


def test_table_render_functions_resolve_library_after_registration():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is unavailable")

    script = (
        "const vm = require('node:vm');"
        "const window = {};"
        "const React = {createElement: (type, props, ...children) => ({type, props, children})};"
        f"vm.runInNewContext({json.dumps(TABLE_JS)}, {{window, React}});"
        "const Flex = function Flex() {}; const Tag = function Tag() {};"
        "const Space = function Space() {}; const Table = function Table() {};"
        "const Tooltip = function Tooltip() {}; const Icon = function Icon() {};"
        "window.dash_antd_components = {Flex, Tag, Space, Table, Tooltip, Icon};"
        "const funcs = window.dashAntdFunctions.table;"
        "const content = {namespace: 'dash_antd_components', type: 'Table', props: {}};"
        "const nested = funcs.expandedContent({expandedContent: content});"
        "const actions = funcs.virtualActions();"
        "if (nested !== content || actions.type !== Space || actions.children.length !== 2)"
        " throw new Error('Table renderers captured the library before it loaded');"
    )
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)  # noqa: S603


def test_table_basic_has_visible_row_data():
    table = table_basic()
    assert len(component_props(table)["dataSource"]) == 3
    assert component_props(component_props(table)["dataSource"][0]["name"])["children"] == "胡彦斌"
    assert "render" not in component_props(table)["columns"][3]
    assert isinstance(component_props(table)["dataSource"][0]["tags"], dac.Flex)


def test_table_basic_renders_rows_in_browser(dash_duo):
    assets = Path(__file__).parents[1] / "src" / "assets"
    app = Dash(__name__, assets_folder=str(assets))
    app.layout = html.Div(demo_card(DEMOS["table-basic"], lambda path: path))

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#table-basic .ant-table-tbody", timeout=30)
    assert "胡彦斌" in dash_duo.find_element("#table-basic .ant-table-tbody").text
    assert "热心" in dash_duo.find_element("#table-basic .ant-table-tbody").text
    assert dash_duo.get_logs() == []


def test_function_prop_demo_cards_render_in_browser(dash_duo):
    assets = Path(__file__).parents[1] / "src" / "assets"
    app = Dash(__name__, assets_folder=str(assets))
    app.layout = html.Div(
        [
            demo_card(DEMOS["statistic-formatter"], lambda path: path),
            demo_card(DEMOS["tree-switcher-icon"], lambda path: path),
        ]
    )

    dash_duo.start_server(app)
    formatter = dash_duo.wait_for_element("#statistic-formatter .ant-statistic-content", timeout=30)
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", formatter)
    dash_duo.wait_for_text_to_equal("#statistic-formatter .ant-statistic-content", "112,893", timeout=15)
    dash_duo.wait_for_element("#tree-switcher-icon .ant-tree", timeout=30)
    assert dash_duo.get_logs() == []


def test_infographic_document_references_every_registered_demo():
    root = Path(__file__).parents[1]
    document = (root / "src" / "resources" / "markdown" / "extensions" / "infographic.md").read_text(encoding="utf-8")

    for demo in INFOGRAPHIC_DEMOS:
        assert f"<!-- demo:{demo.id} -->" in document


def test_docs_use_highlight_instead_of_markdown_code_block_props():
    root = Path(__file__).parents[1]
    highlight_calls = 0
    metadata = json.loads((Path(dac.__file__).parent / "metadata.json").read_text(encoding="utf-8"))
    highlight_metadata = next(component for component in metadata.values() if component["displayName"] == "Highlight")
    supported_languages = {ast.literal_eval(item["value"]) for item in highlight_metadata["props"]["language"]["type"]["value"]}

    for path in (root / "src").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if not (isinstance(node.func.value, ast.Name) and node.func.value.id == "dac"):
                continue
            if node.func.attr == "Highlight":
                highlight_calls += 1
                for keyword in node.keywords:
                    if keyword.arg == "language" and isinstance(keyword.value, ast.Constant) and keyword.value.value is not None:
                        assert keyword.value.value in supported_languages, (
                            f"{path}:{node.lineno} uses unsupported Highlight language {keyword.value.value!r}"
                        )
            if node.func.attr == "Markdown":
                keywords = {keyword.arg for keyword in node.keywords}
                assert not ({"code", "language", "codeBlock"} & keywords), (
                    f"{path}:{node.lineno} uses Highlight-only props on Markdown"
                )

    assert highlight_calls > 0


def test_docs_callback_output_collapse_items_force_render():
    root = Path(__file__).parents[1]

    for path in (root / "src" / "layouts").rglob("*.py"):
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

    assert component_props(localized)["items"][0]["label"] == "Callback Output"


def test_message_global_config_uses_shared_app_instance():
    app = message_global_config()
    notice = component_props(component_props(app)["children"])["children"][2]

    assert component_props(app)["message"] == {
        "maxCount": 3,
        "rtl": False,
        "stack": {"threshold": 2},
        "top": 64,
    }
    assert notice.id == "message-config-notice"
    assert "config" not in notice.to_plotly_json()["props"]


def test_markdown_theme_example_matches_light_and_dark_config_provider_tokens(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        theme_switching(),
        id="config-provider",
        theme={
            "algorithm": "default",
            "token": {
                "colorBgBase": "#101723",
                "colorBgContainer": "#15283b",
                "colorBorderSecondary": "#53718f",
                "borderRadius": 10,
            },
        },
    )
    app.clientside_callback(
        THEME_CALLBACK_JS,
        Output("markdown-theme-provider", "theme"),
        Output("markdown-theme-mode", "value"),
        Input("markdown-theme-mode", "value"),
        Input("markdown-docs-theme", "theme"),
        Input("config-provider", "theme"),
    )
    app.clientside_callback(
        THEME_STYLE_CALLBACK_JS,
        Output("markdown-theme-container", "style"),
        Input("markdown-theme-token", "token"),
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
        == "rgb(21, 40, 59)"
    )
    assert container.value_of_css_property("border-top-color") == "rgba(83, 113, 143, 1)"
    assert container.value_of_css_property("border-top-left-radius") == "10px"

    next(item for item in dash_duo.find_elements("#markdown-theme-mode .ant-segmented-item") if item.text == "亮色").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _driver: container.value_of_css_property("background-color") == "rgba(255, 255, 255, 1)"
    )
    markdown = dash_duo.find_element("#markdown-theme-output > div")
    assert "x-markdown-light" in markdown.get_attribute("class")
    assert container.value_of_css_property("border-top-color") == "rgba(240, 240, 240, 1)"
    assert container.value_of_css_property("border-top-left-radius") == "6px"
    assert dash_duo.get_logs() == []


def test_markdown_theme_example_source_includes_clientside_callback():
    demo = next(item for item in MARKDOWN_DEMOS if item.id == "markdown-theme")
    layout = theme_switching()

    assert isinstance(layout, dac.Fragment)
    assert component_props(layout)["id"] == "markdown-docs-theme"
    assert "app.clientside_callback(" in demo.python_source
    assert 'Output("markdown-theme-provider", "theme")' in demo.python_source
    assert 'Input("markdown-docs-theme", "theme")' in demo.python_source
    assert 'Input("config-provider", "theme")' in demo.python_source
    assert 'Input("markdown-theme-token", "token")' in demo.python_source
    assert "matchingDocsTheme" in THEME_CALLBACK_JS
    assert "inherit: false" in THEME_CALLBACK_JS
    assert "background: token.colorBgContainer" in THEME_STYLE_CALLBACK_JS
    assert "border: `1px solid ${token.colorBorderSecondary}`" in THEME_STYLE_CALLBACK_JS
    assert "borderRadius: token.borderRadius" in THEME_STYLE_CALLBACK_JS
    assert '"#141414"' not in THEME_STYLE_CALLBACK_JS
    assert '"#ffffff"' not in THEME_STYLE_CALLBACK_JS


def test_markdown_theme_default_uses_config_provider_token_theme():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is unavailable")

    script = f"""
const vm = require("node:vm");
const noUpdate = Symbol("no-update");
const context = {{ dash_clientside: {{ callback_context: {{ triggered_id: "markdown-docs-theme" }}, no_update: noUpdate }} }};
const callback = vm.runInNewContext(`(${{{json.dumps(THEME_CALLBACK_JS)}}})`, context);
const docsTheme = {{ algorithm: "default", token: {{ colorBgContainer: "#15283b" }} }};
const initial = callback(undefined, "dark", docsTheme);
if (initial[0] !== docsTheme || initial[1] !== "dark") throw new Error("Token theme did not set dark default");
context.dash_clientside.callback_context.triggered_id = "markdown-theme-mode";
const light = callback("light", "dark", docsTheme);
if (light[0].algorithm !== "default" || light[0].inherit !== false || light[1] !== "light") {{
    throw new Error("Explicit light selection did not override token default");
}}
const pending = callback(undefined, undefined, docsTheme);
if (pending[0] !== noUpdate || pending[1] !== noUpdate) throw new Error("Pending token theme was guessed");
"""
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)  # noqa: S603


def test_markdown_streaming_selection_resets_accumulated_event_source_content():
    app = Dash(__name__)
    register_markdown_callbacks(app)

    callback = next(
        value
        for key, value in app.callback_map.items()
        if "markdown-syntax-event-source.url" in key and "markdown-syntax-event-source.streamData" in key
    )

    assert callback["output"][0].component_property == "url"
    assert callback["output"][1].component_property == "streamData"
    assert 'encodeURIComponent(demo || "mixed")' in STREAM_SYNTAX_REQUEST_JS
    assert '\n        ""\n    ]' in STREAM_SYNTAX_REQUEST_JS


def test_lottie_basic_example_uses_dash_asset_url(monkeypatch):
    monkeypatch.setattr(
        lottie_layout,
        "get_asset_url",
        lambda path: f"/prefix/assets/{path}",
    )

    component = lottie_layout.basic()
    demo = next(item for item in lottie_layout.DEMOS if item.id == "lottie-basic")
    selector, animation = component_props(component)["children"]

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
    selector, _animation = component_props(localized)["children"]
    localized_controls = localize_component(lottie_layout.controls(), "en-us")
    _animation, buttons, output = component_props(localized_controls)["children"]

    assert [item["label"] for item in selector.options] == [
        "Preloader",
        "Customer Service",
        "Juggling Ball",
    ]
    assert [component_props(button)["children"] for button in component_props(buttons)["children"]] == [
        "Play",
        "Pause",
        "Stop",
        "Reload",
    ]
    assert output.items[0]["label"] == "Callback Output"
    assert component_api_description("Lottie", "src", "fallback", "zh-cn") == (
        "Lottie 动画 JSON 数据，或指向 Lottie JSON 文件的 URL/路径"
    )
    assert component_api_description("Lottie", "operation", "fallback", "zh-cn") == (
        "Dash 回调请求执行的命令；处理完成后重置为 null"
    )


def test_sheet_document_references_every_registered_demo():
    root = Path(__file__).parents[1]
    document = (root / "src" / "resources" / "markdown" / "extensions" / "sheet.md").read_text(encoding="utf-8")

    for demo in SHEET_DEMOS:
        assert f"<!-- demo:{demo.id} -->" in document


def test_sheet_linked_example_filters_by_compact_cell_query():
    data, title = linked_sales(
        {
            "rowQuery": {"province": "浙江", "city": "杭州"},
            "colQuery": {"category": "家具", "type": "桌子"},
        }
    )
    options = linked_chart_options(data)

    assert title == "浙江 / 杭州 / 家具 / 桌子"
    assert len(data) == 1
    assert options.get("data") == [
        {"label": "杭州 · 桌子", "metric": "销售额", "value": 7789},
        {"label": "杭州 · 桌子", "metric": "利润", "value": 2367},
    ]


def test_sheet_theme_example_switches_presets_and_custom_palette():
    assert sheet_theme_update("gray", "#ff0000") == ({"name": "gray"}, None, True)
    assert sheet_theme_update("custom", "#ff0000") == (
        {"name": "colorful"},
        "#ff0000",
        False,
    )
    assert sheet_theme_update("custom", None) == (
        {"name": "colorful"},
        "#1677ff",
        False,
    )


def test_sheet_population_analysis_covers_all_modes_and_drill_down():
    demos = {demo.id: demo for demo in SHEET_DEMOS}
    population_demo = demos["sheet-population-analysis"]
    component = population_demo.layout()
    selector = component_props(component)["children"][0]

    assert population_demo.title == "占比/对比表"
    assert selector.__class__.__name__ == "RadioGroup"
    assert [item.value for item in component_props(selector)["children"]] == [
        "drill",
        "single",
        "indicator",
        "multiple",
    ]
    assert component_props(component)["children"][2].events == {"tooltip:action": True}
    assert component_props(component)["children"][2].sheetType == "gridAnalysis"
    assert component_props(component)["children"][2].key == "sheet-population-0"
    assert component_props(component)["children"][3].data == {
        "drilled": False,
        "merged": False,
        "revision": 0,
    }

    expected_titles = {
        "drill": "分群下钻表",
        "single": "单人群占比表",
        "indicator": "指标对比表",
        "multiple": "多人群对比表",
    }
    for mode, expected_title in expected_titles.items():
        data_cfg, options, sheet_type, title, _context = population_config(mode)
        assert data_cfg["data"]
        assert options
        assert sheet_type == ("gridAnalysis" if mode == "drill" else "pivot")
        assert title == expected_title

    single_data, single_options, *_ = population_config("single")
    count_meta = next(item for item in single_data["meta"] if item["field"] == "count")
    assert count_meta == {"field": "count", "name": "数值"}
    assert single_options["tooltip"]["operation"] == {"hiddenColumns": True}
    assert single_options["tooltip"]["content"]["function"] == "s2.populationTooltip"

    _indicator_data, indicator_options, *_ = population_config("indicator")
    assert indicator_options["tooltip"] == {"enable": False}

    multiple_data, multiple_options, *_ = population_config("multiple")
    multiple_meta = {item["field"]: item for item in multiple_data["meta"]}
    assert multiple_meta["people-group-a"]["name"] == "A人群"
    assert multiple_meta["people-group-b"]["name"] == "B人群"
    assert multiple_options["tooltip"]["operation"] == {"hiddenColumns": True}
    assert multiple_options["tooltip"]["content"]["function"] == "s2.populationTooltip"

    initial, *_ = population_config("drill", False)
    drilled, *_ = population_config("drill", True)
    assert initial["fields"]["rows"] == ["level"]
    assert drilled["fields"]["rows"] == ["type"]
    assert initial["fields"]["values"] == ["value"]
    assert initial["data"][0]["value"]["values"][0] == [
        "月初信用卡支出",
        40000,
        "+3%",
        "+500",
    ]
    assert initial["data"] != drilled["data"]

    for function_name in (
        "s2.signedPercentFormatter",
        "s2.proportionBackground",
        "s2.comparisonDataCell",
        "s2.populationGroupColCell",
        "s2.populationTooltip",
    ):
        assert function_name in POPULATION_ANALYSIS_JS

    assert "gridTemplateColumns: 'minmax(80px, 1fr) auto'" in POPULATION_ANALYSIS_JS
    assert "root.style.background = token.colorBgElevated" in POPULATION_ANALYSIS_JS
    assert "s2PopulationHelpers.hierarchyValues(headInfo.cols)" in POPULATION_ANALYSIS_JS
    assert "s2PopulationHelpers.hierarchyValues(headInfo.rows)" in POPULATION_ANALYSIS_JS
    assert "token.colorSuccessBg" in POPULATION_ANALYSIS_JS
    assert "token.colorErrorBg" in POPULATION_ANALYSIS_JS
    assert "action: after > before ? 'merge' : 'mergeRejected'" in POPULATION_ANALYSIS_JS


def test_sheet_population_tooltip_renders_column_and_row_hierarchy():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is unavailable")

    script = f"""
const vm = require("node:vm");
class Element {{
    constructor(tag) {{ this.tag = tag; this.children = []; this.style = {{}}; this.textContent = ""; }}
    appendChild(child) {{ this.children.push(child); return child; }}
    addEventListener() {{}}
}}
const window = {{}};
const document = {{ createElement: (tag) => new Element(tag) }};
vm.runInNewContext({json.dumps(POPULATION_ANALYSIS_JS)}, {{ window, document }});
const cell = {{
    getMeta: () => ({{
        fieldValue: 52,
        valueField: "count",
        colQuery: {{ age: "19岁到25岁", city: "一二线城市", "$$extra$$": "count" }},
        rowQuery: {{ type: "有信用卡", job: "蓝领" }},
    }}),
    getActualText: () => "52",
    spreadsheet: {{ dataCfg: {{
        fields: {{ columns: ["age", "city"], rows: ["type", "job"] }},
        meta: [{{ field: "count", name: "数值" }}],
    }} }},
}};
const token = {{
    borderRadiusSM: 4, colorText: "#111", colorTextSecondary: "#666",
    colorTextTertiary: "#999", colorBgElevated: "#fff", colorSplit: "#ddd",
    fontFamily: "sans-serif", fontSizeSM: 12, fontWeightStrong: 600,
    lineHeightSM: 1.5, lineHeight: 1.5, colorTextLightSolid: "#fff",
    colorFillSecondary: "neutral", colorSuccessBg: "success-1", colorSuccessBgHover: "success-2",
    colorSuccessBorder: "success-3", colorSuccessBorderHover: "success-4",
    colorSuccessHover: "success-5", colorSuccess: "success-6",
    colorErrorBg: "error-1", colorErrorBgHover: "error-2", colorErrorBorder: "error-3",
    colorErrorBorderHover: "error-4", colorErrorHover: "error-5", colorError: "error-6",
}};
const functions = window.dashAntdFunctions.s2;
if (functions.deltaBackground(-50, null, null, {{}}, {{ token }}).fill !== "success-6") {{
    throw new Error("Negative delta did not use the strongest success token");
}}
if (functions.deltaBackground(100, null, null, {{}}, {{ token }}).fill !== "error-6") {{
    throw new Error("Positive delta did not use the strongest error token");
}}
if (functions.deltaBackground(0, null, null, {{}}, {{ token }}).fill !== "neutral") {{
    throw new Error("Zero delta did not use the neutral token");
}}
const result = window.dashAntdFunctions.s2.populationTooltip(
    cell,
    {{ data: {{
        headInfo: {{
            cols: [{{ value: "19岁到25岁" }}, {{ value: "一二线城市" }}],
            rows: [{{ value: "有信用卡" }}, {{ value: "蓝领" }}],
        }},
        details: [{{ name: "数值", value: 52 }}],
    }} }},
    {{ detailTitle: "数据详情", pathSeparator: "/", groupSeparator: "，" }},
    {{ token }},
);
const text = (node) => [node.textContent, ...node.children.flatMap(text)].filter(Boolean);
const content = text(result);
if (content[0] !== "19岁到25岁/一二线城市，有信用卡/蓝领") throw new Error(content.join(" | "));
if (!content.includes("数值") || !content.includes("52")) throw new Error(content.join(" | "));
"""
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)  # noqa: S603


def test_sheet_population_analysis_returns_to_all_after_drill_down():
    event_data = {"name": "tooltip:action", "detail": {"action": "drillDown"}}
    drilled = population_analysis_update(
        "drill",
        event_data,
        {"drilled": False, "merged": False, "revision": 0},
        "zh-cn",
        "sheet-population-sheet",
    )
    reset = population_analysis_update(
        "drill",
        event_data,
        drilled[-1],
        "zh-cn",
        "sheet-population-reset",
    )

    assert drilled[-1] == {"drilled": True, "merged": False, "revision": 1}
    assert drilled[-3] is False
    assert drilled[-2] == "sheet-population-1"
    assert drilled[0]["fields"]["rows"] == ["type"]
    assert drilled[2] == "gridAnalysis"
    assert reset[-1] == {"drilled": False, "merged": False, "revision": 2}
    assert reset[-3] is True
    assert reset[-2] == "sheet-population-2"
    assert reset[0]["fields"]["rows"] == ["level"]

    app = Dash(__name__)
    register_sheet_callbacks(app)
    callback = next(value for key, value in app.callback_map.items() if "sheet-population-state.data" in key)
    assert {"id": "sheet-population-reset", "property": "n_clicks"} in callback["inputs"]
    assert any(
        output.component_id == "sheet-population-sheet" and output.component_property == "key" for output in callback["output"]
    )


def test_sheet_population_analysis_restores_original_table_after_merge():
    initial_state = {"drilled": False, "merged": False, "revision": 0}
    merged = population_analysis_update(
        "drill",
        {
            "name": "tooltip:action",
            "detail": {"action": "merge", "mergedCount": 1},
        },
        initial_state,
        "zh-cn",
        "sheet-population-sheet",
    )
    reset = population_analysis_update(
        "drill",
        None,
        merged[-1],
        "zh-cn",
        "sheet-population-reset",
    )

    assert merged[-1] == {"drilled": False, "merged": True, "revision": 0}
    assert merged[-3] is False
    assert merged[-2] == "sheet-population-0"
    assert merged[0]["fields"]["rows"] == ["level"]
    assert reset[-1] == {"drilled": False, "merged": False, "revision": 1}
    assert reset[-3] is True
    assert reset[-2] == "sheet-population-1"
    assert reset[0] == population_config("drill")[0]


def test_navigation_function_prop_examples_render_from_docs_bundle(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src" / "assets"))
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
    assert isinstance(popup, WebElement)
    assert "更多标签页" in popup.text, popup.get_attribute("outerHTML")
    assert dash_duo.get_logs() == []


def test_button_download_example_includes_fastapi_link():
    link_button = component_props(browser_action())["children"][1]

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
    assert isinstance(back_top, WebElement)
    back_top.click()

    dash_duo.wait_for_text_to_equal("#float-button-back-top-output", "n_clicks: 1", timeout=10)


def test_api_table_cells_use_single_line_overflow_tooltips():
    table = component_props(api_table("Button"))["children"][1]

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
    assert (Path(__file__).parents[1] / "src" / "assets" / "images" / "heart.svg").is_file()
    assert (Path(__file__).parents[1] / "src" / "assets" / "images" / "panda.svg").is_file()


def test_api_table_only_shows_tooltip_for_overflowing_cells(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src" / "assets"))
    app.layout = html.Div([html.Div("Outside", id="tooltip-outside"), api_table("Button")])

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
    assert isinstance(overflow_cell, WebElement)

    assert dash_duo.driver.execute_script("return getComputedStyle(arguments[0]).whiteSpace", overflow_cell) == "nowrap"
    full_text = overflow_cell.text
    ActionChains(dash_duo.driver).move_to_element(overflow_cell).perform()
    tooltip = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (item for item in driver.find_elements(By.CSS_SELECTOR, ".ant-tooltip-container") if item.is_displayed()),
            False,
        )
    )
    assert isinstance(tooltip, WebElement)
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
    semantic_dom = json.loads((root / "src" / "resources" / "generated" / "semantic-dom.json").read_text(encoding="utf-8"))
    errors: list[str] = []

    def validate(
        file: Path,
        component: str,
        prop: str,
        shape: dict,
        value: ast.AST,
        prefix: str = "",
    ) -> None:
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

    for file in sorted((root / "src" / "layouts").rglob("*.py")):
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
                    validate(
                        file,
                        component,
                        keyword.arg,
                        semantic_dom[component][keyword.arg],
                        keyword.value,
                    )

    assert not errors, "\n".join(errors)
