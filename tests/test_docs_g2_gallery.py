import ast
import re

from dash import Dash

from docs.src.callbacks.extensions.g2 import register_callbacks
from docs.src.layouts.extensions.g2.layout import CHART_EXAMPLES, DEMOS, selected_chart


def test_basic_includes_export_and_chart_demos_share_one_gallery():
    demos = {demo.id: demo for demo in DEMOS}
    assert demos["g2-basic"].layout().export == {"format": "png"}
    assert "g2-export" not in demos
    assert not {f"g2-{key}" for key in CHART_EXAMPLES} & demos.keys()
    gallery = demos["g2-chart-gallery"].layout()
    selector, result = gallery.children
    assert {option["value"] for option in selector.options} == set(CHART_EXAMPLES)
    assert result.children.id["index"] == selector.value
    assert result.style["height"] == 440
    source = demos["g2-chart-gallery"].python_source
    ast.parse(source)
    for _, factory in CHART_EXAMPLES.values():
        assert f"def {factory.__name__}(" in source
    assert 'Input("g2-chart-type", "value")' in source


def test_gallery_switches_all_charts_with_stable_height_and_localized_labels():
    app = Dash(__name__)
    register_callbacks(app)
    callback = app.callback_map["g2-chart-result.children"]["callback"].__wrapped__
    for chart_type in CHART_EXAMPLES:
        for locale in ("zh-cn", "en-us"):
            chart = callback(chart_type, {"locale": locale})
            assert chart.id["index"] == chart_type
            assert chart.style == {"height": 440, "width": "100%"}
            assert chart.options["type"] == selected_chart(chart_type).options["type"]
    gallery = next(demo for demo in DEMOS if demo.id == "g2-chart-gallery")
    for option in gallery.layout_for("en-us").children[0].options:
        assert not re.search(r"[\u3400-\u9fff]", option["label"])
    assert callback("area", {"locale": "en-us"}).options["axis"]["x"]["title"] == "Year"


def test_unknown_chart_selection_falls_back_to_default():
    assert selected_chart(None).id["index"] == "radar"
    assert selected_chart("unknown").id["index"] == "radar"
