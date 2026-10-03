import ast

from src.callbacks.app.code_viewer import selected_demo_source
from src.layouts.registry import get_demo
from src.layouts.spec import focused_javascript_source


def source(demo_id, **selection):
    demo = get_demo(demo_id)
    assert demo is not None
    result = selected_demo_source(demo, "zh-cn", **selection)
    ast.parse(result)
    return result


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
