import ast
from types import SimpleNamespace

import pytest
from dash import Dash, no_update
from src.callbacks.app import code_viewer
from src.callbacks.app.code_viewer import demo_code, selected_demo_source
from src.layouts.registry import get_demo
from src.layouts.spec import focused_javascript_source

from src.utils import example_source


def source(demo_id, **selection):
    demo = get_demo(demo_id)
    assert demo is not None
    result = selected_demo_source(demo, "zh-cn", **selection)
    ast.parse(result)
    return result


def test_dnd_basic_code_follows_selected_locale_without_docs_preferences():
    demo = get_demo("dnd-kit-basic")
    assert demo is not None

    chinese = selected_demo_source(demo, "zh-cn")
    english = selected_demo_source(demo, "en-us")
    ast.parse(chinese)
    ast.parse(english)

    assert '"拖动我"' in chinese
    assert '"放到这里"' in chinese
    assert '"Drag me"' in english
    assert '"Drop here"' in english
    assert "preferences" not in chinese
    assert "preferences" not in english
    assert 'State("preferences", "data")' not in english


def test_chart_gallery_code_matches_selected_chart():
    radar = source("chart-gallery", chart_type="radar")
    pie = source("chart-gallery", chart_type="pie")
    assert "RADAR_DATA =" in radar
    assert "PIE_DATA =" in pie
    assert "RADAR_DATA =" not in pie
    assert radar != pie


def test_sheet_switches_code_matches_current_selection():
    all_metrics = source("sheet-dynamic", sheet_metric="all")
    sales_only = source("sheet-dynamic", sheet_metric="sales")
    assert "'values': ['sales', 'profit']" in all_metrics
    assert "'values': ['sales']" in sales_only

    default_theme = source("sheet-theme", sheet_theme="default")
    custom_theme = source("sheet-theme", sheet_theme="custom", sheet_color="#ff0000")
    assert "'default'" in default_theme
    assert "'#ff0000'" in custom_theme

    drill = source("sheet-population-analysis", sheet_mode="drill")
    multiple = source("sheet-population-analysis", sheet_mode="multiple")
    assert "'gridAnalysis'" in drill
    assert "'people-group-delta'" in multiple
    assert drill != multiple


def test_sheet_population_function_props_match_selected_mode():
    demo = get_demo("sheet-population-analysis")
    assert demo is not None

    drill_source = source("sheet-population-analysis", sheet_mode="drill")
    drill_javascript = focused_javascript_source(demo.javascript_source_for("zh-cn"), drill_source)
    assert "'layoutWidthType': 'compact'" in drill_source
    assert "dacfuncs.s2.populationGridColumnWidth" in drill_javascript

    single_source = source("sheet-population-analysis", sheet_mode="single")
    single_javascript = focused_javascript_source(demo.javascript_source_for("zh-cn"), single_source)
    assert "s2PopulationHelpers" in single_javascript
    assert "dacfuncs.s2.proportionBackground" in single_javascript
    assert "dacfuncs.s2.populationTooltip" in single_javascript
    assert "dacfuncs.s2.deltaBackground" not in single_javascript
    assert "dacfuncs.s2.comparisonDataCell" not in single_javascript

    multiple_source = source("sheet-population-analysis", sheet_mode="multiple")
    multiple_javascript = focused_javascript_source(demo.javascript_source_for("zh-cn"), multiple_source)
    assert "s2PopulationHelpers" in multiple_javascript
    assert "dacfuncs.s2.deltaBackground" in multiple_javascript
    assert "dacfuncs.s2.populationGroupColCell" in multiple_javascript
    assert "dacfuncs.s2.proportionBackground" not in multiple_javascript


@pytest.mark.parametrize("formatter_available", [True, False])
def test_code_modal_uses_clicks_without_resetting_menu_selection(monkeypatch, formatter_available):
    example_source.format_python_example.cache_clear()
    demo_code.cache_clear()
    if not formatter_available:
        monkeypatch.setattr(example_source, "_formatter_binary", lambda: None)
    app = Dash(__name__)
    code_viewer.register_callbacks(app)
    callback = next(iter(app.callback_map.values()))["callback"].__wrapped__
    monkeypatch.setattr(
        code_viewer,
        "ctx",
        SimpleNamespace(triggered_id={"type": "demo-more", "index": "chart-gallery"}),
    )
    dropdown_ids = [{"type": "demo-more", "index": "chart-gallery"}]
    args = ([1], None, ["code"], dropdown_ids, "zh-cn", "radar", None, None, None, None)
    first = callback(*args)
    assert len(first) == 5
    assert first[0] is True
    assert "RADAR_DATA =" in first[2]

    repeat = callback(*(([2],) + args[1:]))
    assert repeat[2] == first[2]
    changed = callback(*(([3], None, ["code"], dropdown_ids, "zh-cn", "pie", None, None, None, None)))
    assert "PIE_DATA =" in changed[2]
    assert "RADAR_DATA =" not in changed[2]

    ignored = callback(*(([4], None, ["open"], dropdown_ids, "zh-cn", "pie", None, None, None, None)))
    assert ignored == (no_update,) * 5
    example_source.format_python_example.cache_clear()
    demo_code.cache_clear()


def test_demo_code_cache_separates_locale_and_selection():
    demo_code.cache_clear()
    radar = demo_code("chart-gallery", "zh-cn", "radar", None, None, None, None)
    assert demo_code("chart-gallery", "zh-cn", "radar", None, None, None, None) is radar
    assert demo_code.cache_info().hits == 1
    pie = demo_code("chart-gallery", "zh-cn", "pie", None, None, None, None)
    english = demo_code("chart-gallery", "en-us", "radar", None, None, None, None)
    assert pie[0] != radar[0]
    assert english[0] != radar[0]
