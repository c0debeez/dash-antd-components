from __future__ import annotations

import json
from pathlib import Path

from dash import Dash
from dash.development.base_component import Component
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from docs import create_app
from docs.catalog import PAGES_BY_KEY
from docs.examples.extensions.chart import CHART_GALLERY_FIGURES, CHART_GALLERY_GROUPS, DEMOS as CHART_DEMOS
from docs.examples.extensions.chart import _gallery_options
from docs.examples.extensions.chart import register_callbacks as register_chart
from docs.i18n import CHART_API_DESCRIPTIONS, demo_text, page_title

ROOT = Path(__file__).resolve().parents[1]


def test_chart_is_documented_and_lazy_loaded():
    page = PAGES_BY_KEY["chart"]
    assert page.components == ("Chart",)
    assert all(isinstance(demo.layout(), Component) for demo in CHART_DEMOS)
    assert any("async-chart" in item["relative_package_path"] for item in dac.Chart._js_dist)
    assert page_title(page, "en-us") == "Chart"


def test_chart_api_translations_cover_generated_props():
    generated = json.loads((ROOT / "docs/_generated/api.json").read_text(encoding="utf-8"))["components"]
    props = {item["property"] for item in generated["Chart"]["props"]}
    assert set(CHART_API_DESCRIPTIONS) == props
    assert all(chinese and english for chinese, english in CHART_API_DESCRIPTIONS.values())


def test_chart_examples_cover_dash_events_and_function_props():
    demos = {demo.id: demo for demo in CHART_DEMOS}
    assert {
        "chart-basic",
        "chart-gallery",
        "chart-dynamic",
        "chart-realtime",
        "chart-events",
        "chart-linked",
        "chart-brush",
        "chart-function-props",
    } == demos.keys()
    gallery_types = {chart_type for group in CHART_GALLERY_GROUPS.values() for chart_type, _label in group["charts"]}
    assert gallery_types == {
        "bar",
        "line",
        "scatter",
        "area",
        "histogram",
        "treemap",
        "pie",
        "rose",
        "mirror",
        "stock",
        "link",
        "boxplot",
        "word-cloud",
        "sunburst",
        "funnel",
        "bullet",
        "sparkline",
        "violin",
        "heatmap",
        "venn",
        "helix",
    }
    assert gallery_types == CHART_GALLERY_FIGURES.keys()
    sparkline = CHART_GALLERY_FIGURES["sparkline"]
    assert sparkline["type"] == "line"
    assert (sparkline["width"], sparkline["height"]) == (480, 80)
    assert sparkline["axis"] is False
    assert sparkline["labels"][0]["selector"] == "last"
    assert sparkline["interaction"]["tooltip"]["render"] == {"function": "chart.sparklineTooltip"}
    helix = CHART_GALLERY_FIGURES["helix"]
    assert helix["encode"] == {"x": "time", "y": "group", "color": "logFPKM"}
    assert helix["coordinate"]["type"] == "helix"
    assert len(helix["data"]) == 144
    assert _gallery_options("special", {"locale": "en-us"})[-2:] == [
        {"label": "Sparkline", "value": "sparkline"},
        {"label": "Helix", "value": "helix"},
    ]
    assert 'Output("chart-gallery-target", "figure")' in demos["chart-gallery"].python_callback
    assert 'Output("chart-realtime", "figure")' in demos["chart-realtime"].python_callback
    assert 'Input("chart-realtime-timer", "n_intervals")' in demos["chart-realtime"].python_callback
    assert "@app.callback(" in demos["chart-realtime"].python_callback
    assert "app.clientside_callback(" not in demos["chart-realtime"].python_callback
    assert "return _realtime_figure(n_intervals)" in demos["chart-realtime"].python_callback
    realtime = demos["chart-realtime"].layout().children[0].figure
    assert realtime["type"] == "area"
    assert realtime["encode"] == {"x": "time", "y": "load", "shape": "smooth"}
    assert realtime["animate"]["update"] == {"duration": 800, "easing": "linear"}
    assert len(realtime["data"]) == 30
    assert [item["time"] for item in realtime["data"]] == list(range(30))
    assert 'Input("chart-events", "clickData")' in demos["chart-events"].python_callback
    assert 'Input("chart-events", "hoverData")' in demos["chart-events"].python_callback
    assert 'Input("chart-events", "selectedData")' in demos["chart-events"].python_callback
    assert 'Output("chart-linked-detail", "figure")' in demos["chart-linked"].python_callback
    assert 'Input("chart-linked-source", "clickData")' in demos["chart-linked"].python_callback
    assert 'Input("chart-linked-source", "hoverData")' not in demos["chart-linked"].python_callback
    assert "app.clientside_callback(" in demos["chart-linked"].python_callback
    assert 'Input("chart-brush", "selectedData")' in demos["chart-brush"].python_callback
    assert "dacfuncs.chart.formatCurrency = function" in demos["chart-function-props"].javascript
    bundle = (ROOT / "assets" / "bundle.js").read_text(encoding="utf-8")
    assert "window.dashAntd.registerFunction(" not in bundle
    assert "dacfuncs.chart.formatCurrency = function" in bundle
    assert demo_text(demos["chart-events"], "en-us") == (
        "Chart Interaction Events",
        "Convert click, hover, and element selection events into Dash properties",
    )
    assert demo_text(demos["chart-linked"], "en-us") == (
        "Linked Charts",
        "Link charts with clickData and clear the selection by clicking the empty plot area",
    )


def test_chart_callbacks_are_registered():
    app = Dash(__name__)
    register_chart(app)

    assert "..chart-gallery-type.options...chart-gallery-type.value.." in app.callback_map
    assert "chart-gallery-target.figure" in app.callback_map
    assert "chart-dynamic.figure" in app.callback_map
    assert "chart-realtime.figure" in app.callback_map
    assert callable(app.callback_map["chart-realtime.figure"]["callback"])
    assert "chart-events-output.code" in app.callback_map
    linked_callback = app.callback_map["..chart-linked-detail.figure...chart-linked-output.code.."]
    assert "callback" not in linked_callback
    assert linked_callback["inputs"] == [
        {"id": "chart-linked-source", "property": "clickData"},
    ]
    assert "chart-brush-output.code" in app.callback_map


def test_chart_uses_system_theme_without_overriding_explicit_g2_theme():
    source = (ROOT / "src" / "components" / "fragments" / "Chart.tsx").read_text(encoding="utf-8")
    styles = (ROOT / "src" / "components" / "fragments" / "Chart.css").read_text(encoding="utf-8")
    assert 'window.matchMedia("(prefers-color-scheme: dark)")' in source
    assert "observer.observe(element" in source
    assert "if (spec.theme === undefined)" in source
    assert 'systemDarkRef.current ? "classicDark" : "classic"' in source
    assert 'data-dac-chart-theme={systemDark ? "dark" : "light"}' in source
    assert '[data-dac-chart-theme="dark"] .g2-tooltip' in styles
    assert "color: #fff !important" in styles


def test_chart_uses_g2_data_updates_for_stable_realtime_specs():
    source = (ROOT / "src" / "components" / "fragments" / "Chart.tsx").read_text(encoding="utf-8")

    assert "const canChangeData" in source
    assert "!hasNestedData(previous)" in source
    assert "isEqual(withoutData(previous), withoutData(next))" in source
    assert "chart.changeData(spec.data)" in source


def test_chart_brush_preserves_native_g2_selection_style():
    source = (ROOT / "src" / "components" / "fragments" / "Chart.tsx").read_text(encoding="utf-8")
    examples = (ROOT / "docs" / "examples" / "extensions" / "chart.py").read_text(encoding="utf-8")

    assert "withPlotlyBrushStyle" not in source
    assert "PLOTLY_BRUSH_MASK_STYLE" not in source
    assert '"interaction": {"brushHighlight": True}' in examples


def test_chart_clears_click_data_from_the_plot_background():
    source = (ROOT / "src" / "components" / "fragments" / "Chart.tsx").read_text(encoding="utf-8")

    assert 'chart.on("plot:click"' in source
    assert "source.target?.className === PLOT_CLASS_NAME" in source
    assert "setPropsRef.current?.({ clickData: null })" in source


def test_chart_renders_and_updates_figure(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/chart")

    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script(
            "return document.querySelector('#chart-dynamic canvas, #chart-dynamic svg') !== null"
        )
    )
    update = dash_duo.driver.find_element("id", "chart-update-trigger")
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", update)
    update.click()
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.execute_script(
            "return document.querySelector('#chart-dynamic canvas, #chart-dynamic svg') !== null"
        )
    )

    canvas_hash = """
        const canvas = document.querySelector('#chart-basic-target canvas');
        if (!canvas) return null;
        const data = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
        let hash = 2166136261;
        for (let index = 0; index < data.length; index += 16) {
            hash = Math.imul(hash ^ data[index], 16777619);
            hash = Math.imul(hash ^ data[index + 1], 16777619);
            hash = Math.imul(hash ^ data[index + 2], 16777619);
        }
        return hash >>> 0;
    """
    before_theme_change = dash_duo.driver.execute_script(canvas_hash)
    dash_duo.driver.execute_script(
        """
        const root = document.documentElement;
        const dark = !root.classList.contains('dark');
        root.classList.toggle('dark', dark);
        root.classList.toggle('light', !dark);
        root.dataset.usageTheme = dark ? 'dark' : 'light';
        root.style.colorScheme = dark ? 'dark' : 'light';
        """
    )
    WebDriverWait(dash_duo.driver, 20).until(lambda driver: driver.execute_script(canvas_hash) not in {None, before_theme_change})
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.find_element(By.ID, "chart-basic-target").get_attribute("data-dac-chart-theme") == "dark"
    )
    WebDriverWait(dash_duo.driver, 20).until(
        lambda driver: driver.find_element(By.ID, "chart-brush-output").get_attribute("data-theme") == "dark"
    )
    tooltip_color = dash_duo.driver.execute_script(
        """
        const chart = document.querySelector('#chart-basic-target');
        const value = document.createElement('div');
        value.className = 'g2-tooltip-list-item-value';
        chart.appendChild(value);
        const color = getComputedStyle(value).color;
        value.remove();
        return color;
        """
    )
    assert tooltip_color == "rgb(255, 255, 255)"
    assert dash_duo.get_logs() == []


def test_chart_gallery_switches_every_g2_figure(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/chart")

    gallery = WebDriverWait(dash_duo.driver, 30).until(lambda driver: driver.find_element(By.ID, "chart-gallery-target"))
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", gallery)

    canvas_hash = """
        const canvas = document.querySelector('#chart-gallery-target canvas');
        if (!canvas) return null;
        const data = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
        let hash = 2166136261;
        for (let index = 0; index < data.length; index += 32) {
            hash = Math.imul(hash ^ data[index], 16777619);
            hash = Math.imul(hash ^ data[index + 1], 16777619);
            hash = Math.imul(hash ^ data[index + 2], 16777619);
            hash = Math.imul(hash ^ data[index + 3], 16777619);
        }
        return hash >>> 0;
    """
    previous_hash = WebDriverWait(dash_duo.driver, 30).until(lambda driver: driver.execute_script(canvas_hash))

    initial_figure = True
    for group in CHART_GALLERY_GROUPS.values():
        group_label = group["label"]
        group_button = WebDriverWait(dash_duo.driver, 20).until(
            lambda driver: next(
                (
                    item
                    for item in driver.find_elements(By.CSS_SELECTOR, "#chart-gallery-group .ant-segmented-item")
                    if item.text == group_label
                ),
                False,
            )
        )
        if "ant-segmented-item-selected" not in group_button.get_attribute("class"):
            group_button.click()

        for chart_type, chart_label in group["charts"]:
            chart_button = WebDriverWait(dash_duo.driver, 20).until(
                lambda driver: next(
                    (
                        item
                        for item in driver.find_elements(
                            By.CSS_SELECTOR,
                            "#chart-gallery-type .ant-radio-button-wrapper",
                        )
                        if item.text == chart_label
                    ),
                    False,
                )
            )
            chart_is_selected = "ant-radio-button-wrapper-checked" in chart_button.get_attribute("class")
            if not chart_is_selected:
                chart_button.click()
            if initial_figure and chart_is_selected:
                initial_figure = False
                assert dash_duo.get_logs() == []
                continue
            current_hash = WebDriverWait(dash_duo.driver, 20).until(
                lambda driver: value if (value := driver.execute_script(canvas_hash)) not in {None, previous_hash} else False
            )
            previous_hash = current_hash
            initial_figure = False
            dash_duo.driver.execute_async_script("const done = arguments[0]; setTimeout(done, 120);")
            assert dash_duo.get_logs() == [], f"G2 gallery figure failed: {chart_type}"
