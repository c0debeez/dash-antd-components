import ast
import inspect
import json
import re

from babel.support import Translations
from dash.development.base_component import Component

import dash_antd_components as dac
from docs import create_app
from docs.app import (
    CLIENT_ERROR_SINK_ID,
    CLIENT_ERROR_STORE_ID,
    ERROR_FRAGMENT_ID,
    ERROR_MESSAGE_MAX_COUNT,
    ERROR_MESSAGE_MAX_LENGTH,
    FONT_FAMILY,
    _breadcrumb,
    _direction_switch_icon,
    _handle_callback_error,
    _not_found,
    _overview,
    _register_app_callbacks,
    _sidebar_items,
    _theme_switch_icon,
)
from docs.catalog import COMPONENT_NAME_MAPPINGS, COMPONENT_TO_PAGE, PAGES, REACT_COMPONENT_NAME_OVERRIDES
from docs.docgen import API_PATH, DOCS_ROOT, METADATA_PATH, check
from docs.documents import (
    DIRECTIVE,
    I18N_DIRECTIVE,
    _api_table,
    demo_card,
    document_search_index,
    load_document,
    localize_markdown,
    render_document,
)
from docs.examples import DEMOS
from docs.examples.other.config_provider import LOCALE_OPTIONS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT
from docs.i18n import (
    ANCHOR_API_DESCRIPTIONS,
    AUTO_COMPLETE_API_DESCRIPTIONS,
    BREADCRUMB_API_DESCRIPTIONS,
    BUTTON_API_DESCRIPTIONS,
    CASCADER_API_DESCRIPTIONS,
    CHECKBOX_API_DESCRIPTIONS,
    COLOR_PICKER_API_DESCRIPTIONS,
    COMPONENT_API_DESCRIPTIONS,
    CONFIG_PROVIDER_API_DESCRIPTIONS,
    DEMO_TEXT_EN,
    DIVIDER_API_DESCRIPTIONS,
    DROP_DOWN_API_DESCRIPTIONS,
    FLEX_API_DESCRIPTIONS,
    FLOAT_BUTTON_API_DESCRIPTIONS,
    GRID_API_DESCRIPTIONS,
    ICON_API_DESCRIPTIONS,
    LAYOUT_API_DESCRIPTIONS,
    MARKDOWN_API_DESCRIPTIONS,
    MASONRY_API_DESCRIPTIONS,
    MENU_API_DESCRIPTIONS,
    PAGINATION_API_DESCRIPTIONS,
    SKELETON_API_DESCRIPTIONS,
    SPACE_API_DESCRIPTIONS,
    SPLITTER_API_DESCRIPTIONS,
    STEPS_API_DESCRIPTIONS,
    TAB_PANE_API_DESCRIPTIONS,
    TABS_API_DESCRIPTIONS,
    TRANSLATIONS,
    TYPOGRAPHY_API_DESCRIPTIONS,
    normalize_locale,
    text,
)
from docs.i18n_catalog import LOCALE_ROOT, validate_catalogs

CHINESE_TEXT = re.compile(r"[\u3400-\u9fff]")


def _visible_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, Component):
        for prop_name in value._prop_names:
            if hasattr(value, prop_name):
                yield from _visible_strings(getattr(value, prop_name))
    elif isinstance(value, dict):
        for item in value.values():
            yield from _visible_strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _visible_strings(item)


def _find_component(value, component_id):
    if isinstance(value, Component):
        if getattr(value, "id", None) == component_id:
            return value
        for prop_name in value._prop_names:
            if hasattr(value, prop_name):
                match = _find_component(getattr(value, prop_name), component_id)
                if match is not None:
                    return match
    elif isinstance(value, dict):
        for item in value.values():
            match = _find_component(item, component_id)
            if match is not None:
                return match
    elif isinstance(value, (list, tuple)):
        for item in value:
            match = _find_component(item, component_id)
            if match is not None:
                return match
    return None


def _untranslated_demo_layouts():
    untranslated_layouts = {}
    for demo_id, demo in DEMOS.items():
        if not demo.translate_layout:
            continue
        untranslated = {value for value in _visible_strings(demo.layout_for("en-us")) if CHINESE_TEXT.search(value)} - {"中文"}
        if untranslated:
            untranslated_layouts[demo_id] = untranslated
    return untranslated_layouts


def _untranslated_demo_sources():
    untranslated_sources = {}
    for demo_id, demo in DEMOS.items():
        if not demo.translate_python_source:
            continue
        source = demo.python_source_for("en-us").replace('"中文"', "").replace("'中文'", "")
        untranslated = [line for line in source.splitlines() if CHINESE_TEXT.search(line)]
        if untranslated:
            untranslated_sources[demo_id] = untranslated
    return untranslated_sources


def _untranslated_documents():
    untranslated_documents = {}
    for page in PAGES:
        _, markdown = load_document(page.key)
        untranslated = [line for line in localize_markdown(markdown, "en-us").splitlines() if CHINESE_TEXT.search(line)]
        if untranslated:
            untranslated_documents[page.key] = untranslated
    return untranslated_documents


def test_docs_config_provider_uses_bundled_alibaba_sans():
    expected = (
        "AlibabaSans, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, "
        "'Helvetica Neue', Arial, 'Noto Sans', sans-serif, 'Apple Color Emoji', "
        "'Segoe UI Emoji', 'Segoe UI Symbol', 'Noto Color Emoji'"
    )
    root = DOCS_ROOT.parent
    app_source = (root / "docs" / "app.py").read_text(encoding="utf-8")
    css_source = (root / "tailwind.css").read_text(encoding="utf-8")
    font_path = root / "assets" / "alibaba-sans.woff2"

    assert FONT_FAMILY == expected
    assert '"fontFamily": FONT_FAMILY' in app_source
    assert "token: {fontFamily: __FONT_FAMILY__}" in app_source
    assert 'font-family: "AlibabaSans"' in css_source
    assert 'url("./alibaba-sans.woff2") format("woff2")' in css_source
    assert font_path.read_bytes()[:4] == b"wOF2"


def test_documentation_locales_use_babel_catalogs():
    assert set(TRANSLATIONS) == {"zh-cn", "en-us"}
    assert all(isinstance(catalog, Translations) for catalog in TRANSLATIONS.values())
    assert validate_catalogs() == []
    assert (LOCALE_ROOT / "docs.pot").is_file()
    assert all(
        (LOCALE_ROOT / locale / "LC_MESSAGES" / f"docs.{suffix}").is_file()
        for locale in ("zh_CN", "en_US")
        for suffix in ("po", "mo")
    )
    assert text("overview", "zh-cn") == "概览"
    assert text("overview", "en-us") == "Overview"


def test_markdown_uses_gettext_directives_instead_of_inline_locale_blocks():
    for page in PAGES:
        _, markdown = load_document(page.key)
        assert "<!-- locale:" not in markdown
        assert "<!-- /locale -->" not in markdown


def test_header_switch_icons_serialize_typed_aria_and_mask_styles():
    theme_props = _theme_switch_icon().to_plotly_json()["props"]
    direction_props = _direction_switch_icon("rtl").to_plotly_json()["props"]

    assert theme_props["aria-hidden"] is True
    assert theme_props["style"]["maskImage"].startswith("url('data:image/svg+xml;base64,")
    assert direction_props["aria-hidden"] is True
    assert direction_props["style"]["transform"] == "scaleX(-1)"


def test_not_found_page_links_back_to_the_documentation_home():
    chinese = _not_found("zh-cn", lambda path: f"/prefix{path}")
    english = _not_found("en-us", lambda path: f"/prefix{path}")

    assert chinese.status == "404"
    assert chinese.title == "404"
    assert chinese.subTitle == "你访问的页面貌似不存在？"
    assert chinese.extra.type == "primary"
    assert chinese.extra.href == "/prefix/"
    assert chinese.extra.children[1] == "返回Dash Ant Design首页"
    assert english.subTitle == "The page you visited does not seem to exist."
    assert english.extra.children[1] == "Back to Dash Ant Design home"


def test_auto_complete_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "auto-complete-basic",
        "auto-complete-options",
        "auto-complete-custom-input",
        "auto-complete-case-insensitive",
        "auto-complete-certain-category",
        "auto-complete-uncertain-category",
        "auto-complete-status",
        "auto-complete-variant",
        "auto-complete-clear",
        "auto-complete-style-class",
        "auto-complete-dash-state",
    ]
    _, markdown = load_document("auto-complete")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert "Dash 中导出的组件为 `dac.AutoComplete`" in chinese
    assert "The exported Dash component is `dac.AutoComplete`" not in chinese
    assert "The exported Dash component is `dac.AutoComplete`" in english
    assert "Dash 中导出的组件为 `dac.AutoComplete`" not in english
    assert "`showSearch.filterOption`" in chinese
    assert "`showSearch.filterOption`" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    props = {row["property"]: row for row in generated["AutoComplete"]["props"]}
    assert set(props) == set(AUTO_COMPLETE_API_DESCRIPTIONS)
    assert props["popupMatchSelectWidth"]["effective_default"] == "True"
    assert props["defaultActiveFirstOption"]["effective_default"] == "True"
    assert props["allowClear"]["effective_default"] == "False"
    assert props["backfill"]["effective_default"] == "False"
    assert props["children"]["effective_default"] == "dac.Input()"
    assert props["disabled"]["effective_default"] == "False"
    assert props["getPopupContainer"]["effective_default"] == "document.body"
    assert props["showSearch"]["effective_default"] == "True"
    assert props["variant"]["effective_default"] == "'outlined'"
    assert props["virtual"]["effective_default"] == "True"
    assert props["size"]["react_type"] == '"small" | "medium" | "large"'
    assert props["value"]["react_type"] == "string"
    assert props["selectedValue"]["react_type"] == "string"
    assert props["classNames"]["global_config"] == "ConfigProvider.autoComplete.classNames"
    assert props["styles"]["global_config"] == "ConfigProvider.autoComplete.styles"
    assert props["disabled"]["global_config"] == "ConfigProvider.componentDisabled"
    assert props["size"]["global_config"] == "ConfigProvider.componentSize"
    assert props["virtual"]["global_config"] == "ConfigProvider.virtual"

    assert "def _repeat_options(search_text):" in DEMOS["auto-complete-basic"].python_callback
    custom_input_source = DEMOS["auto-complete-custom-input"].python_source
    assert "dac.TextAreaInput(" in custom_input_source
    assert 'placeholder="请输入"' in custom_input_source
    assert 'className="custom"' in custom_input_source
    assert 'style={"height": 50}' in custom_input_source
    assert '"options": [' in DEMOS["auto-complete-certain-category"].python_source
    certain_callback = DEMOS["auto-complete-certain-category"].python_callback
    assert 'Output("auto-complete-certain-input", "value")' in certain_callback
    assert 'Input("auto-complete-certain", "selectedValue")' in certain_callback
    assert "popupMatchSelectWidth=True" in DEMOS["auto-complete-uncertain-category"].python_source
    assert '"function": "autoComplete.caseInsensitive"' in (DEMOS["auto-complete-case-insensitive"].python_source)
    assert '"function": "autoComplete.semanticStyles"' in DEMOS["auto-complete-style-class"].python_source
    assert 'Input("auto-complete-state", "selectedValue")' in (DEMOS["auto-complete-dash-state"].python_callback)


def test_cascader_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "cascader-basic",
        "cascader-default-value",
        "cascader-custom-trigger",
        "cascader-hover",
        "cascader-disabled-option",
        "cascader-change-on-select",
        "cascader-multiple",
        "cascader-checked-strategy",
        "cascader-size",
        "cascader-custom-render",
        "cascader-search",
        "cascader-lazy",
        "cascader-fields",
        "cascader-prefix-suffix",
        "cascader-custom-popup",
        "cascader-placement",
        "cascader-variant",
        "cascader-status",
        "cascader-style-class",
        "cascader-panel",
        "cascader-dash-state",
    ]
    _, markdown = load_document("cascader")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert "Dash 中导出 `dac.Cascader` 和 `dac.CascaderPanel`" in chinese
    assert "Dash exports `dac.Cascader` and `dac.CascaderPanel`" not in chinese
    assert "Dash exports `dac.Cascader` and `dac.CascaderPanel`" in english
    assert "Dash 中导出 `dac.Cascader` 和 `dac.CascaderPanel`" not in english
    assert "`SHOW_PARENT` 或 `SHOW_CHILD`" in chinese
    assert "`SHOW_PARENT` or `SHOW_CHILD`" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    cascader_props = {row["property"]: row for row in generated["Cascader"]["props"]}
    panel_props = {row["property"]: row for row in generated["CascaderPanel"]["props"]}
    assert set(cascader_props) == set(CASCADER_API_DESCRIPTIONS["Cascader"])
    assert set(panel_props) == set(CASCADER_API_DESCRIPTIONS["CascaderPanel"])
    assert cascader_props["allowClear"]["effective_default"] == "True"
    assert cascader_props["defaultValue"]["effective_default"] == "[]"
    assert cascader_props["expandTrigger"]["effective_default"] == "'click'"
    assert cascader_props["placement"]["effective_default"] == "'bottomLeft'"
    assert cascader_props["showCheckedStrategy"]["effective_default"] == "'SHOW_PARENT'"
    assert cascader_props["showCheckedStrategy"]["python_type"] == ("Optional[Literal['SHOW_PARENT', 'SHOW_CHILD']]")
    assert cascader_props["showSearch"]["effective_default"] == "False"
    assert cascader_props["size"]["react_type"] == '"small" | "medium" | "large"'
    assert cascader_props["size"]["effective_default"] == "'medium'"
    assert cascader_props["variant"]["effective_default"] == "'outlined'"
    assert cascader_props["allowClear"]["global_config"] == "ConfigProvider.cascader.clearIcon"
    assert cascader_props["classNames"]["global_config"] == "ConfigProvider.cascader.classNames"
    assert cascader_props["disabled"]["global_config"] == "ConfigProvider.componentDisabled"
    assert cascader_props["showSearch"]["global_config"] == "ConfigProvider.cascader.searchIcon"
    assert cascader_props["styles"]["global_config"] == "ConfigProvider.cascader.styles"
    assert panel_props["multiple"]["effective_default"] == "False"
    assert panel_props["n_changes"]["effective_default"] == "0"

    strategy_props = dac.Cascader(
        multiple=True,
        showCheckedStrategy="SHOW_CHILD",
    ).to_plotly_json()["props"]
    assert strategy_props["showCheckedStrategy"] == "SHOW_CHILD"
    assert 'showCheckedStrategy="SHOW_CHILD"' in DEMOS["cascader-checked-strategy"].python_source

    assert '"function": "cascader.filter"' in DEMOS["cascader-search"].python_source
    lazy_demo = DEMOS["cascader-lazy"]
    assert "loadData=True" in lazy_demo.python_source
    assert 'Input("cascader-lazy", "loadedOptions")' in lazy_demo.python_callback
    assert lazy_demo.javascript_source == ""
    assert '"function": "cascader.popupRender"' in DEMOS["cascader-custom-popup"].python_source
    assert '"function": "cascader.semanticStyles"' in DEMOS["cascader-style-class"].python_source
    state_callback = DEMOS["cascader-dash-state"].python_callback
    assert 'Input("cascader-state", "selectedOptions")' in state_callback
    assert 'Input("cascader-state", "searchValue")' in state_callback
    assert 'Input("cascader-state", "open")' in state_callback
    assert "n_open_changes" not in state_callback


def test_checkbox_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "checkbox-basic",
        "checkbox-controlled",
        "checkbox-check-all",
        "checkbox-style-class",
        "checkbox-disabled",
        "checkbox-group",
        "checkbox-layout",
        "checkbox-dash-state",
    ]
    _, markdown = load_document("checkbox")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert "Dash 中导出的组件为 `dac.Checkbox` 和 `dac.CheckboxGroup`" in chinese
    assert "The exported Dash components are `dac.Checkbox` and `dac.CheckboxGroup`" in english
    assert "## 何时使用" in chinese
    assert "## When To Use" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    checkbox_props = {row["property"]: row for row in generated["Checkbox"]["props"]}
    group_props = {row["property"]: row for row in generated["CheckboxGroup"]["props"]}
    assert set(checkbox_props) == set(CHECKBOX_API_DESCRIPTIONS["Checkbox"])
    assert set(group_props) == set(CHECKBOX_API_DESCRIPTIONS["CheckboxGroup"])
    assert checkbox_props["checked"]["effective_default"] == "False"
    assert checkbox_props["defaultChecked"]["effective_default"] == "False"
    assert checkbox_props["indeterminate"]["effective_default"] == "False"
    assert checkbox_props["value"]["react_type"] == "string | number | boolean"
    assert checkbox_props["classNames"]["version"] == "6.0.0"
    assert checkbox_props["styles"]["version"] == "6.0.0"
    assert checkbox_props["disabled"]["global_config"] == "ConfigProvider.componentDisabled"
    assert group_props["defaultValue"]["effective_default"] == "[]"
    assert group_props["options"]["effective_default"] == "[]"
    assert group_props["value"]["effective_default"] == "[]"
    assert '"function": "checkbox.semanticClassNames"' in DEMOS["checkbox-style-class"].python_source
    assert "dacfuncs.checkbox.semanticClassNames =" in (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert 'Input("checkbox-check-all", "n_changes")' in DEMOS["checkbox-check-all"].python_callback
    assert 'Input("checkbox-state", "n_focus")' in DEMOS["checkbox-dash-state"].python_callback


def test_color_picker_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "color-picker-basic",
        "color-picker-controlled",
        "color-picker-size",
        "color-picker-line-gradient",
        "color-picker-text-render",
        "color-picker-disabled-alpha",
        "color-picker-clear",
        "color-picker-disabled",
        "color-picker-custom-trigger",
        "color-picker-trigger-event",
        "color-picker-format",
        "color-picker-presets",
        "color-picker-panel-render",
        "color-picker-style-class",
        "color-picker-dash-state",
    ]
    _, markdown = load_document("color-picker")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert "Dash 中导出的组件为 `dac.ColorPicker`" in chinese
    assert "The exported Dash component is `dac.ColorPicker`" in english
    assert "## 何时使用" in chinese
    assert "## When To Use" in english
    assert "`n_change_completes`" in chinese
    assert "`n_change_completes`" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    props = {row["property"]: row for row in generated["ColorPicker"]["props"]}
    assert set(props) == set(COLOR_PICKER_API_DESCRIPTIONS)
    assert props["allowClear"]["effective_default"] == "False"
    assert props["arrow"]["effective_default"] == "True"
    assert props["defaultFormat"]["effective_default"] == "'hex'"
    assert props["mode"]["effective_default"] == "'single'"
    assert props["open"]["effective_default"] == "False"
    assert props["placement"]["effective_default"] == "'bottomLeft'"
    assert props["showText"]["effective_default"] == "False"
    assert props["size"]["react_type"] == '"small" | "medium" | "large"'
    assert props["size"]["effective_default"] == "'medium'"
    assert props["trigger"]["effective_default"] == "'click'"
    assert props["arrow"]["global_config"] == "ConfigProvider.colorPicker.arrow"
    assert props["classNames"]["global_config"] == "ConfigProvider.colorPicker.classNames"
    assert props["disabled"]["global_config"] == "ConfigProvider.componentDisabled"
    assert props["styles"]["global_config"] == "ConfigProvider.colorPicker.styles"
    assert props["size"]["global_config"] == "ConfigProvider.componentSize"

    assert 'mode=["single", "gradient"]' in DEMOS["color-picker-line-gradient"].python_source
    assert DEMOS["color-picker-line-gradient"].python_source.count("allowClear=True") == 2
    assert '"color-picker-controlled-change"' in DEMOS["color-picker-controlled"].python_source
    assert '"color-picker-controlled-complete"' in DEMOS["color-picker-controlled"].python_source
    controlled_callback = DEMOS["color-picker-controlled"].python_callback
    assert "app.clientside_callback(" in controlled_callback
    assert 'Input("color-picker-controlled-change", "n_changes")' in controlled_callback
    assert 'Input("color-picker-controlled-complete", "n_change_completes")' in controlled_callback
    assert 'State("color-picker-controlled-change", "value")' in controlled_callback
    assert 'State("color-picker-controlled-complete", "completeValue")' in controlled_callback
    assert controlled_callback.count('Output("color-picker-controlled-change", "value")') == 1
    assert controlled_callback.count('Output("color-picker-controlled-complete", "value")') == 1
    assert "ctx.triggered_id" not in controlled_callback
    assert "value=DEFAULT_COLOR, allowClear=True" in DEMOS["color-picker-clear"].python_source
    assert DEMOS["color-picker-disabled-alpha"].python_source.count("dac.ColorPicker") == 1
    assert '"function": "colorPicker.customText"' in DEMOS["color-picker-text-render"].python_source
    assert '"function": "colorPicker.titlePanelRender"' in DEMOS["color-picker-panel-render"].python_source
    assert '"function": "colorPicker.horizontalPanelRender"' in DEMOS["color-picker-panel-render"].python_source
    panel_javascript = DEMOS["color-picker-panel-render"].javascript_source
    assert "var dac = window.dash_antd_components" in panel_javascript
    assert "React.createElement(dac.Flex" in panel_javascript
    assert "dac.Text" in panel_javascript
    assert "dac.Row" in panel_javascript
    assert panel_javascript.count("React.createElement(dac.Col") == 2
    assert "React.createElement(dac.Divider" in panel_javascript
    assert 'orientation: "vertical"' in panel_javascript
    assert '"function": "colorPicker.semanticStyles"' in DEMOS["color-picker-style-class"].python_source
    bundle = (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert "dacfuncs.colorPicker.titlePanelRender =" in bundle
    assert "dacfuncs.colorPicker.horizontalPanelRender =" in bundle
    color_picker_fragment = (DOCS_ROOT.parent / "src/components/fragments/ColorPicker.tsx").read_text(encoding="utf-8")
    assert 'renderDashSlotAtPath(resolvedPanelRender(...args), ["panelRender"])' in color_picker_fragment
    state_callback = DEMOS["color-picker-dash-state"].python_callback
    assert 'Input("color-picker-state", "completeValue")' in state_callback
    assert 'Input("color-picker-state", "n_change_completes")' in state_callback
    assert 'Input("color-picker-state", "n_format_changes")' not in state_callback
    assert 'Input("color-picker-state", "n_open_changes")' not in state_callback


def test_anchor_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "anchor-basic",
        "anchor-horizontal",
        "anchor-static",
        "anchor-on-click",
        "anchor-custom-highlight",
        "anchor-target-offset",
        "anchor-on-change",
        "anchor-replace",
        "anchor-style-class",
    ]
    _, markdown = load_document("anchor")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)
    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert '<h3 id="anchor-item">AnchorItem</h3>' in chinese
    assert "### Dash 适配" in chinese
    assert "`items` 中的每一项支持以下字段" in chinese
    assert "Each item in `items` supports the following fields" not in chinese
    assert "### Dash 适配" in chinese
    assert "### Dash adaptation" not in chinese
    assert "Each item in `items` supports the following fields" in english
    assert "`items` 中的每一项支持以下字段" not in english
    assert "### Dash adaptation" in english
    assert "### Dash 适配" not in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["Anchor"]["props"]
    by_name = {row["property"]: row for row in generated}
    assert set(by_name) == set(ANCHOR_API_DESCRIPTIONS)
    assert by_name["affix"]["effective_default"] == "True"
    assert by_name["bounds"]["effective_default"] == "5"
    assert by_name["direction"]["effective_default"] == "'vertical'"
    assert by_name["replace"]["effective_default"] == "False"
    assert by_name["showInkInFixed"]["effective_default"] == "False"
    assert by_name["targetContainer"]["effective_default"] == "window"
    assert by_name["classNames"]["global_config"] == "ConfigProvider.anchor.classNames"
    assert by_name["styles"]["global_config"] == "ConfigProvider.anchor.styles"
    assert by_name["items"]["version"] == "5.1.0; targetOffset: 6.4.0"

    assert "dac.Col(" in DEMOS["anchor-basic"].python_source
    assert 'targetContainer=".anchor-basic-viewport"' in DEMOS["anchor-basic"].python_source
    assert '"title": "第三部分"' in DEMOS["anchor-basic"].python_source
    assert 'direction="horizontal"' in DEMOS["anchor-horizontal"].python_source
    assert '"children": [' in DEMOS["anchor-static"].python_source
    assert "getCurrentAnchor" not in DEMOS["anchor-static"].python_source
    assert 'targetContainer="#usage-content-scroll"' in DEMOS["anchor-static"].python_source
    assert "targetOffset=154" in DEMOS["anchor-target-offset"].python_source
    assert 'className="absolute start-0 top-0 z-10 h-[9.6rem] w-3/4' in DEMOS["anchor-target-offset"].python_source
    assert "onClick" not in DEMOS["anchor-on-click"].python_source
    assert '"function": "anchor.fixedHighlight"' in DEMOS["anchor-custom-highlight"].python_source
    assert "onChange" not in DEMOS["anchor-on-change"].python_source
    assert "replace=True" in DEMOS["anchor-replace"].python_source
    assert '"root": "demo-anchor-root"' in DEMOS["anchor-style-class"].python_source
    assert '"function": "anchor.semanticStyles"' in DEMOS["anchor-style-class"].python_source
    assert 'Input("anchor-click-demo", "clickedLink")' in DEMOS["anchor-on-click"].python_callback
    assert 'Input("anchor-click-demo", "n_clicks")' in DEMOS["anchor-on-click"].python_callback
    assert 'Input("anchor-change-demo", "activeLink")' in DEMOS["anchor-on-change"].python_callback
    assert 'Input("anchor-change-demo", "n_changes")' in DEMOS["anchor-on-change"].python_callback

    rendered_chinese = str(render_document("anchor", lambda path: path, "zh-cn"))
    rendered_english = str(render_document("anchor", lambda path: path, "en-us"))
    assert "`items` 中的每一项支持以下字段" in rendered_chinese
    assert "Each item in `items` supports the following fields" not in rendered_chinese
    assert "Each item in `items` supports the following fields" in rendered_english
    assert "`items` 中的每一项支持以下字段" not in rendered_english


def test_breadcrumb_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "breadcrumb-basic",
        "breadcrumb-icon",
        "breadcrumb-params",
        "breadcrumb-separator",
        "breadcrumb-dropdown",
        "breadcrumb-separator-item",
        "breadcrumb-style-class",
        "breadcrumb-click-state",
    ]
    _, markdown = load_document("breadcrumb")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)
    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert '<h3 id="item-type">ItemType</h3>' in chinese
    assert '<h4 id="route-item-type">RouteItemType</h4>' in chinese
    assert '<h4 id="separator-type">SeparatorType</h4>' in chinese
    assert "`items` 接收由 `RouteItemType` 与 `SeparatorType` 组成的数组" in chinese
    assert "`items` accepts an array containing `RouteItemType`" not in chinese
    assert "### Dash 适配" in chinese
    assert "`items` accepts an array containing `RouteItemType`" in english
    assert "`items` 接收由 `RouteItemType` 与 `SeparatorType` 组成的数组" not in english
    assert "### Dash adaptation" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["Breadcrumb"]["props"]
    by_name = {row["property"]: row for row in generated}
    assert set(by_name) == set(BREADCRUMB_API_DESCRIPTIONS)
    assert by_name["separator"]["effective_default"] == "'/'"
    assert by_name["n_clicks"]["effective_default"] == "0"
    assert by_name["items"]["version"] == "5.3.0"
    assert by_name["routes"]["version"] == "5.3.0 (deprecated)"
    assert by_name["dropdownIcon"]["version"] == "6.2.0"
    assert by_name["classNames"]["global_config"] == "ConfigProvider.breadcrumb.classNames"
    assert by_name["styles"]["global_config"] == "ConfigProvider.breadcrumb.styles"

    assert 'html.A("应用中心"' in DEMOS["breadcrumb-basic"].python_source
    assert 'dac.Icon(icon="HomeOutlined")' in DEMOS["breadcrumb-icon"].python_source
    assert '"title": ":id"' in DEMOS["breadcrumb-params"].python_source
    assert '"href": "/users/:id"' in DEMOS["breadcrumb-params"].python_source
    assert 'params={"id": 1}' in DEMOS["breadcrumb-params"].python_source
    assert "dac.Link" not in DEMOS["breadcrumb-params"].python_source
    assert 'separator=">"' in DEMOS["breadcrumb-separator"].python_source
    assert '"menu": {"items": menu_items}' in DEMOS["breadcrumb-dropdown"].python_source
    assert '"type": "separator"' in DEMOS["breadcrumb-separator-item"].python_source
    assert '"root": "rounded-[4px] p-2"' in DEMOS["breadcrumb-style-class"].python_source
    assert '"item": "text-[#1890ff]"' in DEMOS["breadcrumb-style-class"].python_source
    assert '"border": "1px solid #f0f0f0"' in DEMOS["breadcrumb-style-class"].python_source
    assert '"aria-label": "Breadcrumb with Object"' in DEMOS["breadcrumb-style-class"].python_source
    assert 'gap="medium"' in DEMOS["breadcrumb-style-class"].python_source
    assert '"function": "breadcrumb.semanticStyles"' in DEMOS["breadcrumb-style-class"].python_source
    assert "items.length > 2" in DEMOS["breadcrumb-style-class"].javascript_source
    assert 'Input("breadcrumb-click-demo", "activeKey")' in DEMOS["breadcrumb-click-state"].python_callback

    rendered_chinese = str(render_document("breadcrumb", lambda path: path, "zh-cn"))
    rendered_english = str(render_document("breadcrumb", lambda path: path, "en-us"))
    assert "RouteItemType" in rendered_chinese
    assert "RouteItemType" in rendered_english


def test_dropdown_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "dropdown-basic",
        "dropdown-extra",
        "dropdown-placement",
        "dropdown-arrow",
        "dropdown-item",
        "dropdown-arrow-center",
        "dropdown-trigger",
        "dropdown-event",
        "dropdown-button",
        "dropdown-custom",
        "dropdown-sub-menu",
        "dropdown-controlled",
        "dropdown-context-menu",
        "dropdown-loading",
        "dropdown-selectable",
        "dropdown-style-class",
    ]
    _, markdown = load_document("dropdown")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)
    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert '<h3 id="dropdown-menu">DropdownMenu</h3>' in chinese
    assert '<h3 id="dropdown-menu-item">DropdownMenuItem</h3>' in chinese
    assert '<h3 id="popup-render">PopupRender</h3>' in chinese
    assert "`menu` 使用与 `Menu` 相同的数据配置方式" in chinese
    assert "`menu` follows the same data-driven configuration" not in chinese
    assert "### Dash 适配" in chinese
    assert "`menu` follows the same data-driven configuration" in english
    assert "`menu` 使用与 `Menu` 相同的数据配置方式" not in english
    assert "### Dash adaptation" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["Dropdown"]["props"]
    by_name = {row["property"]: row for row in generated}
    assert set(by_name) == set(DROP_DOWN_API_DESCRIPTIONS)
    assert by_name["arrow"]["effective_default"] == "False"
    assert by_name["placement"]["effective_default"] == "'bottomLeft'"
    assert by_name["trigger"]["effective_default"] == "['hover']"
    assert by_name["n_clicks"]["effective_default"] == "0"
    assert "n_open_changes" not in by_name
    assert by_name["classNames"]["global_config"] == "ConfigProvider.dropdown.classNames"
    assert by_name["styles"]["global_config"] == "ConfigProvider.dropdown.styles"
    assert by_name["placement"]["version"] == "left/right placements: 6.5.0"
    assert by_name["popupRender"]["version"] == "5.25.0"

    assert '"danger": True' in DEMOS["dropdown-basic"].python_source
    assert '"extra": "⌘P"' in DEMOS["dropdown-extra"].python_source
    assert '"leftTop"' in DEMOS["dropdown-placement"].python_source
    assert 'arrow={"pointAtCenter": True}' in DEMOS["dropdown-arrow-center"].python_source
    assert "dac.CompactSpace(" in DEMOS["dropdown-button"].python_source
    assert '"children": [' in DEMOS["dropdown-custom"].python_source
    assert '"type": "group"' in DEMOS["dropdown-sub-menu"].python_source
    assert 'trigger=["contextMenu"]' in DEMOS["dropdown-context-menu"].python_source
    assert '"h-[200px] w-full bg-[#f5f5f5]' in DEMOS["dropdown-context-menu"].python_source
    assert "[&_[data-dac-ref-target]]:!w-full" in DEMOS["dropdown-context-menu"].python_source
    assert "dark:bg-black" in DEMOS["dropdown-context-menu"].python_source
    assert '"selectable": True' in DEMOS["dropdown-selectable"].python_source
    assert 'selectedKeys=["2", "3"]' in DEMOS["dropdown-selectable"].python_source
    assert 'align="flex-start"' in DEMOS["dropdown-selectable"].python_source
    assert "def _trigger(text):" in DEMOS["dropdown-selectable"].python_source
    assert '_trigger("多选菜单")' in DEMOS["dropdown-selectable"].python_source
    assert "def basic():" not in DEMOS["dropdown-selectable"].python_source
    assert 'Input("dropdown-selectable-demo", "selectedKeys")' in DEMOS["dropdown-selectable"].python_callback
    assert '"function": "dropdown.semanticStyles"' in DEMOS["dropdown-style-class"].python_source
    assert 'Input("dropdown-event-demo", "activeKey")' in DEMOS["dropdown-event"].python_callback


def test_menu_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "menu-horizontal",
        "menu-inline",
        "menu-inline-collapsed",
        "menu-tooltip",
        "menu-single-parent",
        "menu-vertical",
        "menu-theme",
        "menu-submenu-theme",
        "menu-switch-mode",
        "menu-style-class",
        "menu-custom-popup",
        "menu-dash-state",
    ]
    _, markdown = load_document("menu")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)
    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert '<h3 id="item-type">ItemType</h3>' in chinese
    assert '<h4 id="sub-menu-type">SubMenuType</h4>' in chinese
    assert "dash.development.base_component.Component" in chinese
    assert "ReactNode" not in chinese
    assert "Dash 中导出的组件为 `dac.Menu`" in chinese
    assert "The exported Dash components are `dac.Menu`" not in chinese
    assert "The exported Dash components are `dac.Menu`" in english
    assert "dash.development.base_component.Component" in english
    assert "ReactNode" not in english
    assert "Dash 中导出的组件为 `dac.Menu`" not in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    for component_name, descriptions in MENU_API_DESCRIPTIONS.items():
        by_name = {row["property"]: row for row in generated[component_name]["props"]}
        assert set(by_name) == set(descriptions)

    menu_props = {row["property"]: row for row in generated["Menu"]["props"]}
    assert menu_props["mode"]["effective_default"] == "'vertical'"
    assert menu_props["inlineIndent"]["effective_default"] == "24"
    assert menu_props["selectable"]["effective_default"] == "True"
    assert menu_props["triggerSubMenuAction"]["effective_default"] == "'hover'"
    assert menu_props["n_clicks"]["effective_default"] == "0"
    assert menu_props["items"]["version"] == "4.20.0"

    bundle = (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert "dacfuncs.menu.semanticStyles =" in bundle
    assert "dacfuncs.menu.popupRender =" in bundle
    assert '"data-menu-navigation-popup": true' in bundle
    assert 'gridTemplateColumns: "repeat(2, minmax(0, 1fr))"' in bundle
    assert '"label": menu_item("模板", "可直接使用的模板设计")' in DEMOS["menu-custom-popup"].python_source
    assert menu_props["tooltip"]["version"] == "6.3.0"
    assert menu_props["classNames"]["global_config"] == "ConfigProvider.menu.classNames"
    assert menu_props["styles"]["global_config"] == "ConfigProvider.menu.styles"

    assert 'mode="horizontal"' in DEMOS["menu-horizontal"].python_source
    assert '"type": "group"' in DEMOS["menu-inline"].python_source
    assert 'Output("menu-collapse-demo", "inlineCollapsed")' in DEMOS["menu-inline-collapsed"].python_callback
    assert '{"placement": "left"}' in DEMOS["menu-tooltip"].python_source
    assert 'Output("menu-single-parent-demo", "openKeys")' in DEMOS["menu-single-parent"].python_callback
    assert 'popupContainer="#menu-submenu-theme-container"' in DEMOS["menu-submenu-theme"].python_source
    assert '"function": "menu.semanticStyles"' in DEMOS["menu-style-class"].python_source
    assert '"function": "menu.popupRender"' in DEMOS["menu-custom-popup"].python_source
    assert 'Input("menu-state-demo", "selectedKeys")' in DEMOS["menu-dash-state"].python_callback


def test_pagination_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "pagination-basic",
        "pagination-align",
        "pagination-more",
        "pagination-changer",
        "pagination-jumper",
        "pagination-size",
        "pagination-simple",
        "pagination-controlled",
        "pagination-total",
        "pagination-all",
        "pagination-item-render",
        "pagination-style-class",
        "pagination-dash-state",
    ]
    _, markdown = load_document("pagination")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert "Dash 中导出的组件为 `dac.Pagination`" in chinese
    assert "The exported Dash component is `dac.Pagination`" not in chinese
    assert "The exported Dash component is `dac.Pagination`" in english
    assert "Dash 中导出的组件为 `dac.Pagination`" not in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    pagination_props = {row["property"]: row for row in generated["Pagination"]["props"]}
    assert set(pagination_props) == set(PAGINATION_API_DESCRIPTIONS)
    assert pagination_props["defaultCurrent"]["effective_default"] == "1"
    assert pagination_props["defaultPageSize"]["effective_default"] == "10"
    assert pagination_props["pageSizeOptions"]["react_type"] == "number[]"
    assert pagination_props["pageSizeOptions"]["effective_default"] == "[10, 20, 50, 100]"
    assert pagination_props["size"]["react_type"] == '"small" | "medium" | "large"'
    assert pagination_props["size"]["effective_default"] == "'medium'"
    assert pagination_props["disabled"]["effective_default"] == "-"
    assert pagination_props["responsive"]["effective_default"] == "-"
    assert pagination_props["showSizeChanger"]["effective_default"] == "-"
    assert pagination_props["simple"]["effective_default"] == "-"
    assert pagination_props["totalBoundaryShowSizeChanger"]["effective_default"] == "50"
    assert pagination_props["showSizeChanger"]["version"] == "SelectProps: 5.21.0"
    assert pagination_props["classNames"]["global_config"] == "6.0.0"
    assert pagination_props["styles"]["global_config"] == "6.0.0"
    assert pagination_props["totalBoundaryShowSizeChanger"]["global_config"] == "6.2.0"

    bundle = (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert "dacfuncs.pagination.totalItems =" in bundle
    assert "dacfuncs.pagination.itemRender =" in bundle
    assert "dacfuncs.pagination.semanticStyles =" in bundle
    assert '"function": "pagination.rangeItems"' in DEMOS["pagination-total"].python_source
    assert '"function": "pagination.itemRender"' in DEMOS["pagination-item-render"].python_source
    assert '"function": "pagination.semanticStyles"' in DEMOS["pagination-style-class"].python_source
    assert 'Input("pagination-state-demo", "pageSize")' in DEMOS["pagination-dash-state"].python_callback


def test_steps_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "steps-basic",
        "steps-error",
        "steps-vertical",
        "steps-clickable",
        "steps-panel",
        "steps-icon",
        "steps-title-placement",
        "steps-max-count",
        "steps-progress-dot",
        "steps-custom-progress-dot",
        "steps-navigation",
        "steps-inline",
        "steps-inline-variant",
        "steps-style-class",
        "steps-dash-state",
    ]
    _, markdown = load_document("steps")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert "Dash 中导出的组件为 `dac.Steps`" in chinese
    assert "The exported Dash component is `dac.Steps`" not in chinese
    assert "The exported Dash component is `dac.Steps`" in english
    assert "Dash 中导出的组件为 `dac.Steps`" not in english
    assert "Each item in `items` supports the following fields" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    steps_props = {row["property"]: row for row in generated["Steps"]["props"]}
    assert set(steps_props) == set(STEPS_API_DESCRIPTIONS)
    assert steps_props["current"]["effective_default"] == "0"
    assert steps_props["initial"]["effective_default"] == "0"
    assert steps_props["items"]["effective_default"] == "[]"
    assert steps_props["size"]["react_type"] == '"small" | "medium"'
    assert steps_props["size"]["effective_default"] == "'medium'"
    assert steps_props["orientation"]["effective_default"] == "'horizontal'"
    assert steps_props["titlePlacement"]["effective_default"] == "'horizontal'"
    assert steps_props["variant"]["effective_default"] == "'filled'"
    assert steps_props["responsive"]["effective_default"] == "True"
    assert steps_props["direction"]["deprecated"] is True
    assert steps_props["labelPlacement"]["deprecated"] is True
    assert steps_props["progressDot"]["deprecated"] is True
    assert steps_props["classNames"]["global_config"] == "ConfigProvider.steps.classNames"
    assert steps_props["styles"]["global_config"] == "ConfigProvider.steps.styles"

    bundle = (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert "dacfuncs.steps.customDot =" in bundle
    assert "dacfuncs.steps.semanticStyles =" in bundle
    custom_dot_source = DEMOS["steps-custom-progress-dot"].python_source
    assert 'type="dot"' in custom_dot_source
    assert 'iconRender={"function": "steps.customDot"}' in custom_dot_source
    assert "progressDot=" not in custom_dot_source
    assert '"function": "steps.semanticStyles"' in DEMOS["steps-style-class"].python_source
    assert 'id="steps-clickable-horizontal"' in DEMOS["steps-clickable"].python_source
    assert 'id="steps-clickable-vertical"' in DEMOS["steps-clickable"].python_source
    assert 'Output("steps-clickable-horizontal", "current")' in DEMOS["steps-clickable"].python_callback
    assert 'Output("steps-clickable-vertical", "current")' in DEMOS["steps-clickable"].python_callback
    assert 'id="steps-panel-filled"' in DEMOS["steps-panel"].python_source
    assert 'id="steps-panel-outlined"' in DEMOS["steps-panel"].python_source
    assert 'Output("steps-panel-filled", "current")' in DEMOS["steps-panel"].python_callback
    assert 'id="steps-navigation-small"' in DEMOS["steps-navigation"].python_source
    assert 'id="steps-navigation-default"' in DEMOS["steps-navigation"].python_source
    assert 'id="steps-navigation-disabled"' in DEMOS["steps-navigation"].python_source
    assert 'Output("steps-navigation-disabled", "current")' in DEMOS["steps-navigation"].python_callback
    assert "https://api.dicebear.com/10.x/lorelei/svg?seed=" in DEMOS["steps-inline"].python_source
    assert '"marginTop": 8' in DEMOS["steps-inline"].python_source
    assert "var(--ant-color-primary-text)" in DEMOS["steps-inline-variant"].python_source
    assert "var(--ant-color-text-disabled)" in DEMOS["steps-inline-variant"].python_source
    assert "border-[var(--ant-color-border)]" in DEMOS["steps-style-class"].python_source
    assert '"title": "步骤 1"' in DEMOS["steps-navigation"].python_source_for("zh-cn")
    assert '"title": "Step 1"' in DEMOS["steps-navigation"].python_source_for("en-us")
    assert "Ant Design 标题 1" in str(DEMOS["steps-inline"].layout_for("zh-cn"))
    assert "Ant Design Title 1" in str(DEMOS["steps-inline"].layout_for("en-us"))
    assert 'Input("steps-state-demo", "n_changes")' in DEMOS["steps-dash-state"].python_callback


def test_skeleton_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "skeleton-basic",
        "skeleton-complex",
        "skeleton-active",
        "skeleton-element",
        "skeleton-children",
        "skeleton-list",
        "skeleton-style-class",
    ]
    _, markdown = load_document("skeleton")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)
    assert "Dash 中导出的组件为 `dac.Skeleton`" in localize_markdown(markdown, "zh-cn")
    assert "The exported Dash components are `dac.Skeleton`" in localize_markdown(markdown, "en-us")

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    for component_name, descriptions in SKELETON_API_DESCRIPTIONS.items():
        props = {row["property"]: row for row in generated[component_name]["props"]}
        assert set(descriptions) <= set(props)

    skeleton_props = {row["property"]: row for row in generated["Skeleton"]["props"]}
    avatar_props = {row["property"]: row for row in generated["SkeletonAvatar"]["props"]}
    button_props = {row["property"]: row for row in generated["SkeletonButton"]["props"]}
    input_props = {row["property"]: row for row in generated["SkeletonInput"]["props"]}
    image_props = {row["property"]: row for row in generated["SkeletonImage"]["props"]}
    assert skeleton_props["avatar"]["react_type"].startswith("boolean | {")
    assert skeleton_props["paragraph"]["react_type"].startswith("boolean | {")
    assert avatar_props["size"]["react_type"] == 'number | "large" | "medium" | "small"'
    assert "middle" not in avatar_props["size"]["react_type"]
    assert button_props["block"]["effective_default"] == "False"
    assert input_props["block"]["effective_default"] == "False"
    assert "shape" not in input_props
    assert "size" not in image_props
    assert "children" not in image_props
    assert "dacfuncs.skeleton.semanticStyles =" in (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert '"function": "skeleton.semanticStyles"' in DEMOS["skeleton-style-class"].python_source


def test_all_document_examples_use_masonry_auto_placement():
    for page in PAGES:
        expected_demo_count = sum(1 for demo in DEMOS.values() if demo.page == page.key)
        if not expected_demo_count:
            continue

        rendered = render_document(page.key, lambda path: path)
        demo_groups = [
            child for child in rendered.children if getattr(child, "className", None) == "columns-1 gap-5 xl:columns-2"
        ]

        assert sum(len(group.children) for group in demo_groups) == expected_demo_count, page.key


def test_tabs_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "tabs-basic",
        "tabs-disabled",
        "tabs-centered",
        "tabs-icon",
        "tabs-indicator",
        "tabs-slide",
        "tabs-extra",
        "tabs-size",
        "tabs-placement",
        "tabs-card",
        "tabs-editable",
        "tabs-custom-add",
        "tabs-custom-tab-bar",
        "tabs-draggable",
        "tabs-style-class",
        "tabs-dash-state",
    ]
    _, markdown = load_document("tabs")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    chinese = localize_markdown(markdown, "zh-cn")
    english = localize_markdown(markdown, "en-us")
    assert "Dash 中导出的组件为 `dac.Tabs` 和 `dac.TabPane`" in chinese
    assert "The exported Dash components are `dac.Tabs` and `dac.TabPane`" not in chinese
    assert "The exported Dash components are `dac.Tabs` and `dac.TabPane`" in english
    assert "Dash 中导出的组件为 `dac.Tabs` 和 `dac.TabPane`" not in english
    assert "Each item in `items` supports the following fields" in english

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    tabs_props = {row["property"]: row for row in generated["Tabs"]["props"]}
    pane_props = {row["property"]: row for row in generated["TabPane"]["props"]}
    assert set(tabs_props) == set(TABS_API_DESCRIPTIONS)
    assert set(pane_props) == set(TAB_PANE_API_DESCRIPTIONS)
    assert tabs_props["items"]["effective_default"] == "[]"
    assert tabs_props["type"]["effective_default"] == "'line'"
    assert tabs_props["size"]["react_type"] == '"small" | "medium" | "large"'
    assert tabs_props["size"]["effective_default"] == "'medium'"
    assert tabs_props["centered"]["effective_default"] == "False"
    assert tabs_props["tabPlacement"]["effective_default"] == "'top'"
    assert tabs_props["animated"]["effective_default"] == "{'inkBar': True, 'tabPane': False}"
    assert tabs_props["destroyOnHidden"]["effective_default"] == "False"
    assert tabs_props["tabPosition"]["deprecated"] is True
    assert tabs_props["destroyInactiveTabPane"]["deprecated"] is True
    assert tabs_props["popupClassName"]["deprecated"] is True
    assert tabs_props["classNames"]["global_config"] == "ConfigProvider.tabs.classNames"
    assert tabs_props["styles"]["global_config"] == "ConfigProvider.tabs.styles"
    assert tabs_props["addIcon"]["global_config"] == "ConfigProvider.tabs.addIcon"
    assert tabs_props["removeIcon"]["global_config"] == "ConfigProvider.tabs.removeIcon"

    bundle = (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert "dacfuncs.tabs.indicatorSize =" in bundle
    assert "dacfuncs.tabs.stickyTabBar =" in bundle
    assert "dacfuncs.tabs.draggableTabBar =" in bundle
    assert "dacfuncs.tabs.semanticStyles =" in bundle
    assert '"function": "tabs.indicatorSize"' in DEMOS["tabs-indicator"].python_source
    assert '"function": "tabs.stickyTabBar"' in DEMOS["tabs-custom-tab-bar"].python_source
    assert '"offsetTop": 64' in DEMOS["tabs-custom-tab-bar"].python_source
    assert '"offsetBottom": 20' in DEMOS["tabs-custom-tab-bar"].python_source
    assert '"function": "tabs.semanticStyles"' in DEMOS["tabs-style-class"].python_source
    assert "dac.DragDropProvider(" in DEMOS["tabs-draggable"].python_source
    assert '"function": "tabs.draggableTabBar"' in DEMOS["tabs-draggable"].python_source
    assert "window.dash_antd_components.Sortable" in DEMOS["tabs-draggable"].javascript_source
    assert "asChild: true" in DEMOS["tabs-draggable"].javascript_source
    assert "React.Fragment" in DEMOS["tabs-draggable"].javascript_source
    assert not re.search(
        r"React\.createElement\(\s*Sortable,\s*\{\s*key:",
        DEMOS["tabs-draggable"].javascript_source,
    )
    assert 'Input("tabs-draggable-provider", "dragEvent")' in DEMOS["tabs-draggable"].python_callback
    assert 'source.get("initialIndex")' in DEMOS["tabs-draggable"].python_callback
    assert 'Output("tabs-draggable-demo", "renderTabBar")' in DEMOS["tabs-draggable"].python_callback
    assert 'Input("tabs-state-demo", "activeKey")' in DEMOS["tabs-dash-state"].python_callback
    assert 'defaultActiveKey="1"' in DEMOS["tabs-dash-state"].python_source
    assert "点击当前页签也会变化" in DEMOS["tabs-dash-state"].python_callback

    chinese_basic = str(DEMOS["tabs-basic"].layout_for("zh-cn"))
    english_basic = str(DEMOS["tabs-basic"].layout_for("en-us"))
    chinese_extra = str(DEMOS["tabs-extra"].layout_for("zh-cn"))
    english_extra = str(DEMOS["tabs-extra"].layout_for("en-us"))
    chinese_placement = str(DEMOS["tabs-placement"].layout_for("zh-cn"))
    english_placement = str(DEMOS["tabs-placement"].layout_for("en-us"))
    assert "标签页 1" in chinese_basic and "标签页 1 的内容" in chinese_basic
    assert "Tab 1" in english_basic and "Content of Tab Pane 1" in english_basic
    assert "附加操作" in chinese_extra and "左侧" in chinese_extra and "右侧" in chinese_extra
    assert "Extra Action" in english_extra and "Left" in english_extra and "Right" in english_extra
    assert "页签位置：" in chinese_placement and "起始侧" in chinese_placement
    assert "Tab placement:" in english_placement and "Start" in english_placement
    assert '"label": "新标签页"' in DEMOS["tabs-editable"].python_source_for("zh-cn")
    assert '"label": "New Tab"' in DEMOS["tabs-editable"].python_source_for("en-us")

    tabs_source = (DOCS_ROOT.parent / "src" / "components" / "fragments" / "Tabs.tsx").read_text(encoding="utf-8")
    for dash_only_prop in ("clickedKey", "editAction", "editedKey", "scrollDirection"):
        assert f'"{dash_only_prop}"' in tabs_source
    assert "DASH_ONLY_PROPS.forEach((prop) => delete cleaned[prop])" in tabs_source


def test_target_component_markdown_has_bilingual_dash_adaptation_sections():
    pages = (
        "button",
        "float-button",
        "icon",
        "typography",
        "divider",
        "flex",
        "grid",
        "layout",
        "masonry",
        "space",
        "splitter",
    )
    undocumented_types = {
        "LoadingConfig",
        "FunctionProps",
        "FloatButtonBadge",
        "TwoToneColor",
        "EditableConfig",
        "CopyableConfig",
        "EllipsisConfig",
        "AutoSizeConfig",
        "ActionsConfig",
        "SemanticConfig",
        "BreakpointMap",
        "ColSize",
        "Gutter",
        "SiderResponsiveState",
        "SiderSemanticConfig",
        "SpaceSize",
        "SpaceSemanticConfig",
        "SplitterCollapsible",
        "CollapsibleIcon",
        "PanelCollapsible",
        "SplitterEventState",
        "SplitterSemanticConfig",
    }

    for page in pages:
        _, markdown = load_document(page)
        message_ids = I18N_DIRECTIVE.findall(markdown)
        assert message_ids
        assert all(message_id.startswith(f"document.{page}.") for message_id in message_ids)

        chinese = localize_markdown(markdown, "zh-cn")
        english = localize_markdown(markdown, "en-us")
        assert "## Dash 适配" in chinese
        assert "## Dash adaptation" not in chinese
        assert "## Dash adaptation" in english
        assert "## Dash 适配" not in english
        headings = {line.removeprefix("#").strip() for line in markdown.splitlines() if line.startswith("### ")}
        assert headings.isdisjoint(undocumented_types)

    english_button = str(render_document("button", lambda path: path, "en-us"))
    chinese_button = str(render_document("button", lambda path: path, "zh-cn"))
    assert "Dash adaptation" in english_button
    assert "Dash 适配" not in english_button
    assert "Dash 适配" in chinese_button
    assert "Dash adaptation" not in chinese_button


def test_target_component_markdown_has_localized_when_to_use_sections():
    pages = (
        "button",
        "float-button",
        "icon",
        "typography",
        "divider",
        "flex",
        "grid",
        "layout",
        "masonry",
        "space",
        "splitter",
        "anchor",
        "breadcrumb",
        "dropdown",
        "menu",
    )

    for page in pages:
        _, markdown = load_document(page)
        chinese = localize_markdown(markdown, "zh-cn")
        english = localize_markdown(markdown, "en-us")

        assert "## 何时使用" in chinese
        assert "## When to use" not in chinese
        assert "## When to use" in english
        assert "## 何时使用" not in english


def test_config_provider_docs_match_react_api_and_dash_serializable_adaptations():
    expected_demo_ids = [
        "config-provider-locale",
        "config-provider-custom-locale",
        "config-provider-direction",
        "config-provider-size",
        "config-provider-theme",
        "config-provider-wave",
        "config-provider-theme-token",
    ]
    _, markdown = load_document("config-provider")
    documented = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]
    assert documented == expected_demo_ids
    assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)
    chinese = localize_markdown(markdown, "zh-cn")
    assert "theme.algorithm" in chinese
    assert "`theme` 不提供 `mode` 参数" in chinese
    assert "Day.js locale" in chinese
    assert len(LOCALE_OPTIONS) == 70
    assert len({option["value"] for option in LOCALE_OPTIONS}) == 70
    labels_by_locale = {option["value"]: option["label"] for option in LOCALE_OPTIONS}
    assert labels_by_locale["zh_CN"] == "简体中文 · zh_CN"
    assert labels_by_locale["zh_HK"] == "繁体中文（中国香港） · zh_HK"
    assert labels_by_locale["zh_TW"] == "繁体中文（中国台湾） · zh_TW"
    locale_demo = DEMOS["config-provider-locale"]
    english_select = locale_demo.layout_for("en-us").children[0]
    english_labels = {option["value"]: option["label"] for option in english_select.options}
    assert english_labels["zh_CN"] == "Chinese (Simplified) · zh_CN"
    assert english_labels["en_US"] == "English (United States) · en_US"
    assert {"en_US", "fr_FR", "ja_JP", "zh_CN", "zh_HK", "zh_TW"} <= {option["value"] for option in LOCALE_OPTIONS}

    rows = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["ConfigProvider"]["props"]
    by_name = {row["property"]: row for row in rows}
    assert set(CONFIG_PROVIDER_API_DESCRIPTIONS) == set(by_name)
    assert {"style", "className", "classNames", "styles", "rootClassName", "autoFocus"}.isdisjoint(by_name)
    assert by_name["prefixCls"]["effective_default"] == "'ant'"
    assert by_name["locale"]["effective_default"] == "'zh-cn'"
    assert by_name["locale"]["react_type"] == "string | object"
    assert by_name["locale"]["python_type"] == "Union[Dict[str, Any], None, str]"
    assert by_name["persisted_props"]["effective_default"] == "['theme']"
    assert by_name["list"]["python_type"] == "Optional[Dict[str, Any]]"
    assert by_name["theme"]["python_type"] == "Optional[Theme]"
    assert "mode" not in by_name["theme"]["react_type"]


def test_masonry_space_and_splitter_docs_match_generated_apis():
    expected_demos = {
        "masonry": [
            "masonry-basic",
            "masonry-responsive",
            "masonry-image",
            "masonry-dynamic",
            "masonry-style-class",
        ],
        "space": [
            "space-base",
            "space-vertical",
            "space-size",
            "space-align",
            "space-wrap",
            "space-separator",
            "space-compact",
            "space-compact-buttons",
            "space-compact-vertical",
            "space-style-class",
        ],
        "splitter": [
            "splitter-basic",
            "splitter-control",
            "splitter-vertical",
            "splitter-collapsible",
            "splitter-collapsible-icon",
            "splitter-multiple",
            "splitter-group",
            "splitter-lazy",
            "splitter-customize",
            "splitter-style-class",
            "splitter-reset",
            "splitter-events",
        ],
    }
    for page, demo_ids in expected_demos.items():
        _, markdown = load_document(page)
        documented = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]
        assert documented == demo_ids
        assert all(demo_id in DEMOS and demo_id in DEMO_TEXT_EN for demo_id in demo_ids)

    descriptions = {
        **MASONRY_API_DESCRIPTIONS,
        **SPACE_API_DESCRIPTIONS,
        **SPLITTER_API_DESCRIPTIONS,
    }
    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    assert "SplitterPanel" in generated
    assert "Panel" not in generated
    assert hasattr(dac, "SplitterPanel")
    assert not hasattr(dac, "Panel")
    for component_name, component_descriptions in descriptions.items():
        generated_by_name = {row["property"]: row for row in generated[component_name]["props"]}
        assert set(component_descriptions) == set(generated_by_name)

    masonry = {row["property"]: row for row in generated["Masonry"]["props"]}
    space = {row["property"]: row for row in generated["Space"]["props"]}
    space_compact = {row["property"]: row for row in generated["CompactSpace"]["props"]}
    splitter = {row["property"]: row for row in generated["Splitter"]["props"]}
    panel = {row["property"]: row for row in generated["SplitterPanel"]["props"]}
    assert masonry["columns"]["effective_default"] == "3"
    assert masonry["fresh"]["effective_default"] == "False"
    assert "layout" not in masonry
    assert "n_layout_changes" not in masonry
    assert space["size"]["react_type"] == 'number | "small" | "medium" | "large" | (number | "small" | "medium" | "large")[]'
    assert "'middle'" not in space["size"]["python_type"]
    assert space_compact["size"]["react_type"] == '"small" | "medium" | "large"'
    assert "'middle'" not in space_compact["size"]["python_type"]
    assert space_compact["size"]["effective_default"] == "'medium'"
    assert splitter["orientation"]["effective_default"] == "'horizontal'"
    assert splitter["lazy"]["effective_default"] == "False"
    assert panel["resizable"]["effective_default"] == "True"
    masonry_source = DEMOS["masonry-basic"].python_source
    assert masonry_source.count("HEIGHTS =") == 1
    assert "HEIGHTS = [150, 50, 90, 70" in masonry_source
    assert 'itemRender={"function": "masonry.renderCard"}' in DEMOS["masonry-basic"].python_source
    assert '"I\'m Special"' in DEMOS["masonry-basic"].python_source
    assert 'columns={"xs": 1, "sm": 2, "md": 3, "lg": 4}' in DEMOS["masonry-responsive"].python_source
    assert DEMOS["masonry-image"].python_source.count("images.unsplash.com") == 16
    assert "masonry.removeItem" not in DEMOS["masonry-dynamic"].javascript
    assert "@app.callback" in DEMOS["masonry-dynamic"].python_callback
    assert "app.clientside_callback" not in DEMOS["masonry-dynamic"].python_callback
    assert "patched_items = Patch()" not in DEMOS["masonry-dynamic"].python_callback
    assert 'return [item for item in items if _item_props(item)["key"] != remove_key]' in DEMOS["masonry-dynamic"].python_callback
    assert 'Input({"type": "masonry-remove-item", "index": ALL}, "n_clicks")' in DEMOS["masonry-dynamic"].python_callback
    assert 'Input("masonry-dynamic", "items")' in DEMOS["masonry-dynamic"].python_source
    assert '"items": [_item_state(item) for item in (items or [])]' in DEMOS["masonry-dynamic"].python_callback
    assert "masonry.semanticStyles" in DEMOS["masonry-style-class"].javascript_source
    assert 'Output("splitter-motion-horizontal", "collapsible")' in DEMOS["splitter-collapsible"].python_source
    assert 'Output("splitter-reset", "sizes")' in DEMOS["splitter-reset"].python_source
    assert 'Input("splitter-reset", "n_dragger_double_clicks")' in DEMOS["splitter-reset"].python_source
    assert "app.clientside_callback" in DEMOS["splitter-reset"].python_source
    assert 'Output("splitter-control", "sizes")' in DEMOS["splitter-control"].python_source
    assert 'Output("splitter-control", "children")' in DEMOS["splitter-control"].python_source
    assert '"showCollapsibleIcon": mode' in DEMOS["splitter-collapsible-icon"].python_source
    assert '{"label": "是", "value": True}' in DEMOS["splitter-collapsible-icon"].python_source
    assert 'Output("splitter-icon-display", "children")' in DEMOS["splitter-collapsible-icon"].python_source
    assert 'classNames={"root": "shadow-lg"}' in DEMOS["splitter-style-class"].python_source
    assert 'info.props.orientation === "horizontal"' in DEMOS["splitter-style-class"].javascript_source
    assert 'Input("splitter-events", "n_dragger_double_clicks")' in DEMOS["splitter-events"].python_source
    assert 'sizes=["50%", "50%"]' in DEMOS["splitter-events"].python_source
    assert "collapsed=[False, False]" in DEMOS["splitter-events"].python_source
    assert 'gap="medium"' in DEMOS["splitter-collapsible"].python_source
    assert 'gap="middle"' not in DEMOS["splitter-collapsible"].python_source
    splitter_source = DEMOS["splitter-basic"].python_source
    assert splitter_source.count("SPLITTER_STYLE =") == 1
    assert 'SPLITTER_STYLE = {"height": 200, "boxShadow": "0 0 10px rgba(0,0,0,.1)"}' in splitter_source


def test_layout_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "layout-basic",
        "layout-top",
        "layout-top-side",
        "layout-top-side-full",
        "layout-side",
        "layout-custom-trigger",
        "layout-collapsible-overlay",
        "layout-responsive",
        "layout-fixed-header",
        "layout-fixed-sider",
    ]
    _, markdown = load_document("layout")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS for demo_id in expected_demo_ids)
    assert all(demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    generated_components = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    for component_name in ("Layout", "Header", "Content", "Footer", "Sider"):
        generated_by_name = {row["property"]: row for row in generated_components[component_name]["props"]}
        assert set(LAYOUT_API_DESCRIPTIONS[component_name]) == set(generated_by_name)

    for component_name in ("Header", "Content", "Footer"):
        properties = {row["property"] for row in generated_components[component_name]["props"]}
        assert "hasSider" not in properties
        assert "suffixCls" not in properties

    sider = {row["property"]: row for row in generated_components["Sider"]["props"]}
    assert sider["breakpoint"]["version"] == "xxxl: 6.3.0"
    assert sider["collapsedWidth"]["effective_default"] == "80"
    assert sider["collapsible"]["effective_default"] == "False"
    assert sider["theme"]["effective_default"] == "'dark'"
    assert sider["width"]["effective_default"] == "200"
    assert sider["persisted_props"]["effective_default"] == "['collapsed']"

    assert 'Output("layout-custom-sider", "collapsed")' in DEMOS["layout-custom-trigger"].python_source
    assert 'Input("layout-custom-trigger-button", "n_clicks")' in DEMOS["layout-custom-trigger"].python_source
    assert "breakpointBroken" in DEMOS["layout-responsive"].python_source
    top_side_source = DEMOS["layout-top-side"].python_source
    assert 'defaultSelectedKeys=["2"]' in top_side_source
    assert 'defaultOpenKeys=["sub1"]' in top_side_source
    assert '"LaptopOutlined"' in top_side_source
    assert "width=200" in top_side_source
    side_source = DEMOS["layout-side"].python_source
    assert 'id="layout-side-sider"' in side_source
    assert "collapsible=True" in side_source
    assert "collapsed=False" in side_source
    assert "defaultCollapsed=False" not in side_source


def test_every_export_belongs_to_one_primary_document():
    assigned = [component for page in PAGES for component in page.components]

    assert len(assigned) == len(set(assigned))
    assert set(assigned) == set(dac.__all__)
    assert set(COMPONENT_TO_PAGE) == set(dac.__all__)


def test_every_export_appears_once_in_component_name_mappings():
    mapped_dash_names = [dash_name for _, _, dash_name in COMPONENT_NAME_MAPPINGS]

    assert len(mapped_dash_names) == len(set(mapped_dash_names))
    assert set(mapped_dash_names) == set(COMPONENT_TO_PAGE)
    assert set(REACT_COMPONENT_NAME_OVERRIDES) <= set(mapped_dash_names)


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


def test_generated_python_types_hide_runtime_annotation_details():
    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    python_types = [row["python_type"] for component in generated.values() for row in component["props"]]

    assert all("ForwardRef(" not in python_type for python_type in python_types)
    assert all("dash_antd_components." not in python_type for python_type in python_types)
    assert all("dash.types._NumberSchema" not in python_type for python_type in python_types)
    generated = json.loads(API_PATH.read_text(encoding="utf-8"))

    assert set(generated["components"]) == set(dac.__all__)
    assert API_PATH.stat().st_size < 3_000_000
    assert len(generated["metadata_sha256"]) == 64
    omitted_props = {"tabIndex", "role", "dir", "lang", "hidden"}
    assert all(
        omitted_props.isdisjoint(row["property"] for row in component["props"]) for component in generated["components"].values()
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
    assert english_by_name["color"]["description"] == ("Set the button color; defaults to primary when variant='solid'.")
    assert chinese_by_name["color"]["description"] == "设置按钮颜色；variant='solid' 时默认为 primary"
    assert chinese_by_name["loadingIcon"]["description"] == ("设置 ConfigProvider 下所有 Button 的加载图标，仅支持全局配置")
    for property_name, generated_row in generated_by_name.items():
        assert english_by_name[property_name]["type"] == generated_row["python_type"]
        assert english_by_name[property_name]["default"] == generated_row["effective_default"]
        assert english_by_name[property_name]["global_config"] == generated_row["global_config"]


def test_all_chinese_component_api_descriptions_omit_trailing_full_stop():
    descriptions = [
        (component_name, property_name, localized[0])
        for component_name, props in COMPONENT_API_DESCRIPTIONS.items()
        for property_name, localized in props.items()
    ]

    assert descriptions
    assert not [
        (component_name, property_name, description)
        for component_name, property_name, description in descriptions
        if description.rstrip().endswith("。")
    ]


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

    float_button_defaults = {row["property"]: row["effective_default"] for row in generated_components["FloatButton"]["props"]}
    group_defaults = {row["property"]: row["effective_default"] for row in generated_components["FloatButtonGroup"]["props"]}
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
    assert "editableText" in title_props
    assert "ellipsisExpanded" in title_props
    assert "editableText" in text_props
    assert "ellipsisExpanded" not in text_props
    assert "editableText" in link_props
    assert "ellipsisExpanded" not in link_props
    assert text_props["ellipsis"]["effective_default"] == "False"
    assert link_props["refresh"]["effective_default"] == "False"
    assert "typography.updateText" not in DEMOS["typography-editable"].javascript_source
    assert 'Input("typography-editable-basic", "editableText")' in DEMOS["typography-editable"].python_source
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
    assert "typography.syncExpanded" not in DEMOS["typography-ellipsis-controlled"].javascript_source
    controlled_source = DEMOS["typography-ellipsis-controlled"].python_source
    assert 'Input("typography-controlled-paragraph", "ellipsisExpanded")' in controlled_source
    assert "max=20" in controlled_source
    assert "copyable=True" in controlled_source
    assert 'expandable": "collapsible"' in controlled_source
    assert " * 20" in controlled_source


def test_divider_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "divider-horizontal",
        "divider-with-text",
        "divider-size",
        "divider-plain",
        "divider-vertical",
        "divider-customize-style",
        "divider-component-token",
        "divider-variant",
        "divider-semantic-style",
    ]
    _, markdown = load_document("divider")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS for demo_id in expected_demo_ids)
    assert all(demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["Divider"]["props"]
    by_name = {row["property"]: row for row in generated}
    assert set(by_name) == set(DIVIDER_API_DESCRIPTIONS)
    assert by_name["orientation"]["effective_default"] == "'horizontal'"
    assert by_name["titlePlacement"]["effective_default"] == "'center'"
    assert by_name["plain"]["effective_default"] == "False"
    assert by_name["type"]["deprecated"] is True
    assert by_name["orientationMargin"]["deprecated"] is True
    assert "'left'" not in by_name["titlePlacement"]["python_type"]
    assert "'middle'" not in by_name["size"]["python_type"]
    assert by_name["classNames"]["global_config"] == "ConfigProvider.divider.classNames"
    assert by_name["styles"]["global_config"] == "ConfigProvider.divider.styles"

    semantic_demo = DEMOS["divider-semantic-style"]
    assert 'classNames={"function": "divider.classNames"}' in semantic_demo.python_source
    assert 'styles={"function": "divider.styles"}' in semantic_demo.python_source
    assert "dacfuncs.divider.classNames" in semantic_demo.javascript_source
    assert "dacfuncs.divider.styles" in semantic_demo.javascript_source


def test_flex_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "flex-basic",
        "flex-align",
        "flex-gap",
        "flex-wrap",
        "flex-combination",
    ]
    _, markdown = load_document("flex")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS for demo_id in expected_demo_ids)
    assert all(demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)
    chinese = localize_markdown(markdown, "zh-cn")
    assert chinese.index("<!-- api:Flex -->") < chinese.index("## Dash 适配")
    assert "Design Token" not in chinese

    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["Flex"]["props"]
    by_name = {row["property"]: row for row in generated}
    assert set(by_name) == set(FLEX_API_DESCRIPTIONS)
    assert by_name["vertical"]["effective_default"] == "False"
    assert by_name["orientation"]["effective_default"] == "'horizontal'"
    assert by_name["wrap"]["effective_default"] == "'nowrap'"
    assert by_name["justify"]["effective_default"] == "'normal'"
    assert by_name["align"]["effective_default"] == "'normal'"
    assert by_name["flex"]["effective_default"] == "'normal'"
    assert by_name["component"]["effective_default"] == "'div'"
    assert by_name["vertical"]["global_config"] == "ConfigProvider.flex.vertical"
    assert "str" in by_name["gap"]["python_type"]
    assert "flex-basic-preview" in DEMOS["flex-basic"].python_source
    assert "flex-align-preview" in DEMOS["flex-align"].python_source
    assert "flex-gap-preview" in DEMOS["flex-gap"].python_source


def test_grid_examples_and_api_match_the_official_component_sections():
    expected_demo_ids = [
        "grid-basic",
        "grid-gutter",
        "grid-offset",
        "grid-sort",
        "grid-flex",
        "grid-flex-align",
        "grid-flex-order",
        "grid-flex-stretch",
        "grid-responsive",
        "grid-responsive-flex",
        "grid-responsive-more",
        "grid-playground",
        "grid-use-breakpoint",
    ]
    _, markdown = load_document("grid")
    documented_demo_ids = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented_demo_ids == expected_demo_ids
    assert all(demo_id in DEMOS for demo_id in expected_demo_ids)
    assert all(demo_id in DEMO_TEXT_EN for demo_id in expected_demo_ids)

    generated_components = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    for component_name in ("Row", "Col", "GridBreakpoint"):
        by_name = {row["property"]: row for row in generated_components[component_name]["props"]}
        assert set(by_name) == set(GRID_API_DESCRIPTIONS[component_name])

    row_props = {row["property"]: row for row in generated_components["Row"]["props"]}
    col_props = {row["property"]: row for row in generated_components["Col"]["props"]}
    breakpoint_props = {row["property"]: row for row in generated_components["GridBreakpoint"]["props"]}
    assert row_props["gutter"]["effective_default"] == "0"
    assert row_props["align"]["effective_default"] == "'top'"
    assert row_props["justify"]["effective_default"] == "'start'"
    assert row_props["wrap"]["effective_default"] == "True"
    assert "str" in row_props["gutter"]["python_type"]
    assert "Align" in row_props["align"]["python_type"]
    assert col_props["span"]["effective_default"] == "-"
    assert col_props["offset"]["effective_default"] == "0"
    assert "Xxxl" in col_props["xxxl"]["python_type"]
    assert col_props["xxxl"]["version"] == "6.3.0"
    assert breakpoint_props["refreshOnChange"]["effective_default"] == "True"
    gutter_source = DEMOS["grid-gutter"].python_source
    assert gutter_source.count("dac.Divider(") == 4
    assert 'gutter={"xs": 8, "sm": 16, "md": 24, "lg": 32}' in gutter_source
    assert "gutter=[16, 24]" in gutter_source
    assert 'gutter="2rem"' in gutter_source
    assert "for _ in range(8)" in gutter_source
    assert 'className="gutter-row"' in gutter_source
    assert '"textAlign": "center"' in gutter_source
    for translated_title in ("水平间隔", "响应式间隔", "垂直间隔", "字符串间隔"):
        assert translated_title in gutter_source
    flex_source = DEMOS["grid-flex"].python_source
    assert flex_source.count("dac.Divider(") == 6
    for justify in ("start", "center", "end", "space-between", "space-around", "space-evenly"):
        assert f'justify="{justify}"' in flex_source
    assert '"backgroundColor": "rgba(128, 128, 128, 0.08)"' in flex_source
    align_source = DEMOS["grid-flex-align"].python_source
    assert align_source.count("dac.Divider(") == 3
    for align, justify in (
        ("top", "center"),
        ("middle", "space-around"),
        ("bottom", "space-between"),
    ):
        assert f'demo_row("{align}", "{justify}")' in align_source
    for translated_title in ("顶部对齐", "垂直居中", "底部对齐"):
        assert translated_title in align_source
    assert 'html.P("col-4"' in align_source
    stretch_source = DEMOS["grid-flex-stretch"].python_source
    assert stretch_source.count("dac.Divider(") == 3
    assert 'dac.Col("填充剩余空间", flex="auto"' in stretch_source
    assert 'html.Div("none", style={"padding": "0 16px"})' in stretch_source
    assert 'dac.Col("自动填充且不换行", flex="auto"' in stretch_source
    assert "wrap=False" in stretch_source
    responsive_source = DEMOS["grid-responsive"].python_source
    assert 'dac.Col("Col", xs=2, sm=4, md=6, lg=8, xl=10' in responsive_source
    assert 'dac.Col("Col", xs=20, sm=16, md=12, lg=8, xl=4' in responsive_source
    responsive_flex_source = DEMOS["grid-responsive-flex"].python_source
    assert "key=" not in responsive_flex_source
    for breakpoint, value in (("xs", "100%"), ("sm", "50%"), ("md", "40%"), ("lg", "20%"), ("xl", "10%")):
        assert f'{breakpoint}={{"flex": "{value}"}}' in responsive_flex_source
    responsive_more_source = DEMOS["grid-responsive-more"].python_source
    assert 'xs={"span": 5, "offset": 1}' in responsive_more_source
    assert 'xs={"span": 11, "offset": 1}' in responsive_more_source
    assert responsive_more_source.count('lg={"span": 6, "offset": 2}') == 3
    playground_source = DEMOS["grid-playground"].python_source
    assert "grid-playground-row" in playground_source
    assert "grid-playground-another-row" in playground_source
    assert "grid-playground-code" in playground_source
    assert "grid-playground-another-code" in playground_source
    assert 'html.Span("另一行：")' in playground_source
    assert 'Input("usage-preferences", "data")' in playground_source
    english_layout = str(DEMOS["grid-playground"].layout_for("en-us").to_plotly_json())
    for translated_text in (
        "Horizontal Gutter (px): ",
        "Vertical Gutter (px): ",
        "Column Count:",
        "Another Row:",
    ):
        assert translated_text in english_layout
    english_gutter = str(DEMOS["grid-gutter"].layout_for("en-us").to_plotly_json())
    for translated_title in ("Horizontal", "Responsive", "Vertical", "Gutter (string)"):
        assert translated_title in english_gutter
    english_align = str(DEMOS["grid-flex-align"].layout_for("en-us").to_plotly_json())
    for translated_title in ("Align Top", "Align Middle", "Align Bottom"):
        assert translated_title in english_align
    assert 'Input("grid-breakpoint-state", "activeBreakpoints")' in DEMOS["grid-use-breakpoint"].python_source


def test_space_compact_demo_localizes_visible_control_content():
    demo = DEMOS["space-compact"]
    chinese_layout = str(demo.layout_for("zh-cn").to_plotly_json())
    english_layout = str(demo.layout_for("en-us").to_plotly_json())
    english_source = demo.python_source_for("en-us")

    for value in (
        "杭州市西湖区",
        "输入内容",
        "最小值",
        "请选择地址",
        "请输入内容",
        "组合按钮",
    ):
        assert value in chinese_layout
        assert value not in english_layout

    for value in (
        "Xihu District, Hangzhou",
        "input content",
        "Minimum",
        "Select Address",
        "input here",
        "Button",
    ):
        assert value in english_layout
        assert value in english_source

    assert '{"label": "Zhejiang", "value": "Zhejiang"}' in english_source
    assert '{"label": "Option1", "value": "Option1"}' in english_source


def test_all_documents_render_to_dash_components():
    def relative(path):
        return path

    for page in PAGES:
        rendered = render_document(page.key, relative)
        descriptor = rendered.to_plotly_json()
        assert descriptor["namespace"] == "dash_html_components"


def test_documents_use_the_async_markdown_component_and_selected_theme():
    light_document = render_document("button", lambda path: path, theme="light")
    dark_document = render_document("button", lambda path: path, theme="dark")
    system_document = render_document("button", lambda path: path, theme="system")

    light_markdown = [child for child in light_document.children if isinstance(child, dac.Markdown)]
    dark_markdown = [child for child in dark_document.children if isinstance(child, dac.Markdown)]
    system_markdown = [child for child in system_document.children if isinstance(child, dac.Markdown)]

    assert light_markdown
    assert dark_markdown
    assert system_markdown
    assert all("x-markdown-light" in child.className for child in light_markdown)
    assert all("x-markdown-dark" in child.className for child in dark_markdown)
    assert all("x-markdown-auto-theme" in child.className for child in system_markdown)
    assert all("x-markdown-light" not in child.className for child in system_markdown)
    assert all("x-markdown-dark" not in child.className for child in system_markdown)
    assert "dcc.Markdown" not in (DOCS_ROOT / "documents.py").read_text(encoding="utf-8")


def test_markdown_examples_cover_basic_and_sse_streaming_usage():
    _, markdown = load_document("markdown")
    documented = [match.group(2).strip() for match in DIRECTIVE.finditer(markdown) if match.group(1) == "demo"]

    assert documented == [
        "markdown-basic",
        "markdown-theme",
        "markdown-streaming-syntax",
        "markdown-sse",
    ]
    assert all(demo_id in DEMO_TEXT_EN for demo_id in documented)

    basic = DEMOS["markdown-basic"]
    theme = DEMOS["markdown-theme"]
    syntax = DEMOS["markdown-streaming-syntax"]
    streaming = DEMOS["markdown-sse"]
    assert isinstance(basic.layout(), dac.Markdown)
    assert "dac.Markdown" in basic.python_source
    assert "x-markdown-auto-theme" in basic.layout().className
    assert "dac.Segmented" in theme.python_source
    assert "x-markdown-dark" in theme.javascript_source
    assert "dac.EventSource" in syntax.python_source
    assert '"/markdown-syntax-sse"' in syntax.python_source
    assert "incompleteMarkdownComponentMap" in syntax.python_source
    assert "dcc.Interval" not in syntax.python_source
    assert "markdown.incompleteImage" in syntax.javascript_source
    assert "dac.EventSource" in streaming.python_source
    assert '@app.server.get("/markdown-sse")' in streaming.python_source
    assert "app.clientside_callback" in streaming.python_source
    assert 'Output("markdown-sse-start", "loading")' in streaming.python_source
    assert 'Output("markdown-sse-start", "children")' in streaming.python_source
    assert "运行中..." in streaming.python_source
    assert "Running..." in streaming.python_source_for("en-us")
    assert 'Input("markdown-sse-source", "status")' in streaming.python_source
    assert "running=[" not in streaming.python_source
    assert "Lock()" not in streaming.python_source
    assert streaming.javascript_source == ""
    assert "# Markdown example" in str(basic.layout_for("en-us"))
    assert "# Theme demo" in str(theme.layout_for("en-us"))
    assert "Markdown source" in str(syntax.layout_for("en-us"))
    assert "/markdown-sse?locale=en-us" in str(streaming.layout_for("en-us"))

    chinese_markdown = localize_markdown(markdown, "zh-cn")
    assert "### streaming" in chinese_markdown
    assert "### TailConfig" in chinese_markdown
    assert "### AnimationConfig" in chinese_markdown

    app = create_app()
    response = app.server.test_client().get("/markdown-sse?locale=en-us")
    payload = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.mimetype == "text/event-stream"
    assert response.headers["Cache-Control"] == "no-cache"
    assert response.headers["X-Accel-Buffering"] == "no"
    assert "data: # SSE streaming Markdown" in payload
    assert "data: Content is received chunk by chunk" in payload


def test_markdown_api_has_complete_bilingual_descriptions():
    generated = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]["Markdown"]["props"]
    generated_by_name = {row["property"]: row for row in generated}

    assert set(MARKDOWN_API_DESCRIPTIONS) == set(generated_by_name)
    chinese_table = _api_table("Markdown", "zh-cn")
    english_table = _api_table("Markdown", "en-us")
    chinese_rows = chinese_table.children[1].dataSource
    english_rows = english_table.children[1].dataSource

    assert next(row for row in chinese_rows if row["property"] == "content")["description"] == "需要渲染的 Markdown 内容"
    assert next(row for row in english_rows if row["property"] == "content")["description"] == "Markdown content to render."
    assert all(row["description"] != generated_by_name[row["property"]]["description"] for row in chinese_rows)


def test_documentation_app_is_the_entry_point_and_registers_document_routes():
    source = (DOCS_ROOT / "app.py").read_text(encoding="utf-8")
    app = create_app()

    assert 'if __name__ == "__main__":' in source
    assert "create_app().run(debug=True, dev_tools_ui=False, port=5000)" in source
    assert not (DOCS_ROOT.parent / "usage.py").exists()
    layout = app.layout() if callable(app.layout) else app.layout
    serialized_layout = str(layout.to_plotly_json())
    assert "usage-content" in serialized_layout
    assert "usage-happy-provider" in serialized_layout
    assert ERROR_FRAGMENT_ID in serialized_layout
    assert CLIENT_ERROR_STORE_ID in serialized_layout
    assert CLIENT_ERROR_SINK_ID in serialized_layout
    assert f"'maxCount': {ERROR_MESSAGE_MAX_COUNT}" in serialized_layout
    assert app._on_error is _handle_callback_error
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
    assert "Input(id='usage-search-query'" in serialized_layout
    assert "SearchInput(id='usage-search-query'" not in serialized_layout
    assert "usage-search-button-mobile" in serialized_layout
    assert "usage-search-tooltip" in serialized_layout
    assert "输入组件名称搜索..." in serialized_layout
    assert "pip install dash-ant-design" in serialized_layout
    assert "pip install dash-startup-loading-plugin" not in serialized_layout
    assert "overview_startup_plugin" not in serialized_layout
    assert "Dash Hooks 自动发现" not in serialized_layout
    assert "import dash_antd_components as dac" in serialized_layout
    assert serialized_layout.count("Prism(") >= 6
    assert "Function Props 函数属性" in serialized_layout
    assert "Function Props 是功能名称" not in serialized_layout
    assert "window.dashAntdFunctions" in serialized_layout
    assert "register(namespace, functions)" not in serialized_layout
    assert "registerFunction(namespace, name, fn)" not in serialized_layout
    assert "dacfuncs.tagRender = function" in serialized_layout
    assert '"namespace": "app"' not in serialized_layout
    assert "React.createElement(" in serialized_layout
    assert "dac.Tag" in serialized_layout
    assert "flex h-full min-h-0 min-w-0 flex-col" in serialized_layout
    assert "grid min-w-0 items-stretch gap-4 lg:grid-cols-2" in serialized_layout
    assert "showLineNumbers=True" in serialized_layout
    assert "Dash >= 2.0.0" in serialized_layout
    assert "推荐 Dash >= 3.0.3" in serialized_layout
    assert "data-search-key" in serialized_layout
    assert "usage-theme-menu" in serialized_layout
    assert "usage-theme-menu-label-text" in serialized_layout
    assert "theme-system" in serialized_layout
    assert "'overflowX': 'hidden'" in serialized_layout
    assert "#111d35" in serialized_layout
    assert "![scrollbar-width:none]" in serialized_layout
    assert "[&::-webkit-scrollbar]:!hidden" in serialized_layout
    assert "usage-glass-header" in serialized_layout
    assert "usage-glass-header relative z-[1200]" in serialized_layout
    assert "min-h-0 flex-1 overflow-y-auto bg-slate-50 p-5 md:p-8" in serialized_layout
    assert "usage-language-trigger" in serialized_layout
    assert "usage-language-tooltip" in serialized_layout
    assert "btn-inner" in serialized_layout
    assert "TranslationOutlined" not in serialized_layout
    assert "usage-help-button" not in serialized_layout
    assert "usage-user-menu" not in serialized_layout
    assert "Sider(" in serialized_layout
    assert "width=280" in serialized_layout
    index = app.server.test_client().get("/").get_data(as_text=True)
    assert "data-dash-loading" in index
    assert 'data-dash-loading-resource="style"' in index
    assert 'data-dash-loading-resource="script"' in index
    assert "resources/startup-loading.css" not in index
    assert "resources/startup-loading.js" not in index
    assert "#react-entry-point" in index
    assert "usage-boot-loading" not in app.index_string
    assert "--ant-layout-body-bg:var(--usage-layout-bg)" in app.index_string
    assert ':root #usage-content[data-route-ready="false"]{visibility:hidden}' in app.index_string
    assert "document.documentElement.classList.toggle('dark', dark)" in app.index_string
    assert "document.documentElement.classList.toggle('light', !dark)" in app.index_string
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
    assert any(
        output == f"{CLIENT_ERROR_SINK_ID}.children"
        and {(CLIENT_ERROR_STORE_ID, "data")} == {(item["id"], item["property"]) for item in callback["inputs"]}
        for output, callback in app.callback_map.items()
    )

    bundle = (DOCS_ROOT.parent / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert "window.dashAntdOnError = function" in bundle
    assert f'set_props("{CLIENT_ERROR_STORE_ID}"' in bundle
    assert "toggleSider: function (nClicks, collapsed)" in bundle
    assert "toggleMobileSearch: function (nClicks, expanded)" in bundle
    assert "event.ctrlKey || event.metaKey" in bundle
    assert "dacfuncs.search.open" in bundle
    config_provider_wave = DEMOS["config-provider-wave"]
    assert '"function": "wave.showInsetEffect"' in config_provider_wave.python_source
    assert '"function": "wave.showShakeEffect"' in config_provider_wave.python_source
    assert "dacfuncs.wave.showInsetEffect" in config_provider_wave.javascript_source
    assert "dacfuncs.wave.showShakeEffect" in config_provider_wave.javascript_source
    assert "dacfuncs.wave.showInsetEffect =" in bundle
    assert "dacfuncs.wave.showShakeEffect =" in bundle


def test_global_callback_error_handler_outputs_a_bounded_message(monkeypatch):
    updates = []
    monkeypatch.setattr("docs.app.set_props", lambda component_id, props: updates.append((component_id, props)))
    error = ValueError("  Invalid value\n" + "x" * (ERROR_MESSAGE_MAX_LENGTH + 20))

    assert _handle_callback_error(error) is None
    assert len(updates) == 1
    component_id, props = updates[0]
    message = props["children"]

    assert component_id == ERROR_FRAGMENT_ID
    assert isinstance(message, dac.Message)
    assert message.type == "error"
    assert message.maxCount == ERROR_MESSAGE_MAX_COUNT
    assert message.n_messages == 1
    assert message.messageKey.startswith("usage-callback-error-")
    assert message.content.startswith("操作失败：Invalid value ")
    assert len(message.content) <= len("操作失败：") + ERROR_MESSAGE_MAX_LENGTH
    assert message.content.endswith("…")


def test_example_route_includes_the_navigation_shell_in_initial_dash_layout():
    app = create_app()
    client = app.server.test_client()

    response = client.get(
        "/_dash-layout",
        headers={"Referer": "http://localhost/examples/button"},
    )

    assert response.status_code == 200
    layout = response.get_json()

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

    assert find_props(layout, "usage-sider") is not None
    assert find_props(layout, "usage-header") is not None


def test_breadcrumb_keys_are_unique_for_every_document_page():
    app = create_app()

    for page in PAGES:
        items = _breadcrumb(app, page.key)
        keys = [item["key"] for item in items]

        assert len(keys) == len(set(keys)), page.key
        assert keys == ["home", f"category-{page.category}", f"page-{page.key}"]


def test_english_locale_covers_navigation_documents_demos_and_search():
    app = create_app()
    relative = app.get_relative_path

    assert normalize_locale({"locale": "en-us"}) == "en-us"
    assert text("overview", "en-us") == "Overview"
    assert set(DEMO_TEXT_EN) == set(DEMOS)
    assert _sidebar_items(app, "en-us")[0]["label"] == "Overview"
    assert "Overview" in str(_breadcrumb(app, locale="en-us"))
    english_overview = str(_overview("en-us"))
    chinese_overview = str(_overview("zh-cn"))
    assert "Overview content is coming soon" not in english_overview
    assert "is a Dash component library built on the React Ant Design component library" in english_overview
    assert "pip install dash-ant-design" in english_overview
    assert "pip install dash-startup-loading-plugin" not in english_overview
    assert "Recommended companion" not in english_overview
    assert "Dash Hooks discovers the plugin automatically" not in english_overview
    assert "import dash_antd_components as dac" in english_overview
    assert "Function Props" in english_overview
    assert "Function Props is the feature name" not in english_overview
    assert "Dash Mantine" not in english_overview
    assert "DMC" not in english_overview
    assert "register(namespace, functions)" not in english_overview
    assert "registerFunction(namespace, name, fn)" not in english_overview
    assert "Component naming" in english_overview
    assert "overview-naming-group" in english_overview
    assert "overview-naming-query" in english_overview
    assert "overview-naming-table" in english_overview
    assert "overview-naming-pagination-summary" in english_overview
    assert "overview-naming-page-size" in english_overview
    assert "1–20 of" in english_overview
    assert "100 / page" in english_overview
    assert "Input.Search" in english_overview
    assert "SearchInput" in english_overview
    assert "dac.SearchInput" not in english_overview
    assert "TimePicker.RangePicker" in english_overview
    assert "TimeRangePicker" in english_overview
    assert "dac.TimeRangePicker" not in english_overview
    assert "Table.Summary.Cell" in english_overview
    assert "TableSummaryCell" in english_overview
    assert "dac.TableSummaryCell" not in english_overview
    assert "React component" in english_overview
    assert "Dash component" in english_overview
    assert "Minimal application" in english_overview
    assert "Common patterns" in english_overview
    assert "最小应用" in chinese_overview
    assert "组件命名" in chinese_overview
    assert "搜索 React 或 Dash 组件" in chinese_overview
    assert "React 组件名称" in chinese_overview
    assert "Dash 组件名称" in chinese_overview
    assert "第 1–20 项，共" in chinese_overview
    assert "导出名称整体采用语义优先规则" in chinese_overview
    assert "语义名称已足够明确时省略父组件前缀" in chinese_overview
    assert "通用写法" in chinese_overview
    assert "推荐搭配" not in chinese_overview
    assert "Dash Hooks 自动发现" not in chinese_overview
    assert "是基于 React Ant Design 组件库实现的 Dash 组件库" in chinese_overview

    button_document = str(render_document("button", relative, "en-us"))
    assert "Type presets" in button_document
    assert "View demo code" in button_document
    assert "Property" in button_document
    assert "按钮示例" not in button_document
    chinese_button_document = str(render_document("button", relative, "zh-cn"))
    assert "Set the button color; defaults to primary when variant='solid'." in button_document
    assert "设置按钮颜色；variant='solid' 时默认为 primary" in chinese_button_document

    modal_demo = str(demo_card(DEMOS["modal-basic"], relative, "en-us"))
    assert "Open modal" in modal_demo
    assert "Basic modal" in modal_demo
    assert "打开模态框" not in modal_demo
    standalone_modal_demo = str(demo_card(DEMOS["modal-basic"], relative, "en-us", standalone=True))
    assert "Open demo in a new window" not in standalone_modal_demo
    assert "View demo code" in standalone_modal_demo

    search_index = document_search_index(relative, "en-us")
    button_result = next(item for item in search_index if item["key"] == "button")
    assert button_result["label"] == "Button"
    assert button_result["category"] == "General"
    loading_source = DEMOS["loading"].python_source_for("en-us")
    assert "Button demo" in loading_source
    assert "Processing" in loading_source
    assert "处理Medium" not in loading_source


def test_overview_naming_table_uses_client_side_pagination_without_async_total():
    table = _find_component(_overview("zh-cn"), "overview-naming-table")

    assert isinstance(table, dac.Table)
    assert "total" not in table.pagination
    assert "total: filteredRows.length" not in inspect.getsource(_register_app_callbacks)


def test_list_sidebar_item_has_deprecated_tag():
    app = create_app()

    for locale, expected_title, expected_tag in (
        ("zh-cn", "List 列表", "废弃"),
        ("en-us", "List", "Deprecated"),
    ):
        data_display = next(item for item in _sidebar_items(app, locale) if item["key"] == "group-data-display")
        list_item = next(item for item in data_display["children"] if item["key"] == "list")
        label = list_item["label"]
        tag = next(child for child in label.children if isinstance(child, dac.Tag))

        assert label.children[0] == expected_title
        assert tag.children == expected_tag
        assert tag.color == "red"


def test_public_component_names_follow_the_documented_dash_convention():
    current_names = {
        "CompactSpace",
        "AddonSpace",
        "SearchInput",
        "PasswordInput",
        "TextAreaInput",
        "OTPInput",
        "InputNumber",
    }
    legacy_names = {
        "SpaceCompact",
        "SpaceAddon",
        "InputSearch",
        "InputPassword",
        "InputTextArea",
        "InputOTP",
        "NumberInput",
    }

    assert all(hasattr(dac, name) for name in current_names)
    assert all(not hasattr(dac, name) for name in legacy_names)
    assert current_names <= set(COMPONENT_TO_PAGE)
    assert legacy_names.isdisjoint(COMPONENT_TO_PAGE)

    _, input_markdown = load_document("input")
    _, number_input_markdown = load_document("input-number")
    assert "`dac.SearchInput`" in localize_markdown(input_markdown, "zh-cn")
    assert "`dac.TextAreaInput`" in localize_markdown(input_markdown, "en-us")
    assert "`dac.InputNumber`" in localize_markdown(number_input_markdown, "zh-cn")
    assert "retains its original name" in localize_markdown(number_input_markdown, "en-us")


def test_dash_specific_demos_are_explicitly_marked():
    dash_demo_ids = {
        "affix-change",
        "affix-dynamic-offset",
        "alert-closable",
        "alert-dash-state",
        "anchor-on-change",
        "anchor-on-click",
        "app-basic",
        "app-dash-config",
        "app-hooks-config",
        "auto-complete-dash-state",
        "avatar-dash-state",
        "avatar-dynamic",
        "badge-dynamic",
        "badge-standalone",
        "border-beam-dash-config",
        "breadcrumb-click-state",
        "button-debounce",
        "button-native-share",
        "calendar-dash-state",
        "calendar-lunar-state",
        "card-dash-state",
        "carousel-dash-state",
        "chart-brush",
        "chart-dynamic",
        "chart-events",
        "chart-function-props",
        "chart-gallery",
        "chart-realtime",
        "cascader-dash-state",
        "cascader-lazy",
        "checkbox-dash-state",
        "collapse-dash-state",
        "color-picker-dash-state",
        "config-provider-theme-token",
        "count-up-controls",
        "countdown-controls",
        "countdown-notice",
        "countdown-ten-second",
        "date-picker-dash-state",
        "dropdown-controlled",
        "dropdown-event",
        "dropdown-loading",
        "dropdown-selectable",
        "dnd-kit-basic",
        "dnd-kit-sortable",
        "drawer-dash-state",
        "drawer-resizable",
        "float-button-debounce",
        "form-list",
        "form-provider",
        "event-source-get",
        "event-source-post",
        "empty-global-config",
        "fragment-theme-token",
        "grid-use-breakpoint",
        "happy-provider-controlled",
        "image-controlled-preview",
        "image-dash-state",
        "image-gallery",
        "input-dash-state",
        "input-focus",
        "input-number-dash-state",
        "img-crop-basic",
        "img-crop-modal",
        "list-dash-state",
        "list-load-more",
        "list-pagination",
        "masonry-dynamic",
        "markdown-sse",
        "markdown-streaming-syntax",
        "menu-dash-state",
        "menu-inline-collapsed",
        "menu-single-parent",
        "menu-submenu-theme",
        "menu-switch-mode",
        "menu-theme",
        "menu-tooltip",
        "message-basic",
        "message-dash-state",
        "message-duration",
        "message-loading",
        "message-semantic-style",
        "message-stack",
        "message-types",
        "message-update",
        "mentions-dash-state",
        "modal-async-close",
        "modal-basic",
        "modal-button-props",
        "modal-confirm",
        "modal-custom-footer",
        "modal-dash-state",
        "modal-loading",
        "modal-mask",
        "modal-semantic-style",
        "modal-width",
        "notification-dash-state",
        "notification-destroy",
        "pagination-dash-state",
        "popconfirm-async",
        "popconfirm-conditional",
        "popconfirm-dash-state",
        "popover-dash-state",
        "progress-dynamic",
        "prism-options",
        "qr-code-dash-state",
        "radio-dash-state",
        "rate-dash-state",
        "result-style-class",
        "segmented-dash-state",
        "select-dash-state",
        "skeleton-element",
        "slider-event",
        "spin-dash-state",
        "spin-delay",
        "spin-fullscreen",
        "spin-nested",
        "spin-progress",
        "steps-dash-state",
        "tabs-draggable",
        "tabs-dash-state",
        "splitter-events",
        "statistic-dash-state",
        "switch-dash-state",
        "table-dash-state",
        "table-column-drag-sort",
        "table-controlled-filter-sorter",
        "table-drag-handle",
        "table-drag-sort",
        "table-dynamic-settings",
        "table-editable-row",
        "table-hidden-columns",
        "table-pagination",
        "table-remote-data",
        "table-row-selection",
        "table-selection-actions",
        "table-tree",
        "tag-dash-state",
        "time-picker-dash-state",
        "timeline-dash-state",
        "tooltip-dash-state",
        "top-progress-basic",
        "top-progress-custom",
        "tour-dash-state",
        "transfer-dash-state",
        "tree-async",
        "tree-dash-state",
        "tree-draggable",
        "tree-select-async",
        "tree-select-dash-state",
        "upload-dash-state",
        "upload-server-route",
        "upload-sortable-list",
        "skeleton-children",
        "skeleton-list",
        "loading",
        "browser-action",
        "watermark-config",
        "watermark-dash-state",
        "watermark-modal-drawer",
    }
    assert all(DEMOS[demo_id].source == "dash" for demo_id in dash_demo_ids)
    assert all(demo.source == "antd" for demo_id, demo in DEMOS.items() if demo_id not in dash_demo_ids)


def test_examples_do_not_explicitly_initialize_dash_event_counters_to_zero():
    explicit_zeroes = []
    for demo in DEMOS.values():
        for node in ast.walk(ast.parse(demo.python_source)):
            if (
                isinstance(node, ast.keyword)
                and node.arg
                and node.arg.startswith("n_")
                and isinstance(node.value, ast.Constant)
                and node.value.value == 0
            ):
                explicit_zeroes.append(f"{demo.id}:{node.lineno}:{node.arg}")

    assert explicit_zeroes == []


def test_named_function_demo_sources_only_show_referenced_javascript():
    checked = 0
    for demo in DEMOS.values():
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        available = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript)}
        expected = references & available
        if not expected:
            continue

        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert shown == expected, demo.id
        checked += 1

    assert checked >= 30

    def card_id(card):
        return card.children.id if getattr(card, "text", None) == "Dash" else card.id

    def demo_cards(document):
        return next(
            [wrapper.children for wrapper in child.children]
            for child in document.children
            if getattr(child, "className", None) == "columns-1 gap-5 xl:columns-2"
        )

    document = render_document("button", lambda path: path)
    cards = demo_cards(document)
    assert [card_id(card) for card in cards][-4:] == [
        "button-debounce",
        "button-native-share",
        "loading",
        "browser-action",
    ]
    assert [card.children.id for card in cards if getattr(card, "text", None) == "Dash"] == [
        "button-debounce",
        "button-native-share",
        "loading",
        "browser-action",
    ]

    float_button_document = render_document("float-button", lambda path: path)
    assert [card_id(card) for card in demo_cards(float_button_document)][-2:] == [
        "float-button-back-top",
        "float-button-debounce",
    ]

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
    native_share_source = DEMOS["button-native-share"].python_source
    native_share_javascript = DEMOS["button-native-share"].javascript_source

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
    assert "button.showLoading" not in loading_source
    assert '_loading_button(\n                    "custom"' in loading_source
    assert 'Input({"type": "button-loading-trigger", "index": MATCH}, "n_clicks")' in loading_source
    assert 'Output({"type": "button-loading-trigger", "index": MATCH}, "loading")' in loading_source
    assert "running=[" in loading_source
    assert loading_javascript == ""
    assert 'Output("button-multiple-output", "children")' in multiple_source
    assert 'Input("button-multiple-actions", "n_clicks")' in multiple_source
    assert 'Input("button-multiple-menu", "n_clicks")' in multiple_source
    assert 'State("button-multiple-menu", "activeKey")' in multiple_source
    assert 'return f"Clicked: {labels.get(active_key, active_key)}"' in multiple_source
    assert 'dac.Button("text", type="text", block=True)' in block_source
    assert '"Dashed Button"' in disabled_background_source
    assert '"dashedBgDisabled"' in disabled_background_source
    assert '"function": "button.shareCurrentPage"' in native_share_source
    assert "navigator.share(shareData)" in native_share_javascript
    assert "navigator.clipboard.writeText(shareData.url)" in native_share_javascript


def test_chinese_spacing_demo_keeps_chinese_children_in_english_layout_and_source():
    layout = str(DEMOS["button-chinese-space"].layout_for("en-us"))
    source = DEMOS["button-chinese-space"].python_source_for("en-us")

    assert layout.count("确定") == 2
    assert "OK" not in layout
    assert 'dac.Button("确定"' in source
    assert 'dac.Button("OK"' not in source


def test_english_examples_and_documents_have_complete_translations():
    assert _untranslated_demo_layouts() == {}
    assert _untranslated_demo_sources() == {}
    assert _untranslated_documents() == {}


def test_english_layout_translation_does_not_mutate_shared_demo_components():
    demo = DEMOS["dropdown-basic"]
    chinese_before = str(demo.layout())

    english = str(demo.layout_for("en-us"))
    chinese_after = str(demo.layout())

    assert "1st menu item" in english
    assert chinese_after == chinese_before
    assert "第一个菜单项" in chinese_after


def test_docs_directory_contains_only_documentation_sources_and_generated_data():
    unexpected = [
        path
        for path in DOCS_ROOT.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".md", ".json", ".py", ".pot", ".po", ".mo"}
    ]
    assert unexpected == []
