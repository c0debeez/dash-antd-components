import ast
import re

import pytest
from dash import Dash
from src.callbacks.extensions.chart import register_callbacks
from src.layouts.extensions.chart.layout import CHART_EXAMPLES, DEMOS, selected_chart

from dash_antd_components.validators.chart import validate_options

from .component_helpers import component_props

ADDED_CHART_TYPES = (
    "grouped-column",
    "stacked-column",
    "histogram",
    "box",
    "treemap",
    "funnel",
    "bullet",
    "bubble",
)


def chart_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from chart_strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from chart_strings(item)


def test_basic_includes_export_and_chart_demos_share_one_gallery():
    demos = {demo.id: demo for demo in DEMOS}
    assert component_props(demos["chart-basic"].layout())["export"] == {"format": "png"}
    assert "chart-export" not in demos
    assert not {f"chart-{key}" for key in CHART_EXAMPLES} & demos.keys()
    gallery = demos["chart-gallery"].layout()
    selector, result = component_props(gallery)["children"]
    assert selector._type == "Select"
    assert {option["value"] for option in selector.options} == set(CHART_EXAMPLES)
    assert component_props(result)["children"].id["index"] == selector.value
    assert result.style["height"] == 440
    source = demos["chart-gallery"].python_source
    ast.parse(source)
    for _, factory in CHART_EXAMPLES.values():
        assert f"def {factory.__name__}(" in source
    assert 'Input("chart-chart-type", "value")' in source


def test_gallery_switches_all_charts_with_stable_height_and_localized_labels():
    app = Dash(__name__)
    register_callbacks(app)
    callback = app.callback_map["chart-chart-result.children"]["callback"].__wrapped__
    for chart_type in CHART_EXAMPLES:
        for locale in ("zh-cn", "en-us"):
            chart = callback(chart_type, {"locale": locale})
            assert chart.id["index"] == chart_type
            assert chart.style == {"height": 440, "width": "100%"}
            assert chart.options["type"] == component_props(selected_chart(chart_type))["options"]["type"]
    gallery = next(demo for demo in DEMOS if demo.id == "chart-gallery")
    for option in component_props(gallery.layout_for("en-us"))["children"][0].options:
        assert not re.search(r"[\u3400-\u9fff]", option["label"])
    assert callback("area", {"locale": "en-us"}).options["axis"]["x"]["title"] == "Year"


def test_unknown_chart_selection_falls_back_to_default():
    assert component_props(selected_chart(None))["id"]["index"] == "radar"
    assert component_props(selected_chart("unknown"))["id"]["index"] == "radar"


def test_gallery_pie_uses_percentage_tooltip_and_explicit_palette():
    options = component_props(selected_chart("pie"))["options"]

    assert sum(item["share"] for item in options["data"]) == 1
    assert options["tooltip"]["items"][1] == {
        "field": "share",
        "name": "占比",
        "valueFormatter": ".0%",
    }
    assert len(set(options["scale"]["color"]["range"])) == len(options["data"])


def test_gallery_graph_tooltips_use_localized_field_names():
    app = Dash(__name__)
    register_callbacks(app)
    callback = app.callback_map["chart-chart-result.children"]["callback"].__wrapped__

    sankey_zh = callback("sankey", {"locale": "zh-cn"}).options["tooltip"]
    sankey_en = callback("sankey", {"locale": "en-us"}).options["tooltip"]
    assert [item["name"] for item in sankey_zh["linkItems"]] == ["来源", "目标", "数值"]
    assert [item["name"] for item in sankey_en["linkItems"]] == ["Source", "Target", "Value"]

    sunburst_zh = callback("sunburst", {"locale": "zh-cn"}).options["tooltip"]
    sunburst_en = callback("sunburst", {"locale": "en-us"}).options["tooltip"]
    assert sunburst_zh["items"][0]["name"] == "数值"
    assert sunburst_en["items"][0]["name"] == "Value"


def test_gallery_gantt_localizes_data_legend_axis_tooltip_and_code():
    app = Dash(__name__)
    register_callbacks(app)
    callback = app.callback_map["chart-chart-result.children"]["callback"].__wrapped__

    zh = callback("gantt", {"locale": "zh-cn"}).options
    en = callback("gantt", {"locale": "en-us"}).options

    assert zh["type"] == en["type"] == "interval"
    assert zh["coordinate"] == en["coordinate"] == {"transform": [{"type": "transpose"}]}
    assert zh["encode"] == en["encode"] == {"x": "task", "y": "start", "y1": "end", "color": "phase"}
    assert zh["legend"]["color"]["title"] == "阶段"
    assert en["legend"]["color"]["title"] == "Phase"
    assert zh["axis"]["x"]["title"] == "任务"
    assert en["axis"]["x"]["title"] == "Task"
    assert [item["name"] for item in zh["tooltip"]["items"]] == ["任务", "阶段", "开始（天）", "结束（天）"]
    assert [item["name"] for item in en["tooltip"]["items"]] == ["Task", "Phase", "Start (day)", "End (day)"]
    assert {item["task"] for item in en["data"]} == {
        "Requirement analysis",
        "UI Design",
        "Frontend Development",
        "Backend Development",
        "Testing and Acceptance",
    }
    assert {item["phase"] for item in en["data"]} == {"Planning", "Development", "Acceptance"}

    gallery = next(demo for demo in DEMOS if demo.id == "chart-gallery")
    options = component_props(gallery.layout_for("en-us"))["children"][0].options
    assert next(option["label"] for option in options if option["value"] == "gantt") == "Gantt Chart"
    source = gallery.python_source_for("en-us")
    assert "GANTT_DATA =" in source
    assert '"legend": {"color": {"title": "Phase"}}' in source


@pytest.mark.parametrize("chart_type", ADDED_CHART_TYPES)
def test_added_chart_types_localize_data_axis_legend_tooltip_and_source(chart_type):
    app = Dash(__name__)
    register_callbacks(app)
    callback = app.callback_map["chart-chart-result.children"]["callback"].__wrapped__
    zh = callback(chart_type, {"locale": "zh-cn"}).options
    en = callback(chart_type, {"locale": "en-us"}).options

    assert zh["type"] == en["type"]
    assert "tooltip" in en or any("tooltip" in child for child in en.get("children", []))
    for section in ("data", "axis", "legend", "tooltip", "children"):
        assert not any(re.search(r"[\u3400-\u9fff]", text) for text in chart_strings(en.get(section)))

    gallery = next(demo for demo in DEMOS if demo.id == "chart-gallery")
    selector = component_props(gallery.layout_for("en-us"))["children"][0]
    label = next(option["label"] for option in selector.options if option["value"] == chart_type)
    assert not re.search(r"[\u3400-\u9fff]", label)
    factory = CHART_EXAMPLES[chart_type][1]
    source = gallery.python_source_for("en-us")
    assert f"def {factory.__name__}(" in source
    for text in chart_strings(zh):
        if re.search(r"[\u3400-\u9fff]", text):
            assert text not in source
    assert not any(re.search(r"[\u3400-\u9fff]", text) for text in chart_strings(en))
    assert validate_options(en) == []


def test_added_chart_types_demonstrate_distinct_g2_encodings():
    assert component_props(selected_chart("grouped-column"))["options"]["transform"] == [{"type": "dodgeX"}]
    assert component_props(selected_chart("stacked-column"))["options"]["transform"] == [{"type": "stackY"}]
    assert component_props(selected_chart("histogram"))["options"]["encode"]["x1"] == "end"
    assert all(len(row["stats"]) == 5 for row in component_props(selected_chart("box"))["options"]["data"])
    assert component_props(selected_chart("treemap"))["options"]["data"]["value"]["children"]
    assert component_props(selected_chart("funnel"))["options"]["encode"]["shape"] == "funnel"
    assert len(component_props(selected_chart("bullet"))["options"]["children"]) == 3
    assert component_props(selected_chart("bubble"))["options"]["encode"]["size"] == "users"


def test_treemap_uses_hierarchy_color_and_readable_labels():
    options = component_props(selected_chart("treemap"))["options"]

    assert options["encode"] == {"value": "value"}
    assert len(options["scale"]["color"]["range"]) == len(options["data"]["value"]["children"])
    assert options["style"]["labelFill"] == "#fff"


def test_bubble_uses_filled_points_with_room_at_plot_edges():
    options = component_props(selected_chart("bubble"))["options"]

    assert options["encode"]["shape"] == "point"
    assert options["legend"]["size"] is False
    assert options["scale"]["x"]["domain"][0] < min(row["input"] for row in options["data"])
    assert options["scale"]["x"]["domain"][1] > max(row["input"] for row in options["data"])
    assert options["scale"]["y"]["domain"][0] < min(row["output"] for row in options["data"])
    assert options["scale"]["y"]["domain"][1] > max(row["output"] for row in options["data"])
