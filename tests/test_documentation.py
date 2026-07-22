import json

import dash_antd_components as dac
from docs import create_app
from docs.app import _breadcrumb, _overview, _sidebar_items
from docs.catalog import COMPONENT_TO_PAGE, PAGES
from docs.docgen import API_PATH, DOCS_ROOT, METADATA_PATH, check
from docs.documents import DIRECTIVE, _api_table, demo_card, document_search_index, load_document, render_document
from docs.examples import DEMOS
from docs.i18n import (
    BUTTON_API_DESCRIPTIONS,
    DEMO_TEXT_EN,
    FLOAT_BUTTON_API_DESCRIPTIONS,
    ICON_API_DESCRIPTIONS,
    TYPOGRAPHY_API_DESCRIPTIONS,
    normalize_locale,
    text,
)


def test_every_export_belongs_to_one_primary_document():
    assigned = [component for page in PAGES for component in page.components]

    assert len(assigned) == len(set(assigned))
    assert set(assigned) == set(dac.__all__)
    assert set(COMPONENT_TO_PAGE) == set(dac.__all__)


def test_markdown_pages_and_directives_resolve():
    referenced_demos = set()
    for page in PAGES:
        metadata, markdown = load_document(page.key)
        assert metadata["key"] == page.key
        assert metadata["components"] == list(page.components)
        assert f"# {page.title}" not in markdown
        assert "## 代码演示" not in markdown
        for match in DIRECTIVE.finditer(markdown):
            if match.group(1) == "demo":
                demo_id = match.group(2).strip()
                assert demo_id in DEMOS
                assert DEMOS[demo_id].page == page.key
                referenced_demos.add(demo_id)
            elif match.group(1) == "api":
                assert {item.strip() for item in match.group(2).split(",")} <= set(page.components)

    assert referenced_demos == set(DEMOS)


def test_demo_descriptions_do_not_end_with_periods():
    for demo in DEMOS.values():
        for locale in ("zh-cn", "en-us"):
            assert not demo.description_for(locale).endswith(("。", "."))


def test_generated_api_is_current_and_compact():
    check()
    generated = json.loads(API_PATH.read_text(encoding="utf-8"))

    assert set(generated["components"]) == set(dac.__all__)
    assert API_PATH.stat().st_size < 3_000_000
    assert len(generated["metadata_sha256"]) == 64
    omitted_props = {"tabIndex", "role", "dir", "lang", "hidden"}
    assert all(
        omitted_props.isdisjoint(row["property"] for row in component["props"])
        for component in generated["components"].values()
    )
    button_props = {row["property"]: row for row in generated["components"]["Button"]["props"]}
    assert button_props["loadingIcon"]["global_config"] == "ConfigProvider.button.loadingIcon"
    assert button_props["loadingIcon"]["constructor_default"] == "not a Button argument"

    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    config_provider = next(item for item in metadata.values() if item["displayName"] == "ConfigProvider")
    button_config = config_provider["props"]["button"]["type"]["value"]
    for property_name, config_prop in button_config.items():
        assert button_props[property_name]["global_config"] == f"ConfigProvider.button.{property_name}"
        if property_name == "loadingIcon":
            assert button_props[property_name]["description"] == config_prop["description"]


def test_button_api_table_combines_metadata_with_bilingual_official_descriptions():
    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["Button"]["props"]
    generated_by_name = {row["property"]: row for row in generated}
    english_table = _api_table("Button", "en-us").children[1]
    chinese_table = _api_table("Button", "zh-cn").children[1]
    english_by_name = {row["property"]: row for row in english_table.dataSource}
    chinese_by_name = {row["property"]: row for row in chinese_table.dataSource}

    assert [column["dataIndex"] for column in english_table.columns] == [
        "property",
        "description",
        "type",
        "default",
        "global_config",
    ]
    assert [column["title"] for column in english_table.columns] == [
        "Property",
        "Description",
        "Type",
        "Default",
        "Global config",
    ]
    assert [column["title"] for column in chinese_table.columns] == ["属性", "说明", "类型", "默认值", "全局配置"]
    assert set(BUTTON_API_DESCRIPTIONS) == set(generated_by_name)
    assert english_by_name["color"]["description"] == (
        "Set the button color; defaults to primary when variant='solid'."
    )
    assert chinese_by_name["color"]["description"] == "设置按钮颜色；variant='solid' 时默认为 primary。"
    assert chinese_by_name["loadingIcon"]["description"] == (
        "设置 ConfigProvider 下所有 Button 的加载图标，仅支持全局配置。"
    )
    for property_name, generated_row in generated_by_name.items():
        assert english_by_name[property_name]["type"] == generated_row["python_type"]
        assert english_by_name[property_name]["default"] == generated_row["effective_default"]
        assert english_by_name[property_name]["global_config"] == generated_row["global_config"]


def test_float_button_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "float-button-basic",
        "float-button-type",
        "float-button-shape",
        "float-button-content",
        "float-button-tooltip",
        "float-button-group",
        "float-button-group-menu",
        "float-button-controlled",
        "float-button-placement",
        "float-button-badge",
        "float-button-back-top",
        "float-button-debounce",
    ]
    _, markdown = load_document("float-button")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS for demo_id in expected_demo_ids)
    assert all(demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    generated_components = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    for component_name, descriptions in FLOAT_BUTTON_API_DESCRIPTIONS.items():
        generated = generated_components[component_name]["props"]
        generated_by_name = {row["property"]: row for row in generated}
        english_table = _api_table(component_name, "en-us").children[1]
        chinese_table = _api_table(component_name, "zh-cn").children[1]
        english_by_name = {row["property"]: row for row in english_table.dataSource}
        chinese_by_name = {row["property"]: row for row in chinese_table.dataSource}

        assert set(descriptions) == set(generated_by_name)
        assert english_by_name["n_clicks"]["description"].startswith("Number of component clicks")
        assert chinese_by_name["n_clicks"]["description"].startswith("组件被点击的次数")

    float_button_defaults = {
        row["property"]: row["effective_default"] for row in generated_components["FloatButton"]["props"]
    }
    group_defaults = {
        row["property"]: row["effective_default"] for row in generated_components["FloatButtonGroup"]["props"]
    }
    back_top_defaults = {row["property"]: row["effective_default"] for row in generated_components["BackTop"]["props"]}
    assert float_button_defaults["shape"] == "'circle'"
    assert float_button_defaults["type"] == "'default'"
    assert group_defaults["placement"] == "'top'"
    assert group_defaults["closeIcon"] == "CloseOutlined"
    assert back_top_defaults["visibilityHeight"] == "400"
    assert back_top_defaults["duration"] == "450"


def test_icon_examples_and_api_match_the_supported_official_sections():
    expected_demo_ids = [
        "icon-basic",
        "icon-two-tone",
        "icon-style",
        "icon-iconfont",
        "icon-iconfont-multiple",
    ]
    _, markdown = load_document("icon")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS for demo_id in expected_demo_ids)
    assert all(demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    generated_components = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    for component_name in ("Icon", "IconFont"):
        generated_by_name = {row["property"]: row for row in generated_components[component_name]["props"]}
        chinese_table = _api_table(component_name, "zh-cn").children[1]
        chinese_by_name = {row["property"]: row for row in chinese_table.dataSource}
        assert set(ICON_API_DESCRIPTIONS[component_name]) == set(generated_by_name)
        assert set(chinese_by_name) == set(generated_by_name)
        assert chinese_by_name["spin"]["default"] == "False"

    icon_props = {row["property"]: row for row in generated_components["Icon"]["props"]}
    assert "Sequence[str]" in icon_props["twoToneColor"]["python_type"]
    assert "双色图标" in _api_table("Icon", "zh-cn").children[1].dataSource[1]["description"]

    multiple_source = DEMOS["icon-iconfont-multiple"].python_source
    assert "script_urls = [" in multiple_source
    assert "scriptUrl=script_urls" in multiple_source
    assert "icon-javascript" in multiple_source


def test_typography_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "typography-basic",
        "typography-title",
        "typography-text",
        "typography-editable",
        "typography-copyable",
        "typography-ellipsis",
        "typography-ellipsis-controlled",
        "typography-ellipsis-middle",
        "typography-suffix",
        "typography-table",
    ]
    _, markdown = load_document("typography")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS for demo_id in expected_demo_ids)
    assert all(demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    generated_components = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    for component_name, descriptions in TYPOGRAPHY_API_DESCRIPTIONS.items():
        generated = generated_components[component_name]["props"]
        generated_by_name = {row["property"]: row for row in generated}
        chinese_rows = _api_table(component_name, "zh-cn").children[1].dataSource

        assert set(descriptions) == set(generated_by_name)
        assert {row["property"] for row in chinese_rows} == set(generated_by_name)

    title_props = {row["property"]: row for row in generated_components["Title"]["props"]}
    text_props = {row["property"]: row for row in generated_components["Text"]["props"]}
    link_props = {row["property"]: row for row in generated_components["Link"]["props"]}
    assert "strong" not in title_props
    assert "keyboard" not in title_props
    assert title_props["level"]["effective_default"] == "1"
    assert text_props["ellipsis"]["effective_default"] == "False"
    assert link_props["refresh"]["effective_default"] == "False"
    assert "typography.updateText" in DEMOS["typography-editable"].javascript_source
    assert 'Input("typography-editable-basic", "children")' in DEMOS["typography-editable"].python_source
    assert 'Output("typography-editable-output", "children")' in DEMOS["typography-editable"].python_source
    ellipsis_source = DEMOS["typography-ellipsis"].python_source
    assert 'id="typography-ellipsis-basic"' in ellipsis_source
    assert "ellipsis=True" in ellipsis_source
    assert 'id="typography-ellipsis-expandable"' in ellipsis_source
    assert '"rows": 2, "expandable": True, "symbol": "more"' in ellipsis_source
    assert ellipsis_source.count('"tooltip": "I am ellipsis now!"') == 2
    assert ellipsis_source.count('style={"width": 200}') == 2
    assert 'Output("typography-ellipsis-text", "style")' in ellipsis_source
    assert 'Output("typography-ellipsis-code", "style")' in ellipsis_source
    assert "typography.syncExpanded" in DEMOS["typography-ellipsis-controlled"].javascript_source
    controlled_source = DEMOS["typography-ellipsis-controlled"].python_source
    assert "max=20" in controlled_source
    assert "copyable=True" in controlled_source
    assert 'expandable": "collapsible"' in controlled_source
    assert " * 20" in controlled_source


def test_all_documents_render_to_dash_components():
    def relative(path):
        return path

    for page in PAGES:
        rendered = render_document(page.key, relative)
        descriptor = rendered.to_plotly_json()
        assert descriptor["namespace"] == "dash_html_components"


def test_usage_app_is_thin_and_registers_document_routes():
    source = (DOCS_ROOT.parent / "usage.py").read_text(encoding="utf-8")
    app = create_app()

    assert len(source.splitlines()) < 20
    layout = app.layout() if callable(app.layout) else app.layout
    serialized_layout = str(layout.to_plotly_json())
    assert "usage-content" in serialized_layout
    assert "usage-top-progress" in serialized_layout
    assert "usage-route-progress-target" not in serialized_layout
    assert "usage-demo-code-prism" in serialized_layout
    assert "wrapLongLines=True" in serialized_layout
    assert "triggerSubMenuAction='click'" in serialized_layout
    assert "persisted_props=['collapsed']" in serialized_layout
    assert "persistence_type='local'" in serialized_layout
    assert "usage-search-modal" not in serialized_layout
    assert "usage-search-container" in serialized_layout
    assert "usage-search-results-panel" in serialized_layout
    assert "InputSearch" in serialized_layout
    assert "usage-search-button-mobile" not in serialized_layout
    assert "usage-search-tooltip" not in serialized_layout
    assert "输入组件名称搜索..." in serialized_layout
    assert "data-search-key" in serialized_layout
    assert "usage-theme-menu" in serialized_layout
    assert "darkSubMenuItemBg" in serialized_layout
    assert "darkItemBg" in serialized_layout
    assert "darkPopupBg" in serialized_layout
    assert "#111d35" in serialized_layout
    assert "#0c172b" in serialized_layout
    assert "usage-language-trigger" in serialized_layout
    assert "usage-language-tooltip" in serialized_layout
    assert "btn-inner" in serialized_layout
    assert "TranslationOutlined" not in serialized_layout
    assert "usage-help-button" not in serialized_layout
    assert "usage-user-menu" not in serialized_layout
    index = app.server.test_client().get("/").get_data(as_text=True)
    assert "data-dash-startup-loading" in index
    assert "dash_startup_loading_plugin" in index
    assert "#react-entry-point" in index
    assert "[data-dac-async-placeholder]" in index
    assert "usage-boot-loading" not in app.index_string
    assert "--ant-layout-body-bg:var(--usage-layout-bg)" in app.index_string
    assert any(
        {("usage-location", "pathname"), ("usage-location", "hash")}
        <= {(item["id"], item["property"]) for item in callback["inputs"]}
        for callback in app.callback_map.values()
    )
    assert any(
        ("usage-sidebar-menu.openKeys" in output or "..usage-sidebar-menu.openKeys..." in output)
        and {("usage-sider", "collapsed")} <= {(item["id"], item["property"]) for item in callback["inputs"]}
        for output, callback in app.callback_map.items()
    )

    bundle = (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert 'darkItemBg: "#111d35"' in bundle
    assert 'darkPopupBg: "#111d35"' in bundle
    assert 'darkSubMenuItemBg: "#0c172b"' in bundle
    assert "dacfuncs.layout.toggleSider" in bundle
    assert 'set_props("usage-sider", { collapsed: !collapsed })' in bundle
    assert "event.ctrlKey || event.metaKey" in bundle
    assert "dacfuncs.search.open" in bundle


def test_example_route_is_present_in_initial_dash_layout():
    app = create_app()
    client = app.server.test_client()

    response = client.get(
        "/_dash-layout",
        headers={"Referer": "http://localhost/examples/button"},
    )

    assert response.status_code == 200
    layout = response.get_json()
    serialized = json.dumps(layout, ensure_ascii=False)

    def find_props(value, component_id):
        if isinstance(value, dict):
            props = value.get("props", {})
            if props.get("id") == component_id:
                return props
            for child in value.values():
                match = find_props(child, component_id)
                if match is not None:
                    return match
        elif isinstance(value, list):
            for child in value:
                match = find_props(child, component_id)
                if match is not None:
                    return match
        return None

    assert '"data-usage-demo-id": "button"' in serialized
    assert find_props(layout, "usage-sider")["hidden"] is True
    assert find_props(layout, "usage-header")["hidden"] is True


def test_english_locale_covers_navigation_documents_demos_and_search():
    app = create_app()
    relative = app.get_relative_path

    assert normalize_locale({"locale": "en-us"}) == "en-us"
    assert text("overview", "en-us") == "Overview"
    assert set(DEMO_TEXT_EN) == set(DEMOS)
    assert _sidebar_items(app, "en-us")[0]["label"] == "Overview"
    assert "Overview" in str(_breadcrumb(app, locale="en-us"))
    assert "Overview content is coming soon" in str(_overview("en-us"))

    button_document = str(render_document("button", relative, "en-us"))
    assert "Type presets" in button_document
    assert "View demo code" in button_document
    assert "Property" in button_document
    assert "按钮示例" not in button_document

    chinese_button_document = str(render_document("button", relative, "zh-cn"))
    assert "Set the button color; defaults to primary when variant='solid'." in button_document
    assert "设置按钮颜色；variant='solid' 时默认为 primary。" in chinese_button_document

    modal_demo = str(demo_card(DEMOS["modal"], relative, "en-us"))
    assert "Open modal" in modal_demo
    assert "Basic modal" in modal_demo
    assert "打开模态框" not in modal_demo

    search_index = document_search_index(relative, "en-us")
    button_result = next(item for item in search_index if item["key"] == "button")
    assert button_result["label"] == "Button"
    assert button_result["category"] == "General"
    assert "Button demo" in DEMOS["loading"].python_source_for("en-us")


def test_dash_specific_demos_are_explicitly_marked():
    dash_demo_ids = {
        "button-debounce",
        "config-provider-theme-token",
        "float-button-debounce",
        "loading",
        "browser-action",
    }
    assert all(DEMOS[demo_id].source == "dash" for demo_id in dash_demo_ids)
    assert all(demo.source == "antd" for demo_id, demo in DEMOS.items() if demo_id not in dash_demo_ids)

    document = render_document("button", lambda path: path)
    left_column, right_column = document.children[0].children
    assert [ribbon.children.id for ribbon in left_column.children[-3:]] == [
        "button-debounce",
        "loading",
        "browser-action",
    ]
    assert all(getattr(card, "text", None) != "Dash" for card in right_column.children)
    assert [ribbon.text for ribbon in left_column.children[-3:]] == ["Dash", "Dash", "Dash"]

    float_button_document = render_document("float-button", lambda path: path)
    float_left_column, float_right_column = float_button_document.children[0].children
    assert all(getattr(card, "text", None) != "Dash" for card in float_left_column.children)
    assert float_right_column.children[-1].children.id == "float-button-debounce"
    assert float_right_column.children[-1].text == "Dash"

    back_top_layout = DEMOS["float-button-back-top"].layout()
    debounce_layout = DEMOS["float-button-debounce"].layout()
    assert debounce_layout.className == back_top_layout.className
    assert "h-64" in back_top_layout.children[0].className
    assert "h-64" in debounce_layout.children[0].className


def test_standard_button_demos_cover_the_official_ant_design_examples():
    icon_source = DEMOS["button-icon"].python_source
    placement_source = DEMOS["button-icon-placement"].python_source
    size_source = DEMOS["button-size"].python_source
    disabled_source = DEMOS["button-disabled"].python_source
    loading_source = DEMOS["button-loading"].python_source
    loading_javascript = DEMOS["button-loading"].javascript_source
    multiple_source = DEMOS["button-multiple"].python_source
    block_source = DEMOS["button-block"].python_source
    disabled_background_source = DEMOS["button-disabled-background"].python_source

    assert "dac.Tooltip" in icon_source
    assert 'type="text"' in icon_source
    assert 'href="https://www.google.com"' in icon_source
    assert 'titlePlacement="start"' in placement_source
    assert 'iconPlacement="end"' in placement_source
    assert '"download-round-icon"' in size_source
    assert '"download-label"' in size_source
    assert '"Href Primary"' in disabled_source
    assert '"Danger Text"' in disabled_source
    assert '"Danger Link"' in disabled_source
    assert '"Ghost (disabled)"' in disabled_source
    assert "button.showLoading" in loading_source
    assert '"button-loading-custom"' in loading_source
    assert "dacfuncs.button.showLoading" in loading_javascript
    assert "dash_clientside.set_props(id, { loading: true })" in loading_javascript
    assert "}, 3000);" in loading_javascript
    assert 'Output("button-multiple-output", "children")' in multiple_source
    assert 'Input("button-multiple-actions", "n_clicks")' in multiple_source
    assert 'Input("button-multiple-menu", "n_clicks")' in multiple_source
    assert 'State("button-multiple-menu", "activeKey")' in multiple_source
    assert 'return f"Clicked: {labels.get(active_key, active_key)}"' in multiple_source
    assert 'dac.Button("text", type="text", block=True)' in block_source
    assert '"Dashed Button"' in disabled_background_source
    assert '"dashedBgDisabled"' in disabled_background_source


def test_chinese_spacing_demo_keeps_chinese_children_in_english_layout_and_source():
    layout = str(DEMOS["button-chinese-space"].layout_for("en-us"))
    source = DEMOS["button-chinese-space"].python_source_for("en-us")

    assert layout.count("确定") == 2
    assert "OK" not in layout
    assert 'dac.Button("确定"' in source
    assert 'dac.Button("OK"' not in source


def test_docs_directory_contains_only_documentation_sources_and_generated_data():
    unexpected = [
        path
        for path in DOCS_ROOT.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".md", ".json", ".py"}
    ]
    assert unexpected == []
