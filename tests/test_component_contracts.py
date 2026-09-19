import gzip
import inspect
import json
import re
from pathlib import Path
from typing import Literal, get_args, get_origin

import pytest
from dash import html
from typing_extensions import Literal as ExtensionsLiteral

import dash_antd_components as dac
from dash_antd_components import _imports_

from .component_cases import collect_component_types, make_case, make_target

DATE_PICKER_TYPES = ["date", "month", "week", "year", "quarter"]
LITERAL_ORIGINS = {Literal, ExtensionsLiteral}
MAIN_BUNDLE_CHUNKS = {
    "async-anchor.js",
    "async-breadcrumb.js",
    "async-count.js",
    "async-floating.js",
    "async-input.js",
    "async-layout.js",
    "async-menu.js",
    "async-pagination.js",
    "async-steps.js",
    "async-tabs.js",
    "async-upload.js",
}

CONSOLIDATED_ASYNC_CHUNKS = {
    "async-cascader.js",
    "async-controls.js",
    "async-form.js",
    "async-mentions.js",
    "async-overlay.js",
    "async-transfer.js",
}

MAIN_BUNDLE_MAX_BYTES = 800 * 1024
MAIN_BUNDLE_MAX_GZIP_BYTES = 240 * 1024
NON_CHUNK_JAVASCRIPT = {"dash_antd_components.js"}
VISUALIZATION_CHUNK_BUDGETS = {
    "async-visualization-common.js": (900 * 1024, 250 * 1024),
    "async-chart.js": (900 * 1024, 270 * 1024),
    "async-infographic.js": (850 * 1024, 260 * 1024),
    "async-sheet.js": (500 * 1024, 150 * 1024),
    "async-sheet-export.js": (100 * 1024, 40 * 1024),
}


def test_component_theme_resolution_does_not_observe_the_dom():
    source_root = Path(__file__).parents[1] / "src" / "components"
    source = "\n".join(path.read_text(encoding="utf-8") for path in source_root.rglob("*.tsx"))

    assert "prefers-color-scheme" not in source
    assert "document.documentElement" not in source
    assert "new MutationObserver" not in source


@pytest.mark.parametrize(
    ("group", "component_name"),
    [
        ("feedback", "Drawer"),
        ("feedback", "Message"),
        ("feedback", "Modal"),
        ("feedback", "ModalConfirm"),
        ("feedback", "Notification"),
        ("dataDisplay", "Tour"),
    ],
)
def test_portal_only_async_components_do_not_reserve_layout_space(group, component_name):
    source = (Path(__file__).parents[1] / "src" / "components" / "core" / group / f"{component_name}.tsx").read_text(
        encoding="utf-8"
    )

    assert "fallback={null}" in source
    if group == "feedback":
        assert 'group="feedback"' in source


@pytest.mark.parametrize("component_name", dac.__all__)
def test_component_serializes_and_is_covered(component_name):
    target = make_target(component_name)
    descriptor = target.to_plotly_json()

    assert descriptor["namespace"] == "dash_antd_components"
    assert descriptor["type"] == component_name
    assert component_name in collect_component_types(make_case(component_name))


def test_component_inventory_matches_generated_exports():
    assert len(dac.__all__) == len(set(dac.__all__))
    assert set(dac.__all__) == set(_imports_.__all__)
    assert "Prism" in dac.__all__


def test_infographic_serializes_image_export_config():
    props = dac.Infographic(
        options="infographic list-row-simple",
        export={"format": "png", "pixelRatio": 2, "filename": "chart"},
    ).to_plotly_json()["props"]

    assert props["export"] == {"format": "png", "pixelRatio": 2, "filename": "chart"}
    assert "exportTrigger" not in props
    assert "exportEvent" not in props


def test_javascript_bundle_externalizes_react_jsx_runtime():
    bundle = (Path(__file__).parents[1] / "dash_antd_components" / "dash_antd_components.js").read_text()

    assert "ReactJSXRuntime" in bundle
    assert "node_modules/react/cjs/react" not in bundle
    assert "node_modules/react-dom/cjs/react-dom-client" not in bundle


def test_main_javascript_bundle_stays_within_loading_budget():
    bundle_path = Path(__file__).parents[1] / "dash_antd_components" / "dash_antd_components.js"
    bundle = bundle_path.read_bytes()

    assert len(bundle) <= MAIN_BUNDLE_MAX_BYTES
    assert len(gzip.compress(bundle)) <= MAIN_BUNDLE_MAX_GZIP_BYTES


def test_visualization_chunks_stay_within_loading_budgets():
    package_path = Path(__file__).parents[1] / "dash_antd_components"

    for filename, (raw_limit, gzip_limit) in VISUALIZATION_CHUNK_BUDGETS.items():
        bundle = (package_path / filename).read_bytes()
        assert len(bundle) <= raw_limit, filename
        assert len(gzip.compress(bundle)) <= gzip_limit, filename


def test_non_main_javascript_resources_use_lowercase_kebab_case_names():
    package_path = Path(__file__).parents[1] / "dash_antd_components"
    packaged_paths = {path.name for path in package_path.glob("*.js")}
    resource_paths = {resource["relative_package_path"] for resource in dac._js_dist if "relative_package_path" in resource}

    assert "dash_antd_components.js" in resource_paths
    assert packaged_paths.isdisjoint(MAIN_BUNDLE_CHUNKS)
    assert resource_paths.isdisjoint(MAIN_BUNDLE_CHUNKS)
    assert {path for path in packaged_paths if path.startswith("async-")} == {
        path for path in resource_paths if path.startswith("async-")
    }
    for paths in (packaged_paths, resource_paths):
        assert all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.js", path) for path in paths - NON_CHUNK_JAVASCRIPT)
        assert {path for path in paths if path.startswith("async-locale")} == {"async-locale.js"}


def test_small_related_async_chunks_are_consolidated():
    package_path = Path(__file__).parents[1] / "dash_antd_components"
    packaged_paths = {path.name for path in package_path.glob("async-*.js")}

    assert {
        "async-data-entry.js",
        "async-feedback.js",
        "async-form-upload.js",
        "async-media.js",
        "async-navigation.js",
        "async-other.js",
        "async-select.js",
    } <= packaged_paths
    assert packaged_paths.isdisjoint(CONSOLIDATED_ASYNC_CHUNKS)


def test_auto_complete_serializes_state_and_named_function_references():
    props = dac.AutoComplete(
        dac.TextAreaInput(placeholder="Input here"),
        options=[
            {"value": "Burns Bay Road", "label": dac.Text("Burns Bay Road")},
            {
                "label": "Addresses",
                "options": [{"value": "Downing Street", "disabled": True}],
            },
        ],
        showSearch={
            "filterOption": {
                "function": "autoComplete.caseInsensitive",
                "options": {"caseSensitive": False},
            }
        },
        popupRender={"function": "autoComplete.popup", "options": {"footer": True}},
        getPopupContainer={"function": "autoComplete.container"},
        classNames={"popup": {"root": "auto-complete-popup"}},
        styles={"function": "autoComplete.styles", "options": {"compact": True}},
        size="medium",
        virtual=False,
        value="",
        searchValue="",
        selectedValue=None,
    ).to_plotly_json()["props"]

    assert props["options"][0]["label"].to_plotly_json()["type"] == "Text"
    assert props["options"][1]["options"][0]["disabled"] is True
    assert props["showSearch"]["filterOption"]["options"] == {"caseSensitive": False}
    assert props["popupRender"]["options"] == {"footer": True}
    assert props["styles"]["options"] == {"compact": True}
    assert props["size"] == "medium"
    assert props["virtual"] is False

    proptypes = (Path(__file__).parents[1] / "dash_antd_components" / "proptypes.js").read_text()
    auto_complete_proptypes = proptypes.split("pk.AutoComplete.propTypes =", 1)[1].split("pk.Avatar.propTypes =", 1)[0]
    assert "showSearch:pt.oneOfType([pt.bool,pt.shape({filterOption:pt.any})])" in auto_complete_proptypes
    assert "popupRender:pt.shape({function:pt.string,options:pt.any})" in (auto_complete_proptypes)
    assert "getPopupContainer:pt.shape({function:pt.string,options:pt.any})" in (auto_complete_proptypes)
    assert "filterOption:" not in auto_complete_proptypes.split("showSearch:", 1)[0]

    search_input = dac.SearchInput(enterButton=True).to_plotly_json()["props"]
    search_input_proptypes = proptypes.split("pk.SearchInput.propTypes =", 1)[1].split("pk.Select.propTypes =", 1)[0]
    assert search_input["enterButton"] is True
    assert "enterButton:pt.any" in search_input_proptypes


def test_cascader_show_search_accepts_configuration_objects():
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text(encoding="utf-8"))
    cascader = next(value for value in metadata.values() if value["displayName"] == "Cascader")
    show_search_types = cascader["props"]["showSearch"]["type"]["value"]

    assert {item["name"] for item in show_search_types} == {"bool", "shape"}
    shape = next(item for item in show_search_types if item["name"] == "shape")
    assert {
        "autoClearSearchValue",
        "filter",
        "limit",
        "matchInputWidth",
        "render",
        "searchIcon",
        "searchValue",
        "sort",
    } <= set(shape["value"])

    props = dac.Cascader(
        options=[{"value": "zhejiang", "label": "Zhejiang"}],
        showSearch={"filter": {"function": "cascader.filter"}},
        selectedOptions=[
            [
                {"value": "zhejiang", "label": "Zhejiang"},
                {"value": "hangzhou", "label": "Hangzhou"},
            ]
        ],
    ).to_plotly_json()["props"]
    assert props["showSearch"]["filter"]["function"] == "cascader.filter"
    assert props["selectedOptions"][0][1]["value"] == "hangzhou"

    proptypes = (Path(__file__).parents[1] / "dash_antd_components" / "proptypes.js").read_text()
    cascader_proptypes = proptypes.split("pk.Cascader.propTypes =", 1)[1].split("pk.CascaderPanel.propTypes =", 1)[0]
    cascader_panel_proptypes = proptypes.split("pk.CascaderPanel.propTypes =", 1)[1].split("pk.Checkbox.propTypes =", 1)[0]
    assert "selectedOptions:pt.any" in cascader_proptypes
    assert "selectedOptions:pt.any" in cascader_panel_proptypes


def test_color_picker_serializes_gradient_state_and_named_function_references():
    gradient = [
        {"color": "rgb(16, 142, 233)", "percent": 0},
        {"color": "rgb(135, 208, 104)", "percent": 100},
    ]
    props = dac.ColorPicker(
        dac.Button("Open"),
        value=gradient,
        defaultFormat="rgb",
        format="hex",
        mode=["single", "gradient"],
        showText={"function": "colorPicker.customText"},
        arrow={"pointAtCenter": True},
        presets=[{"label": "Recommended", "colors": ["#1677ff", gradient]}],
        panelRender={"function": "colorPicker.titlePanelRender"},
        classNames={"function": "colorPicker.semanticClassNames"},
        styles={"function": "colorPicker.semanticStyles"},
        size="medium",
        completeValue="#1677ff",
    ).to_plotly_json()["props"]

    assert props["children"].to_plotly_json()["type"] == "Button"
    assert props["value"][1] == {"color": "rgb(135, 208, 104)", "percent": 100}
    assert props["mode"] == ["single", "gradient"]
    assert props["showText"]["function"] == "colorPicker.customText"
    assert props["arrow"] == {"pointAtCenter": True}
    assert props["presets"][0]["colors"][1] == gradient
    assert props["panelRender"]["function"] == "colorPicker.titlePanelRender"
    assert props["size"] == "medium"

    proptypes = (Path(__file__).parents[1] / "dash_antd_components" / "proptypes.js").read_text()
    color_picker_proptypes = proptypes.split("pk.ColorPicker.propTypes =", 1)[1].split("pk.DatePicker.propTypes =", 1)[0]
    assert "size:pt.oneOf(['small','medium','large'])" in color_picker_proptypes
    assert "showText:pt.oneOfType([pt.bool,pt.shape({function:pt.string,options:pt.any})])" in color_picker_proptypes
    assert "mode:pt.oneOfType([pt.oneOf([\"single\"]),pt.oneOf([\"gradient\"]),pt.arrayOf(pt.oneOf(['single','gradient']))])" in (
        color_picker_proptypes
    )
    assert "value:pt.any" in color_picker_proptypes
    assert "defaultValue:pt.any" in color_picker_proptypes


def test_breadcrumb_serializes_structured_items_and_dash_state():
    props = dac.Breadcrumb(
        params={"id": 1},
        items=[
            {
                "key": "component",
                "title": dac.Icon(icon="home-outlined"),
                "menu": {
                    "items": [{"key": "button", "label": "Button", "href": "/components/button"}],
                },
            },
            {"type": "separator", "separator": ">"},
        ],
        classNames={"root": "breadcrumb-root", "item": "breadcrumb-item"},
        styles={"separator": {"color": "#1677ff"}},
    ).to_plotly_json()["props"]

    assert props["params"] == {"id": 1}
    assert props["items"][0]["menu"]["items"][0]["key"] == "button"
    assert props["items"][1] == {"type": "separator", "separator": ">"}
    assert props["classNames"]["item"] == "breadcrumb-item"
    assert props["styles"]["separator"]["color"] == "#1677ff"

    proptypes = (Path(__file__).parents[1] / "dash_antd_components" / "proptypes.js").read_text()
    breadcrumb_proptypes = proptypes.split("pk.Breadcrumb.propTypes =", 1)[1].split("pk.Dropdown.propTypes =", 1)[0]
    assert "params:pt.any" in breadcrumb_proptypes
    assert "classNames:pt.oneOfType([pt.shape({function:pt.string,options:pt.any}),pt.objectOf(pt.any)])" in breadcrumb_proptypes
    assert "styles:pt.oneOfType([pt.shape({function:pt.string,options:pt.any}),pt.objectOf(pt.any)])" in breadcrumb_proptypes
    assert "onClick:pt.shape({})" not in breadcrumb_proptypes
    assert "label:pt.any" in breadcrumb_proptypes
    assert "icon:pt.any" in breadcrumb_proptypes
    assert "extra:pt.any" in breadcrumb_proptypes


def test_dropdown_serializes_structured_menu_and_dash_state():
    props = dac.Dropdown(
        dac.Button("Open"),
        arrow={"pointAtCenter": True},
        menu={
            "items": [
                {
                    "key": "settings",
                    "label": dac.Text("Settings"),
                    "icon": dac.Icon(icon="setting-outlined"),
                    "extra": "⌘S",
                    "children": [{"key": "profile", "label": "Profile"}],
                }
            ],
            "selectable": True,
        },
        classNames={"root": "dropdown-root"},
        styles={"function": "dropdown.styles", "options": {"rounded": True}},
        open=True,
        activeKey="settings",
        selectedKeys=["settings"],
    ).to_plotly_json()["props"]

    assert props["arrow"] == {"pointAtCenter": True}
    assert props["menu"]["items"][0]["extra"] == "⌘S"
    assert props["styles"]["options"] == {"rounded": True}
    assert props["open"] is True
    assert props["activeKey"] == "settings"
    assert props["selectedKeys"] == ["settings"]

    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    dropdown = next(value for value in metadata.values() if value["displayName"] == "Dropdown")
    arrow_types = {value["name"] for value in dropdown["props"]["arrow"]["type"]["value"]}
    assert {"bool", "shape"} <= arrow_types
    assert {item["name"] for item in dropdown["props"]["classNames"]["type"]["value"]} == {"shape", "objectOf"}
    assert {item["name"] for item in dropdown["props"]["styles"]["type"]["value"]} == {"shape", "objectOf"}
    assert dropdown["props"]["menu"]["type"]["value"]["items"]["value"]["value"]["label"]["name"] == "any"
    assert "onOpenChange" not in dropdown["props"]
    for event_name in ("onClick", "onSelect", "onDeselect"):
        assert event_name not in dropdown["props"]["menu"]["type"]["value"]


def test_menu_serializes_items_semantics_and_dash_state():
    props = dac.Menu(
        items=[
            {
                "key": "settings",
                "label": dac.Text("Settings"),
                "icon": dac.Icon(icon="setting-outlined"),
                "children": [{"key": "profile", "label": "Profile"}],
                "popupRender": {"function": "menu.itemPopup", "options": {"width": 320}},
            }
        ],
        classNames={"root": "menu-root", "subMenu": {"item": "submenu-item"}},
        styles={"function": "menu.styles", "options": {"compact": True}},
        popupRender={"function": "menu.popup", "options": {"columns": 2}},
        popupContainer="#menu-container",
        activeKey="settings",
        selectedKeys=["settings"],
    ).to_plotly_json()["props"]

    assert props["items"][0]["popupRender"]["options"] == {"width": 320}
    assert props["classNames"]["subMenu"]["item"] == "submenu-item"
    assert props["styles"]["options"] == {"compact": True}
    assert props["popupRender"]["options"] == {"columns": 2}
    assert props["popupContainer"] == "#menu-container"
    assert props["activeKey"] == "settings"
    assert props["selectedKeys"] == ["settings"]

    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    menu = next(value for value in metadata.values() if value["displayName"] == "Menu")
    assert menu["props"]["items"]["type"]["name"] == "arrayOf"
    assert menu["props"]["items"]["type"]["value"]["name"] == "any"
    assert {item["name"] for item in menu["props"]["classNames"]["type"]["value"]} == {"shape", "objectOf"}
    assert {item["name"] for item in menu["props"]["styles"]["type"]["value"]} == {"shape", "objectOf"}
    for prop_name in ("onClick", "onSelect", "onDeselect", "onOpenChange"):
        assert prop_name not in menu["props"]
    options = menu["props"]["popupRender"]["type"]["value"]["options"]
    assert options["name"] == "any"


def test_space_size_accepts_horizontal_and_vertical_gap_pair():
    props = dac.Space(size=[8, 16]).to_plotly_json()["props"]
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    space_metadata = next(value for value in metadata.values() if value["displayName"] == "Space")
    size_type = space_metadata["props"]["size"]["type"]
    proptypes = (Path(__file__).parents[1] / "dash_antd_components" / "proptypes.js").read_text()

    assert props["size"] == [8, 16]
    assert any(member["name"] == "arrayOf" for member in size_type["value"])
    assert "pk.Space.propTypes = {children:pt.node,\n size:pt.oneOfType([pt.number" in proptypes
    assert "pt.arrayOf(pt.oneOfType([pt.number" in proptypes


def test_markdown_api_serializes_safe_function_references_and_streaming_options():
    props = dac.Markdown(
        content="# Markdown",
        components={"code": {"function": "markdown.code"}},
        config={"renderer": {"function": "markdown.renderer"}},
        streaming={
            "hasNextChunk": True,
            "enableAnimation": True,
            "tail": {
                "content": "...",
                "component": {"function": "markdown.tail", "options": {"color": "blue"}},
            },
        },
        dompurifyConfig={"USE_PROFILES": {"html": True}},
        disableDefaultStyles=["table", "code"],
        **{"data-testid": "markdown"},
    ).to_plotly_json()["props"]

    assert props["components"]["code"]["function"] == "markdown.code"
    assert "codeBlock" not in props
    assert props["config"]["renderer"]["function"] == "markdown.renderer"
    assert props["streaming"]["tail"]["component"]["function"] == "markdown.tail"
    assert props["streaming"]["tail"]["component"]["options"] == {"color": "blue"}
    assert props["dompurifyConfig"] == {"USE_PROFILES": {"html": True}}
    assert props["disableDefaultStyles"] == ["table", "code"]
    assert props["data-testid"] == "markdown"


def test_markdown_registers_its_async_javascript_chunk():
    resources = dac.Markdown._js_dist
    markdown_chunk = next(resource for resource in resources if resource.get("relative_package_path") == "async-markdown.js")

    assert markdown_chunk["async"] == "lazy"
    assert markdown_chunk["namespace"] == "dash_antd_components"


def test_prism_serializes_display_options_and_registers_shared_chunk():
    props = dac.Prism(
        code="const value = 1;",
        language="javascript",
        copyable=True,
        showLineNumbers=True,
        wrapLongLines=True,
        theme="system",
    ).to_plotly_json()["props"]
    resources = dac.Prism._js_dist
    shared_chunk = next(resource for resource in resources if resource.get("relative_package_path") == "async-prism-shared.js")

    assert props == {
        "code": "const value = 1;",
        "language": "javascript",
        "copyable": True,
        "showLineNumbers": True,
        "wrapLongLines": True,
        "theme": "system",
    }
    assert shared_chunk["async"] == "lazy"
    assert shared_chunk["namespace"] == "dash_antd_components"


def test_prism_uses_config_provider_background_with_fixed_css_palette_fallbacks():
    root = Path(__file__).parents[1]
    component_source = (root / "src/components/fragments/Prism.tsx").read_text()
    stylesheet = (root / "src/components/fragments/Prism.css").read_text()

    assert "getPrismThemeStyle" not in component_source
    assert "getDesignToken" not in component_source
    assert "data-theme={resolvedTheme}" in component_source
    assert '"--prism-bg": token.colorBgContainer' in component_source
    assert "--prism-bg: #f5f5f5" in stylesheet
    assert '.dac-prism[data-theme="dark"]' in stylesheet
    assert "--prism-bg: #1f1f1f" in stylesheet


def test_chart_auto_serializes_and_registers_ava_async_chunk():
    props = dac.Chart(
        options={
            "type": "auto",
            "data": [{"genre": "Sports", "sold": 275}],
        }
    ).to_plotly_json()["props"]

    assert props["options"]["type"] == "auto"
    ava_chunk = next(resource for resource in dac.Chart._js_dist if resource.get("relative_package_path") == "async-chart-ava.js")
    assert ava_chunk["async"] == "lazy"
    assert ava_chunk["namespace"] == "dash_antd_components"


def test_chart_runtime_registers_sunburst_plot_extension():
    source = (Path(__file__).parents[1] / "src/components/fragments/Chart.tsx").read_text(encoding="utf-8")

    assert 'from "@antv/g2-extension-plot"' in source
    assert "extend(Runtime, { ...stdlib(), ...extensionPlotlib() })" in source
    assert "withSunburstTheme(spec, token)" in source
    assert "withSankeyTooltip(spec)" in source
    assert 'item.field !== "source" && item.field !== "target"' in source
    assert "fill: token.colorTextSecondary" in source
    assert "fill: token.colorPrimary" in source
    assert "stroke: token.colorBgContainer" in source
    assert "drillDown: getDrillDownTheme(token)" in source
    assert "viewFill: token.colorBgContainer" in source
    assert "labelFill: token.colorText" in source
    assert "fill: token.colorText" in source
    assert "fill: token.colorTextLightSolid" in source
    assert "itemLabelFillOpacity: 1" in source
    assert "labelOpacity: 1" in source
    assert "titleFill: token.colorText" in source
    assert "connectorStroke: token.colorBorder" in source
    assert "[configSignal, emitEvent, getEventOptions, themeSignal]" in source


def test_chart_options_defaults_to_empty_spec():
    props = dac.Chart(id="empty-g2").to_plotly_json()["props"]

    assert props["id"] == "empty-g2"
    assert "options" not in props


def test_chart_serializes_unified_event_contract():
    props = dac.Chart(
        options={"type": "point", "data": []},
        events={"element:click": True, "brush:end": {"maxItems": 100}},
        eventData={
            "schemaVersion": 1,
            "source": "g2",
            "name": "element:click",
            "category": "pointer",
            "sequence": 1,
            "timestamp": 1,
            "detail": {"datum": {"x": 1, "y": 2}},
        },
    ).to_plotly_json()["props"]

    assert props["events"]["brush:end"]["maxItems"] == 100
    assert props["eventData"]["detail"]["datum"] == {"x": 1, "y": 2}
    assert not {"clickData", "hoverData", "selectedData", "relayoutData", "config"} & props.keys()


def test_chart_serializes_browser_image_export_config():
    props = dac.Chart(
        options={"type": "interval", "data": []},
        export={"format": "webp", "filename": "chart", "quality": 0.8, "pixelRatio": 2},
    ).to_plotly_json()["props"]

    assert props["export"] == {"format": "webp", "filename": "chart", "quality": 0.8, "pixelRatio": 2}
    assert "exportTrigger" not in props
    assert "exportEvent" not in props


def test_chart_image_export_control_reserves_chart_space():
    root = Path(__file__).parents[1]
    chart_source = (root / "src/components/fragments/Chart.tsx").read_text(encoding="utf-8")
    button_source = (root / "src/components/fragments/ImageExportButton.tsx").read_text(encoding="utf-8")

    assert "withImageExportMargin(spec, Boolean(imageExportRef.current))" in chart_source
    assert "Math.max(marginRight," in chart_source
    assert "if (!contextCanvas)" in chart_source
    assert "new ImageExporter({ canvas: contextCanvas })" in chart_source
    assert 'isolation: "isolate"' in chart_source
    assert "zIndex: 10" in button_source


def test_lottie_serializes_playback_controls_and_registers_async_chunk():
    source = {
        "v": "5.7.4",
        "fr": 30,
        "ip": 0,
        "op": 30,
        "w": 64,
        "h": 64,
        "assets": [],
        "layers": [],
    }
    props = dac.Lottie(
        src=source,
        loop=2,
        speed=1.5,
        operation="playSegments",
        segments=[[0, 15], [15, 30]],
        queueSegments=True,
    ).to_plotly_json()["props"]

    assert props["src"] == source
    assert props["loop"] == 2
    assert props["operation"] == "playSegments"
    assert props["segments"] == [[0, 15], [15, 30]]
    assert props["queueSegments"] is True
    lottie_chunk = next(
        resource for resource in dac.Lottie._js_dist if resource.get("relative_package_path") == "async-lottie.js"
    )
    assert lottie_chunk["async"] == "lazy"
    assert lottie_chunk["namespace"] == "dash_antd_components"


def test_sheet_serializes_nested_export_controls():
    component = dac.Sheet(
        dac.Space([dac.SheetExport(dac.Button("Custom")), dac.SheetExport(fileName="sales")]),
        dataCfg={"fields": {"rows": ["region"], "values": ["sales"]}, "data": []},
        options={"interaction": {"copy": {"enable": True}}},
    )
    props = component.to_plotly_json()["props"]

    assert props["children"].to_plotly_json()["type"] == "Space"
    assert props["options"]["interaction"]["copy"]["enable"] is True
    export_chunk = next(
        resource for resource in dac.SheetExport._js_dist if resource.get("relative_package_path") == "async-sheet-export.js"
    )
    assert export_chunk["async"] == "lazy"


def test_sheet_serializes_adaptive_dimensions_and_container_function():
    component = dac.Sheet(
        dataCfg={"fields": {"rows": ["region"], "values": ["sales"]}, "data": []},
        options={"width": 600, "height": 480},
        adaptive={
            "width": True,
            "height": False,
            "getContainer": {"function": "s2.getAdaptiveContainer"},
        },
    )
    props = component.to_plotly_json()["props"]

    assert props["adaptive"] == {
        "width": True,
        "height": False,
        "getContainer": {"function": "s2.getAdaptiveContainer"},
    }
    assert props["options"] == {"width": 600, "height": 480}


def test_sheet_serializes_loading_and_switcher_fields():
    sheet = dac.Sheet(
        dataCfg={"fields": {"rows": ["region"], "values": ["sales"]}, "data": []},
        loading=True,
    )
    switcher = dac.SheetSwitcher(
        id="sales-fields",
        rows={"items": [{"id": "region"}]},
        columns={"items": [{"id": "category"}]},
        values={
            "selectable": True,
            "items": [{"id": "sales"}, {"id": "profit", "checked": False}],
        },
    )

    assert sheet.to_plotly_json()["props"]["loading"] is True
    assert switcher.to_plotly_json()["props"]["values"]["selectable"] is True
    switcher_chunk = next(
        resource for resource in dac.SheetSwitcher._js_dist if resource.get("relative_package_path") == "async-sheet-switcher.js"
    )
    assert switcher_chunk["async"] == "lazy"


def test_sheet_clears_selection_state_when_native_selection_resets():
    source = (Path(__file__).parents[1] / "src/components/fragments/Sheet.tsx").read_text(encoding="utf-8")

    assert "sheet.on(S2Event.GLOBAL_RESET, onReset)" in source
    assert "selectionState: null" in source


def test_sheet_supports_grid_analysis_cells_and_custom_tooltip_actions():
    component = dac.Sheet(
        dataCfg={"fields": {"rows": ["group"], "values": ["value"]}, "data": []},
        sheetType="gridAnalysis",
        events={"tooltip:action": True},
    )
    props = component.to_plotly_json()["props"]
    source = (Path(__file__).parents[1] / "src/components/fragments/Sheet.tsx").read_text(encoding="utf-8")

    assert props["sheetType"] == "gridAnalysis"
    assert props["events"] == {"tooltip:action": True}
    assert "drawCustomContent(this)" in source
    assert 'emitEventRef.current(name, "interaction"' in source


def test_sheet_supports_native_theme_names_and_generated_brand_palette():
    component = dac.Sheet(
        dataCfg={"fields": {"rows": ["region"], "values": ["sales"]}, "data": []},
        themeCfg={"name": "colorful"},
        themeColor="#1677ff",
    )
    props = component.to_plotly_json()["props"]
    source = (Path(__file__).parents[1] / "src/components/fragments/Sheet.tsx").read_text(encoding="utf-8")

    assert props["themeCfg"] == {"name": "colorful"}
    assert props["themeColor"] == "#1677ff"
    assert "generatePalette({ ...getPalette(name), brandColor })" in source
    assert "sheet.setThemeCfg(nextThemeCfg)" in source
    assert ".render(false)" in source


def test_sheet_default_theme_follows_config_provider_tokens():
    source = (Path(__file__).parents[1] / "src/components/fragments/Sheet.tsx").read_text(encoding="utf-8")

    assert "getDefaultThemeCfg(token)" in source
    assert 'const name: ThemeName = "default"' in source
    assert "backgroundColor: token.colorBgContainer" in source
    assert "header ? token.colorPrimary : token.colorBgContainer" in source
    assert "fill: token.colorTextLightSolid" in source
    assert "backgroundColor: token.colorPrimaryHover" in source
    assert "backgroundColor: token.colorPrimaryActive" in source
    assert "horizontalBorderColor: token.colorBorderSecondary" in source
    assert "verticalBorderColor: token.colorBorderSecondary" in source
    assert "fill: token.colorText" in source
    assert "fill: token.colorTextSecondary" in source
    assert "backgroundColor: token.controlItemBgHover" in source
    assert "backgroundColor: token.controlItemBgActive" in source
    assert "borderColor: token.colorPrimary" in source
    assert "brandColor: token.colorPrimary" in source
    assert "horizontalBorderWidth: token.lineWidth" in source
    assert "verticalBorderWidth: token.lineWidth" in source
    assert "horizontalBorderColorOpacity: 1" in source
    assert "verticalBorderColorOpacity: 1" in source
    assert "top: token.paddingSM" in source
    assert "searchResult: { backgroundColor: token.colorInfoBg" in source
    assert "highlight: { backgroundColor: token.colorWarningBg" in source
    assert "derivedMeasureText" in source
    assert "good: token.colorSuccess" in source
    assert "satisfactory: token.colorWarning" in source
    assert "bad: token.colorError" in source
    assert "backgroundColor: token.colorFillSecondary" in source
    assert "thumbColor: token.colorFillSecondary" in source
    assert "shadowColors" in source
    assert 'right: "rgba(0,0,0,0)"' in source
    assert "backgroundColor: token.colorBgMask" in source
    assert "const { hashId, token } = antdTheme.useToken()" in source
    assert "useDeepCompareSignal({ hashId, themeCfg: resolvedThemeCfg })" in source
    assert ".render(true)" in source


def test_sheet_theme_demo_keeps_explicit_default_selection():
    callbacks = (Path(__file__).parents[1] / "docs/src/callbacks/extensions/sheet.py").read_text(encoding="utf-8")
    layout = (Path(__file__).parents[1] / "docs/src/layouts/extensions/sheet/layout.py").read_text(encoding="utf-8")

    assert 'id="sheet-theme-control"' in layout
    assert 'value="default"' in layout
    assert 'Output("sheet-theme-control", "value")' not in callbacks
    assert 'Output("sheet-theme-control", "value")' not in layout


def test_sheet_mini_chart_neutral_values_inherit_current_theme_text_color():
    layout = (Path(__file__).parents[1] / "docs/src/layouts/extensions/sheet/layout.py").read_text(encoding="utf-8")

    assert "dacfuncs.s2.miniChartTextColor" in layout
    assert "return {};" in layout
    assert "return { fill: token.colorText };" not in layout


def test_dnd_kit_serializes_json_safe_props_and_registers_async_chunk():
    provider = dac.DragDropProvider(
        [
            dac.Draggable(
                "Drag",
                dragId="card-1",
                type="card",
                data={"nested": {"value": 1}},
            ),
            dac.Droppable(
                "Drop",
                dropId="target-1",
                accept=["card", 2],
            ),
            dac.Sortable(
                "Sort",
                sortableId="sort-1",
                index=0,
                group="cards",
                data={"order": [1, 2]},
                asChild=True,
                handle=dac.Icon(icon="holder-outlined"),
                handleAriaLabel="Move card",
            ),
            dac.DragOverlay("Overlay", dropAnimation={"duration": 120}),
        ],
        eventTypes=["dragStart", "dragEnd"],
        dragMoveThrottle=80,
        pointerActivationDistance=10,
    )
    props = provider.to_plotly_json()["props"]

    assert props["children"][0].data == {"nested": {"value": 1}}
    assert props["children"][1].accept == ["card", 2]
    assert props["children"][2].data == {"order": [1, 2]}
    assert props["children"][2].asChild is True
    assert props["children"][2].handle.icon == "holder-outlined"
    assert props["children"][2].handleAriaLabel == "Move card"
    assert props["children"][3].dropAnimation == {"duration": 120}
    assert props["eventTypes"] == ["dragStart", "dragEnd"]
    assert props["pointerActivationDistance"] == 10

    resources = dac.DragDropProvider._js_dist
    dnd_chunk = next(resource for resource in resources if resource.get("relative_package_path") == "async-dnd.js")
    assert dnd_chunk["async"] == "lazy"
    assert dnd_chunk["namespace"] == "dash_antd_components"

    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    draggable = next(value for value in metadata.values() if value["displayName"] == "Draggable")
    droppable = next(value for value in metadata.values() if value["displayName"] == "Droppable")
    sortable = next(value for value in metadata.values() if value["displayName"] == "Sortable")
    provider_metadata = next(value for value in metadata.values() if value["displayName"] == "DragDropProvider")
    assert draggable["props"]["data"]["type"]["name"] == "objectOf"
    assert draggable["props"]["data"]["type"]["value"]["name"] == "any"
    assert any(member["name"] == "arrayOf" for member in droppable["props"]["accept"]["type"]["value"])
    assert sortable["props"]["asChild"]["type"]["name"] == "bool"
    assert sortable["props"]["handle"]["type"]["name"] == "node"
    assert provider_metadata["props"]["pointerActivationDistance"]["type"]["name"] == "number"


def test_markdown_lazy_content_does_not_block_startup_shell():
    source = (Path(__file__).parents[1] / "src" / "components" / "extensions" / "Markdown.tsx").read_text(encoding="utf-8")

    assert 'data-dac-deferred-content="Markdown"' in source
    assert 'data-dac-async-placeholder="Markdown"' not in source
    assert "minHeight" in source
    assert "<Skeleton active title={false}" in source


def test_config_provider_theme_supports_dash_persistence():
    signature = inspect.signature(dac.ConfigProvider.__init__)
    parameters = signature.parameters

    assert {"persistence", "persisted_props", "persistence_type"} <= parameters.keys()
    assert {
        "componentDisabled",
        "componentSize",
        "csp",
        "direction",
        "getPopupContainer",
        "getTargetContainer",
        "iconPrefixCls",
        "locale",
        "popupMatchSelectWidth",
        "popupOverflow",
        "prefixCls",
        "renderEmpty",
        "theme",
        "variant",
        "virtual",
        "warning",
        "wave",
    } <= parameters.keys()
    assert {"style", "className", "classNames", "styles", "rootClassName", "autoFocus"}.isdisjoint(parameters)
    assert "mode" not in str(parameters["theme"].annotation)

    props = dac.ConfigProvider(
        "Content",
        id="theme-provider",
        theme={
            "algorithm": ["dark", "compact"],
            "components": {"Button": {"algorithm": True}},
            "cssVar": {"prefix": "demo", "key": "theme-provider"},
            "hashed": False,
            "inherit": True,
            "token": {"colorPrimary": "#1677ff"},
            "zeroRuntime": False,
        },
        componentSize="medium",
        csp={"nonce": "test-nonce"},
        locale={
            "locale": "cy",
            "Empty": {"description": "Dim data"},
        },
        list={"itemPadding": "8px"},
        popupMatchSelectWidth=False,
        warning={"strict": False},
        persistence=True,
        persisted_props=["theme"],
        persistence_type="local",
    ).to_plotly_json()["props"]

    assert props["theme"]["algorithm"] == ["dark", "compact"]
    assert props["theme"]["cssVar"] == {"prefix": "demo", "key": "theme-provider"}
    assert props["componentSize"] == "medium"
    assert props["locale"] == {
        "locale": "cy",
        "Empty": {"description": "Dim data"},
    }
    assert props["list"] == {"itemPadding": "8px"}
    assert props["popupMatchSelectWidth"] is False
    assert props["persistence"] is True
    assert props["persisted_props"] == ["theme"]
    assert props["persistence_type"] == "local"

    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    provider_metadata = next(value for value in metadata.values() if value["displayName"] == "ConfigProvider")
    assert {member["name"] for member in provider_metadata["props"]["locale"]["type"]["value"]} == {
        "string",
        "object",
    }


@pytest.mark.parametrize("picker", DATE_PICKER_TYPES)
def test_date_picker_modes_use_picker_prop(picker):
    single = dac.DatePicker(picker=picker).to_plotly_json()
    date_range = dac.DateRangePicker(picker=picker).to_plotly_json()

    assert single["props"]["picker"] == picker
    assert date_range["props"]["picker"] == picker


def test_button_api_props_serialize_without_wrapper_defaults():
    button = dac.Button(
        "Submit",
        autoInsertSpace=False,
        autoFocus=True,
        block=True,
        classNames={"root": "custom-root", "icon": "custom-icon"},
        color="geekblue",
        danger=True,
        disabled=True,
        ghost=True,
        href="/submit",
        htmlType="submit",
        icon=dac.Icon(icon="check-outlined"),
        iconPlacement="end",
        loading={"delay": 100, "icon": dac.Icon(icon="loading-outlined")},
        shape="round",
        size="medium",
        styles={"root": {"fontWeight": 600}},
        target="report-window",
        type="primary",
        variant="solid",
    ).to_plotly_json()["props"]

    assert button["size"] == "medium"
    assert button["shape"] == "round"
    assert button["color"] == "geekblue"
    assert button["variant"] == "solid"
    assert button["loading"]["delay"] == 100
    assert button["target"] == "report-window"

    provider = dac.ConfigProvider(
        dac.Button("Loading", loading=True),
        button={
            "autoInsertSpace": False,
            "shape": "round",
            "loadingIcon": dac.Icon(icon="smile-outlined"),
        },
    ).to_plotly_json()["props"]
    assert provider["button"]["shape"] == "round"
    assert provider["button"]["loadingIcon"].to_plotly_json()["type"] == "Icon"


def test_sider_collapsed_state_supports_dash_persistence():
    parameters = set(inspect.signature(dac.Sider.__init__).parameters)
    assert {"persistence", "persisted_props", "persistence_type"} <= parameters

    props = dac.Sider(
        collapsed=False,
        persistence=True,
        persisted_props=["collapsed"],
        persistence_type="local",
    ).to_plotly_json()["props"]

    assert props["persistence"] is True
    assert props["persisted_props"] == ["collapsed"]
    assert props["persistence_type"] == "local"


def test_fragment_exposes_config_provider_appearance():
    parameters = set(inspect.signature(dac.Fragment.__init__).parameters)
    assert {"tokenKeys", "token", "hashId", "locale", "theme"} <= parameters

    props = dac.Fragment(tokenKeys=["colorPrimary", "colorBgContainer"]).to_plotly_json()["props"]
    assert props["tokenKeys"] == ["colorPrimary", "colorBgContainer"]


def test_button_python_signature_matches_documented_api():
    parameters = set(inspect.signature(dac.Button.__init__).parameters)
    documented = {
        "autoInsertSpace",
        "block",
        "classNames",
        "color",
        "danger",
        "disabled",
        "ghost",
        "href",
        "htmlType",
        "icon",
        "iconPlacement",
        "loading",
        "shape",
        "size",
        "styles",
        "target",
        "type",
        "variant",
    }
    form_only = {
        "form",
        "formAction",
        "formEncType",
        "formMethod",
        "formNoValidate",
        "formTarget",
        "name",
        "value",
    }

    assert documented <= parameters
    assert form_only.isdisjoint(parameters)


def test_button_components_do_not_expose_onclick_function_props():
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    components = {value["displayName"]: value for value in metadata.values()}
    for component_name in ("Button", "FloatButton", "FloatButtonGroup", "BackTop"):
        parameters = inspect.signature(getattr(dac, component_name).__init__).parameters
        assert "onClick" not in parameters
        assert "onClick" not in components[component_name]["props"]


def test_generated_metadata_does_not_expose_onclick_function_props():
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())

    def find_onclick(value, path="metadata"):
        if isinstance(value, dict):
            for key, child in value.items():
                child_path = f"{path}.{key}"
                if key == "onClick":
                    yield child_path
                yield from find_onclick(child, child_path)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                yield from find_onclick(child, f"{path}[{index}]")

    assert list(find_onclick(metadata)) == []


def test_divider_python_api_matches_ant_design_and_serializes_semantic_props():
    signature = inspect.signature(dac.Divider.__init__)
    parameters = signature.parameters

    title_placement = next(
        argument for argument in get_args(parameters["titlePlacement"].annotation) if get_origin(argument) in LITERAL_ORIGINS
    )
    assert set(get_args(title_placement)) == {"center", "end", "start"}
    size_literal = next(
        argument for argument in get_args(parameters["size"].annotation) if get_origin(argument) in LITERAL_ORIGINS
    )
    assert set(get_args(size_literal)) == {"small", "medium", "large"}

    props = dac.Divider(
        "Section",
        type="horizontal",
        orientation="horizontal",
        titlePlacement="start",
        orientationMargin=24,
        size="medium",
        variant="dotted",
        plain=True,
        classNames={"function": "divider.classNames"},
        styles={"content": {"margin": 0}},
    ).to_plotly_json()["props"]

    assert props["titlePlacement"] == "start"
    assert props["type"] == "horizontal"
    assert props["orientationMargin"] == 24
    assert props["size"] == "medium"
    assert props["variant"] == "dotted"
    assert props["classNames"] == {"function": "divider.classNames"}
    assert props["styles"] == {"content": {"margin": 0}}


def test_flex_python_api_matches_ant_design_and_serializes_css_values():
    signature = inspect.signature(dac.Flex.__init__)
    parameters = signature.parameters

    assert "str" in str(parameters["gap"].annotation)
    orientation_literal = next(
        item for item in get_args(parameters["orientation"].annotation) if get_origin(item) in LITERAL_ORIGINS
    )
    assert set(get_args(orientation_literal)) == {"horizontal", "vertical"}

    props = dac.Flex(
        ["One", "Two"],
        orientation="vertical",
        wrap="wrap-reverse",
        justify="space-evenly",
        align="flex-end",
        flex="1 1 auto",
        gap="2rem",
        component="section",
    ).to_plotly_json()["props"]

    assert props["orientation"] == "vertical"
    assert props["wrap"] == "wrap-reverse"
    assert props["justify"] == "space-evenly"
    assert props["gap"] == "2rem"
    assert props["component"] == "section"


def test_grid_python_api_matches_ant_design_and_serializes_responsive_values():
    row_signature = inspect.signature(dac.Row.__init__)
    col_signature = inspect.signature(dac.Col.__init__)

    assert "str" in str(row_signature.parameters["gutter"].annotation)
    assert "Align" in str(row_signature.parameters["align"].annotation)
    assert "Xxxl" in str(col_signature.parameters["xxxl"].annotation)
    assert "str" not in str(col_signature.parameters["span"].annotation)

    row_props = dac.Row(
        [
            dac.Col(
                "Responsive",
                span=6,
                xs={"span": 24, "order": 2},
                md={"span": 12, "offset": 6},
                xxxl={"span": 4, "flex": "20%"},
            )
        ],
        gutter=["2rem", {"xs": 8, "md": 24}],
        align={"xs": "top", "md": "middle"},
        justify={"xs": "start", "lg": "space-between"},
        wrap=False,
    ).to_plotly_json()["props"]

    assert row_props["gutter"] == ["2rem", {"xs": 8, "md": 24}]
    assert row_props["align"] == {"xs": "top", "md": "middle"}
    assert row_props["justify"] == {"xs": "start", "lg": "space-between"}
    column_props = row_props["children"][0].to_plotly_json()["props"]
    assert column_props["span"] == 6
    assert column_props["md"] == {"span": 12, "offset": 6}
    assert column_props["xxxl"] == {"span": 4, "flex": "20%"}

    empty_column_props = dac.Col("No forced span").to_plotly_json()["props"]
    assert "span" not in empty_column_props


def test_grid_generated_metadata_preserves_responsive_runtime_types():
    metadata_path = Path(__file__).parents[1] / "dash_antd_components" / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    components = {
        path.rsplit("/", 1)[-1].removesuffix(".tsx"): details
        for path, details in metadata.items()
        if path.endswith(("/Col.tsx", "/Row.tsx"))
    }

    for breakpoint in ("xs", "sm", "md", "lg", "xl", "xxl", "xxxl"):
        value_types = {value["name"] for value in components["Col"]["props"][breakpoint]["type"]["value"]}
        assert value_types == {"number", "shape"}

    gutter_types = {value["name"] for value in components["Row"]["props"]["gutter"]["type"]["value"]}
    assert {"string", "number", "shape", "arrayOf"} <= gutter_types
    assert "shape" in {value["name"] for value in components["Row"]["props"]["align"]["type"]["value"]}
    assert "shape" in {value["name"] for value in components["Row"]["props"]["justify"]["type"]["value"]}


def test_masonry_generated_metadata_preserves_responsive_runtime_types():
    props = dac.Masonry(
        columns={"xs": 1, "sm": 2, "md": 3, "lg": 4},
        gutter=[{"xs": 8, "sm": 12, "md": 16}, 24],
    ).to_plotly_json()["props"]
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    api = json.loads((Path(__file__).parents[1] / "docs" / "src" / "resources" / "generated" / "api.json").read_text())
    masonry = next(value for value in metadata.values() if value["displayName"] == "Masonry")
    masonry_api = api["components"]["Masonry"]
    gutter_api = next(prop for prop in masonry_api["props"] if prop["property"] == "gutter")

    assert props["columns"] == {"xs": 1, "sm": 2, "md": 3, "lg": 4}
    assert props["gutter"] == [{"xs": 8, "sm": 12, "md": 16}, 24]
    assert {value["name"] for value in masonry["props"]["columns"]["type"]["value"]} == {"number", "shape"}
    columns_shape = next(value for value in masonry["props"]["columns"]["type"]["value"] if value["name"] == "shape")
    assert set(columns_shape["value"]) == {"xs", "sm", "md", "lg", "xl", "xxl", "xxxl"}
    gutter_type = masonry["props"]["gutter"]["type"]
    assert "string" not in str(gutter_type)
    assert "xxxl" not in str(gutter_type)
    assert {"xs", "sm", "md", "lg", "xl", "xxl"} <= set(str(gutter_type).split("'"))
    assert gutter_api["effective_default"] == "0"
    assert "MasonryGapType" in gutter_api["python_type"]
    assert "string" not in gutter_api["react_type"]
    assert "xxxl" not in gutter_api["react_type"]


def test_masonry_layout_items_preserve_original_layout_callback_shape():
    items = [{"key": "first", "data": {"height": 120}, "children": html.Div("First")}]
    layout_data = [{"key": "first", "column": 2}]

    props = dac.Masonry(items=items, layoutData=layout_data).to_plotly_json()["props"]

    assert not hasattr(dac, "MasonryItem")
    assert props["items"][0]["data"] == {"height": 120}
    assert props["items"][0]["children"].to_plotly_json()["props"]["children"] == "First"
    assert props["layoutData"] == layout_data


def test_anchor_generated_metadata_accepts_complete_api_shapes():
    props = dac.Anchor(
        affix={"offsetTop": 16},
        classNames={"root": "anchor-root", "itemTitle": "anchor-title"},
        styles={"function": "anchor.semanticStyles", "options": {"color": "#1677ff"}},
        getCurrentAnchor={"function": "anchor.current", "options": {"href": "#part-2"}},
        clickedLink="#part-2",
        activeLink="#part-2",
        items=[
            {
                "key": "part-1",
                "href": "#part-1",
                "title": "Part 1",
                "children": [
                    {
                        "key": "part-2",
                        "href": "#part-2",
                        "title": "Part 2",
                        "targetOffset": 24,
                    }
                ],
            }
        ],
    ).to_plotly_json()["props"]
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    anchor = next(value for value in metadata.values() if value["displayName"] == "Anchor")

    assert props["affix"]["offsetTop"] == 16
    assert props["classNames"]["itemTitle"] == "anchor-title"
    assert props["styles"]["options"] == {"color": "#1677ff"}
    assert props["items"][0]["children"][0]["targetOffset"] == 24
    assert "classNames" in anchor["props"]
    assert "styles" in anchor["props"]
    assert anchor["props"]["items"]["type"]["value"]["value"]["targetOffset"]["name"] == "number"
    assert anchor["props"]["items"]["type"]["value"]["value"]["children"]["name"] == "arrayOf"
    options_type = anchor["props"]["getCurrentAnchor"]["type"]["value"]["options"]
    assert options_type["name"] == "any"
    assert "onClick" not in anchor["props"]
    assert "onChange" not in anchor["props"]


def test_icon_generated_metadata_accepts_two_tone_color_pair():
    props = dac.Icon(
        icon="star-twotone",
        twoToneColor=["#1677ff", "#e6f4ff"],
    ).to_plotly_json()["props"]
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    icon = next(value for value in metadata.values() if value["displayName"] == "Icon")

    assert props["twoToneColor"] == ["#1677ff", "#e6f4ff"]
    assert {value["name"] for value in icon["props"]["twoToneColor"]["type"]["value"]} == {"string", "arrayOf"}


def test_typography_generated_metadata_accepts_configuration_objects():
    paragraph_props = dac.Paragraph(
        "Typography",
        actions={"placement": "start"},
        copyable={"text": "Hello, Ant Design!"},
        editable={
            "text": "Typography",
            "triggerType": ["icon", "text"],
        },
        editableText="Typography",
        ellipsis={
            "rows": 2,
            "expandable": "collapsible",
            "symbol": dac.Text("Toggle"),
            "tooltip": {"title": dac.Text("Full text"), "placement": "top"},
        },
        ellipsisExpanded=False,
        ellipsisVisible=True,
        n_copy=1,
        editing=False,
    ).to_plotly_json()["props"]
    metadata = json.loads((Path(__file__).parents[1] / "dash_antd_components" / "metadata.json").read_text())
    components = {
        value["displayName"]: value for value in metadata.values() if value["displayName"] in {"Paragraph", "Text", "Title"}
    }

    assert paragraph_props["copyable"] == {"text": "Hello, Ant Design!"}
    assert paragraph_props["actions"] == {"placement": "start"}
    assert paragraph_props["editable"]["triggerType"] == ["icon", "text"]
    assert paragraph_props["ellipsis"]["rows"] == 2
    assert paragraph_props["ellipsis"]["expandable"] == "collapsible"
    assert paragraph_props["ellipsis"]["symbol"].to_plotly_json()["type"] == "Text"
    assert paragraph_props["ellipsis"]["tooltip"]["title"].to_plotly_json()["type"] == "Text"
    assert paragraph_props["ellipsis"]["tooltip"]["placement"] == "top"
    assert paragraph_props["editableText"] == "Typography"
    assert paragraph_props["ellipsisExpanded"] is False
    assert paragraph_props["ellipsisVisible"] is True
    assert paragraph_props["editing"] is False
    for component in components.values():
        for prop_name in ("copyable", "editable", "ellipsis"):
            value_types = {value["name"] for value in component["props"][prop_name]["type"]["value"]}
            assert {"bool", "shape"} <= value_types

        assert "editableText" in component["props"]
        for prop_name in (
            "actions",
            "ellipsisVisible",
            "n_copy",
            "editing",
        ):
            assert prop_name in component["props"]
        for old_prop_name in (
            "editEvent",
            "n_edit",
            "editAction",
            "n_edit_start",
            "n_edit_change",
            "n_edit_cancel",
            "n_edit_end",
            "n_ellipsis_change",
            "n_ellipsis_expand",
        ):
            assert old_prop_name not in component["props"]
        assert component["props"]["actions"]["type"]["value"]["placement"]["value"] == [
            {"value": "'start'", "computed": False},
            {"value": "'end'", "computed": False},
        ]
        editable_shape = next(value for value in component["props"]["editable"]["type"]["value"] if value["name"] == "shape")
        assert "onChange" not in editable_shape["value"]

    paragraph_ellipsis = next(
        value for value in components["Paragraph"]["props"]["ellipsis"]["type"]["value"] if value["name"] == "shape"
    )
    assert "onExpand" not in paragraph_ellipsis["value"]
    assert "ellipsisExpanded" in components["Paragraph"]["props"]
    assert "ellipsisExpanded" in components["Title"]["props"]
    assert "ellipsisExpanded" not in components["Text"]["props"]

    link = next(value for value in metadata.values() if value["displayName"] == "Link")
    for prop_name in ("actions", "editableText", "editing", "n_copy"):
        assert prop_name in link["props"]
    for old_prop_name in (
        "editEvent",
        "n_edit",
        "editAction",
        "n_edit_start",
        "n_edit_change",
        "n_edit_cancel",
        "n_edit_end",
    ):
        assert old_prop_name not in link["props"]
    assert "ellipsisVisible" not in link["props"]
    components_with_event = {component["displayName"] for component in metadata.values() if "event" in component["props"]}
    assert components_with_event == {"EventSource"}
