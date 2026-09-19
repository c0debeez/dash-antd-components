import re

from dash import Dash

from docs.src.callbacks.extensions.sheet import _linked_chart_options, _linked_sales, linked_sales_update, pivot_data
from docs.src.layouts.extensions.chart.layout import DEMOS as CHART_DEMOS
from docs.src.layouts.extensions.infographic.layout import DEMOS as INFOGRAPHIC_DEMOS
from docs.src.layouts.extensions.sheet.layout import DEMOS as SHEET_DEMOS
from docs.src.layouts.extensions.sheet.population import population_config
from docs.src.utils.i18n import component_api_description, localize_component
from docs.src.utils.renderer import load_document, localize_markdown

CHINESE = re.compile(r"[\u3400-\u9fff]")
EXTENSION_DEMOS = (
    *INFOGRAPHIC_DEMOS,
    *SHEET_DEMOS,
    *CHART_DEMOS,
)


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif hasattr(value, "to_plotly_json"):
        yield from _strings(value.to_plotly_json().get("props", {}))


def _assert_english(value):
    residuals = sorted({text for text in _strings(value) if CHINESE.search(text)})
    assert not residuals


def test_visualization_demo_content_is_fully_localized_to_english():
    Dash(__name__)
    for demo in EXTENSION_DEMOS:
        _assert_english(demo.title_for("en-us"))
        _assert_english(demo.description_for("en-us"))
        _assert_english(demo.layout_for("en-us"))
        _assert_english(demo.python_source_for("en-us"))


def test_visualization_callback_data_follows_english_locale():
    _assert_english(pivot_data(locale="en-us"))

    linked_data, title = _linked_sales({"rowQuery": {"province": "Zhejiang"}}, "en-us")
    _assert_english(linked_data)
    _assert_english(title)
    _assert_english(_linked_chart_options(linked_data, "en-us"))

    for mode in ("drill", "single", "indicator", "multiple"):
        data_cfg, _options, _sheet_type, title, context = population_config(mode)
        _assert_english(localize_component(data_cfg, "en-us"))
        _assert_english(localize_component(title, "en-us"))
        _assert_english(localize_component(context, "en-us"))


def test_sheet_linked_selection_resets_to_all_data_when_cleared():
    cell_data = {"rowQuery": {"province": "浙江", "city": "杭州"}}

    options, title = linked_sales_update({"cells": [cell_data], "count": 1})
    assert title == "浙江 / 杭州"
    assert len(options["data"]) == 4

    options, title = linked_sales_update(None)
    assert title == "全部地区"
    assert len(options["data"]) == 16


def test_sheet_adaptive_api_description_is_localized():
    chinese = component_api_description("Sheet", "adaptive", "", "zh-cn")
    english = component_api_description("Sheet", "adaptive", "", "en-us")

    assert "自适应调整表格尺寸" in chinese
    assert "默认返回 S2 自身容器" in chinese
    assert not CHINESE.search(english)


def test_extension_markdown_follows_english_locale_without_chinese_fallbacks():
    for page in ("chart", "infographic", "sheet"):
        _, markdown = load_document(page)
        _assert_english(localize_markdown(markdown, "en-us"))
